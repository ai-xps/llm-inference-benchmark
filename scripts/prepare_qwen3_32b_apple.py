#!/usr/bin/env python3
"""Explicit, disk-guarded preparation of the pinned Qwen3-32B MLX artifacts.

This script downloads weights only when invoked with --confirm-download.
It never runs as part of the inference-bench run command.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from datetime import UTC, datetime
from pathlib import Path

MODEL_ID = "Qwen/Qwen3-32B"
REVISION = "9216db5781bf21249d130ec9da846c4624c16137"
SOURCE_DIR = Path("models/Qwen3-32B-source")
OUTPUTS = {
    "bf16": Path("models/Qwen3-32B-mlx-bf16"),
    "4bit": Path("models/Qwen3-32B-mlx-4bit"),
}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def directory_size(path: Path) -> int:
    total = 0
    for item in path.rglob("*"):
        if item.is_file():
            try:
                total += item.stat().st_size
            except OSError:
                pass
    return total


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--variant", choices=("4bit", "bf16", "both"), default="4bit")
    parser.add_argument(
        "--confirm-download",
        action="store_true",
        help="Explicitly authorise downloading the pinned source checkpoint if absent.",
    )
    args = parser.parse_args()

    selected = ("4bit", "bf16") if args.variant == "both" else (args.variant,)
    source_present = SOURCE_DIR.is_dir()
    if args.variant == "both":
        required_gib = 105 if source_present else 180
    elif source_present:
        required_gib = {"4bit": 25, "bf16": 80}[args.variant]
    else:
        required_gib = {"4bit": 95, "bf16": 150}[args.variant]
    free_gib = shutil.disk_usage(Path.cwd()).free / (1024**3)
    if free_gib < required_gib:
        raise SystemExit(
            f"Insufficient free disk: {free_gib:.1f} GiB available; "
            f"this operation requires at least {required_gib} GiB free."
        )

    if not SOURCE_DIR.exists():
        if not args.confirm_download:
            raise SystemExit(
                f"Pinned source weights are absent at {SOURCE_DIR}. "
                "Re-run with --confirm-download to explicitly authorise the download."
            )
        from huggingface_hub import snapshot_download

        SOURCE_DIR.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {MODEL_ID} at immutable revision {REVISION} to {SOURCE_DIR}")
        snapshot_download(
            repo_id=MODEL_ID,
            revision=REVISION,
            local_dir=str(SOURCE_DIR),
            max_workers=4,
        )
    else:
        print(f"Using existing source directory: {SOURCE_DIR}")

    license_path = SOURCE_DIR / "LICENSE"
    if not license_path.is_file():
        raise SystemExit(
            f"No LICENSE file found at {license_path}. Verify the model card and licence "
            "before proceeding; no conversion was started."
        )
    license_text = license_path.read_text(encoding="utf-8", errors="replace")
    if "Apache License" not in license_text and "Apache-2.0" not in license_text:
        raise SystemExit(
            "The downloaded LICENSE file did not identify Apache-2.0. "
            "Review the model's current terms before proceeding."
        )
    license_sha256 = sha256_file(license_path)

    from mlx_lm import convert

    for variant in selected:
        output_path = OUTPUTS[variant]
        if output_path.exists():
            print(f"Skipping existing output without overwriting: {output_path}")
            continue

        output_path.parent.mkdir(parents=True, exist_ok=True)
        if variant == "bf16":
            kwargs = {
                "hf_path": str(SOURCE_DIR),
                "mlx_path": str(output_path),
                "dtype": "bfloat16",
            }
        else:
            kwargs = {
                "hf_path": str(SOURCE_DIR),
                "mlx_path": str(output_path),
                "dtype": "bfloat16",
                "quantize": True,
                "q_bits": 4,
                "q_group_size": 64,
                "q_mode": "affine",
            }

        print(f"Converting {MODEL_ID} to {variant}: {output_path}")
        convert(**kwargs)
        manifest = {
            "model_id": MODEL_ID,
            "revision": REVISION,
            "license": "Apache-2.0 (verified from downloaded LICENSE file)",
            "license_sha256": license_sha256,
            "variant": variant,
            "conversion": kwargs,
            "output_path": str(output_path),
            "output_size_bytes": directory_size(output_path),
            "prepared_at_utc": datetime.now(UTC).isoformat(),
        }
        manifest_path = output_path.with_suffix(".manifest.json")
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(f"Prepared {variant}: {manifest_path}")

    print("Preparation complete. Model weights remain local and are not committed to Git.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
