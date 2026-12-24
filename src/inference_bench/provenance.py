"""Run provenance helpers. Missing Git metadata stays null."""

from __future__ import annotations

import hashlib
import json
import subprocess
from typing import Any


def sha256_json(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def token_ids_sha256(token_ids: list[int]) -> str:
    encoded = ",".join(str(token_id) for token_id in token_ids).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def git_state() -> dict[str, str | bool | None]:
    commit = _git(["rev-parse", "HEAD"])
    porcelain = _git(["status", "--porcelain"], allow_empty=True)
    dirty: bool | None
    if porcelain is None:
        dirty = None
    else:
        dirty = bool(porcelain.strip())
    return {"git_commit": commit, "git_dirty": dirty}


def _git(args: list[str], *, allow_empty: bool = False) -> str | None:
    try:
        completed = subprocess.run(
            ["git", *args],
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if completed.returncode != 0:
        return None
    output = completed.stdout.strip()
    if output or allow_empty:
        return output
    return None
