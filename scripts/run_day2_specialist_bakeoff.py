#!/usr/bin/env python3
"""Day 2 specialist screening bake-off on frozen synthetic fixtures.

Uses loopback LM Studio and Ollama only. Unloads after each model.
Screening is 2 warmups plus 10 measured requests unless --quick is set.
This is not a role approval and not a quality promotion.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

DEFAULT_LM_STUDIO = "http://127.0.0.1:1234"
DEFAULT_OLLAMA = "http://127.0.0.1:11434"
HEADROOM_BYTES = 18 * 1024**3
WARMUPS = 2
MEASURED = 10


def _is_loopback_url(url: str) -> bool:
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "http" and parsed.hostname in {"localhost", "127.0.0.1", "::1"}


def _json_request(
    base_url: str,
    path: str,
    *,
    method: str = "GET",
    body: dict[str, Any] | None = None,
    timeout: float = 180.0,
) -> dict[str, Any]:
    if not _is_loopback_url(base_url):
        raise RuntimeError("refused_non_loopback_endpoint")
    data = None
    headers = {"Accept": "application/json", "User-Agent": "ai-xps-day2-bakeoff/1.0"}
    if body is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(body).encode("utf-8")
    request = urllib.request.Request(
        base_url.rstrip("/") + path, data=data, headers=headers, method=method
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
        if not isinstance(payload, dict):
            raise RuntimeError("unexpected_json_shape")
        return payload


def memory_available_bytes() -> int | None:
    try:
        import psutil

        return int(psutil.virtual_memory().available)
    except Exception:
        return None


def sha256_text(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def percentile(values: list[float], pct: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = (len(ordered) - 1) * pct
    low = math.floor(rank)
    high = math.ceil(rank)
    if low == high:
        return ordered[low]
    weight = rank - low
    return ordered[low] * (1 - weight) + ordered[high] * weight


def ollama_unload(base_url: str, model: str) -> None:
    try:
        _json_request(
            base_url,
            "/api/generate",
            method="POST",
            body={"model": model, "keep_alive": 0},
            timeout=30.0,
        )
    except (urllib.error.URLError, TimeoutError, RuntimeError, json.JSONDecodeError, OSError):
        return


def lms_unload(model: str) -> None:
    subprocess.run(["lms", "unload", model], check=False, capture_output=True, text=True, timeout=60)


def lms_load(model: str) -> dict[str, Any]:
    completed = subprocess.run(
        ["lms", "load", model, "--ttl", "300", "-y"],
        check=False,
        capture_output=True,
        text=True,
        timeout=300,
    )
    return {"return_code": completed.returncode, "output": ((completed.stdout or "") + (completed.stderr or ""))[:1500]}


def extract_json_object(text: str) -> dict[str, Any] | None:
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if not match:
        return None
    try:
        payload = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return payload if isinstance(payload, dict) else None


def score_chat(role: str, content: str, fixtures: dict[str, Any]) -> dict[str, Any]:
    lowered = content.lower()
    if role == "coordinator":
        parsed = extract_json_object(content)
        required = fixtures["coordinator_json"]["required_keys"]
        ok = bool(parsed) and all(key in parsed for key in required)
        return {"json_valid": bool(parsed), "required_keys_present": ok, "pass": ok}
    spec = fixtures[role]
    missing = [token for token in spec["must_include"] if token.lower() not in lowered]
    return {"missing_tokens": missing, "pass": not missing and bool(content.strip())}


def ollama_chat(base_url: str, model: str, prompt: str, num_predict: int = 128) -> dict[str, Any]:
    started = time.perf_counter()
    payload = _json_request(
        base_url,
        "/api/chat",
        method="POST",
        body={
            "model": model,
            "stream": False,
            "think": False,
            "keep_alive": "5m",
            "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": 0, "num_predict": num_predict},
        },
        timeout=300.0,
    )
    message = payload.get("message") or {}
    content = str(message.get("content") or "")
    thinking = str(message.get("thinking") or "")
    return {
        "content": content,
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
        "eval_count": payload.get("eval_count"),
        "prompt_eval_count": payload.get("prompt_eval_count"),
        "load_duration_ns": payload.get("load_duration"),
        "eval_duration_ns": payload.get("eval_duration"),
        "thinking_char_count": len(thinking),
        "success": bool(content.strip()),
    }


def lmstudio_chat(base_url: str, model: str, prompt: str, max_tokens: int = 128) -> dict[str, Any]:
    started = time.perf_counter()
    payload = _json_request(
        base_url,
        "/v1/chat/completions",
        method="POST",
        body={
            "model": model,
            "temperature": 0,
            "max_tokens": max_tokens,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=300.0,
    )
    choices = payload.get("choices") or []
    content = ""
    finish_reason = None
    if choices:
        choice = choices[0] or {}
        content = str((choice.get("message") or {}).get("content") or "")
        finish_reason = choice.get("finish_reason")
    usage = payload.get("usage") or {}
    return {
        "content": content,
        "elapsed_ms": round((time.perf_counter() - started) * 1000, 1),
        "finish_reason": finish_reason,
        "completion_tokens": usage.get("completion_tokens"),
        "prompt_tokens": usage.get("prompt_tokens"),
        "success": bool(content.strip()),
    }


def ollama_embed(base_url: str, model: str, text: str) -> list[float]:
    payload = _json_request(
        base_url,
        "/api/embed",
        method="POST",
        body={"model": model, "input": text, "keep_alive": "5m"},
        timeout=120.0,
    )
    embeddings = payload.get("embeddings") or []
    return list(embeddings[0]) if embeddings else []


def cosine(left: list[float], right: list[float]) -> float:
    if not left or not right or len(left) != len(right):
        return 0.0
    dot = sum(a * b for a, b in zip(left, right, strict=True))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


def bm25_scores(query: str, docs: list[dict[str, str]]) -> list[tuple[str, float]]:
    tokenised_docs = [re.findall(r"[a-z0-9]+", item["text"].lower()) for item in docs]
    query_tokens = re.findall(r"[a-z0-9]+", query.lower())
    n_docs = len(docs)
    avgdl = sum(len(tokens) for tokens in tokenised_docs) / max(n_docs, 1)
    df: dict[str, int] = {}
    for tokens in tokenised_docs:
        for token in set(tokens):
            df[token] = df.get(token, 0) + 1
    scores = []
    k1 = 1.5
    b = 0.75
    for item, tokens in zip(docs, tokenised_docs, strict=True):
        score = 0.0
        length = len(tokens)
        for token in query_tokens:
            freq = tokens.count(token)
            if freq == 0:
                continue
            idf = math.log(1 + (n_docs - df.get(token, 0) + 0.5) / (df.get(token, 0) + 0.5))
            denom = freq + k1 * (1 - b + b * length / max(avgdl, 1e-9))
            score += idf * (freq * (k1 + 1) / denom)
        scores.append((item["id"], score))
    return sorted(scores, key=lambda pair: pair[1], reverse=True)


def retrieval_metrics(ranked_ids: list[str], relevant: str) -> dict[str, Any]:
    hit_at_1 = ranked_ids[:1] == [relevant]
    rank = ranked_ids.index(relevant) + 1 if relevant in ranked_ids else None
    mrr = 0.0 if rank is None else 1.0 / rank
    return {"hit_at_1": hit_at_1, "rank": rank, "mrr": mrr}


def run_chat_candidate(
    *,
    runtime: str,
    model: str,
    role: str,
    prompt: str,
    fixtures: dict[str, Any],
    ollama_url: str,
    lm_studio_url: str,
    warmups: int,
    measured: int,
    num_predict: int = 128,
) -> dict[str, Any]:
    record: dict[str, Any] = {
        "runtime": runtime,
        "model": model,
        "role": role,
        "prompt_sha256": sha256_text(prompt),
        "num_predict": num_predict,
        "attempts": [],
    }
    available = memory_available_bytes()
    record["memory_available_bytes_before"] = available
    if available is not None and available < HEADROOM_BYTES:
        record["stopped"] = "insufficient_memory_headroom"
        record["success"] = False
        return record
    try:
        if runtime == "lm_studio":
            load = lms_load(model)
            record["load"] = {"return_code": load["return_code"]}
            if load["return_code"] != 0:
                raise RuntimeError("lms_load_failed")
        for index in range(warmups + measured):
            kind = "warmup" if index < warmups else "measured"
            try:
                if runtime == "ollama":
                    result = ollama_chat(ollama_url, model, prompt, num_predict=num_predict)
                else:
                    result = lmstudio_chat(lm_studio_url, model, prompt, max_tokens=num_predict)
                content = result.pop("content")
                scored = score_chat(role, content, fixtures)
                attempt = {
                    "index": index,
                    "kind": kind,
                    "success": result["success"],
                    "elapsed_ms": result["elapsed_ms"],
                    "output_sha256": sha256_text(content),
                    "output_char_count": len(content),
                    "score": scored,
                    **{key: value for key, value in result.items() if key != "success"},
                }
            except Exception as exc:
                attempt = {
                    "index": index,
                    "kind": kind,
                    "success": False,
                    "error": type(exc).__name__,
                    "detail": str(exc)[:240],
                    "score": {"pass": False},
                }
            record["attempts"].append(attempt)
    finally:
        if runtime == "ollama":
            ollama_unload(ollama_url, model)
        else:
            lms_unload(model)
    measured_attempts = [item for item in record["attempts"] if item["kind"] == "measured"]
    latencies = [item["elapsed_ms"] for item in measured_attempts if item.get("elapsed_ms") is not None]
    passes = sum(1 for item in measured_attempts if item.get("score", {}).get("pass"))
    record["measured_count"] = len(measured_attempts)
    record["measured_pass_count"] = passes
    record["measured_success_count"] = sum(1 for item in measured_attempts if item.get("success"))
    record["latency_ms_p50"] = percentile(latencies, 0.50)
    record["latency_ms_p95"] = percentile(latencies, 0.95)
    record["success"] = record["measured_success_count"] == measured and passes > 0
    record["quality_claim"] = False
    record["role_approved"] = False
    return record


def run_embedding_candidate(
    *,
    model: str,
    fixtures: dict[str, Any],
    ollama_url: str,
    warmups: int,
    measured: int,
) -> dict[str, Any]:
    record: dict[str, Any] = {"runtime": "ollama", "model": model, "role": "embedding", "queries": []}
    available = memory_available_bytes()
    record["memory_available_bytes_before"] = available
    if available is not None and available < HEADROOM_BYTES:
        record["stopped"] = "insufficient_memory_headroom"
        record["success"] = False
        return record
    try:
        docs = fixtures["embedding_docs"]
        queries = fixtures["embedding_queries"]
        for _ in range(warmups):
            ollama_embed(ollama_url, model, queries[0]["query"])
        doc_vectors = {item["id"]: ollama_embed(ollama_url, model, item["text"]) for item in docs}
        latencies = []
        hits = 0
        mrr_total = 0.0
        for query in queries:
            started = time.perf_counter()
            vector = ollama_embed(ollama_url, model, query["query"])
            elapsed = round((time.perf_counter() - started) * 1000, 1)
            latencies.append(elapsed)
            ranked = sorted(
                ((doc_id, cosine(vector, doc_vectors[doc_id])) for doc_id in doc_vectors),
                key=lambda pair: pair[1],
                reverse=True,
            )
            metrics = retrieval_metrics([item[0] for item in ranked], query["relevant"])
            hits += int(metrics["hit_at_1"])
            mrr_total += metrics["mrr"]
            record["queries"].append(
                {
                    "query_sha256": sha256_text(query["query"]),
                    "elapsed_ms": elapsed,
                    "ranked_ids": [item[0] for item in ranked],
                    **metrics,
                }
            )
        # Repeat the first query to approach the measured-request count without inventing new labels.
        extra = max(0, measured - len(queries))
        for _ in range(extra):
            started = time.perf_counter()
            ollama_embed(ollama_url, model, queries[0]["query"])
            latencies.append(round((time.perf_counter() - started) * 1000, 1))
        record["dimensions"] = len(next(iter(doc_vectors.values()), []))
        record["hit_at_1"] = hits
        record["query_count"] = len(queries)
        record["mrr"] = round(mrr_total / max(len(queries), 1), 4)
        record["latency_ms_p50"] = percentile(latencies, 0.50)
        record["latency_ms_p95"] = percentile(latencies, 0.95)
        record["success"] = record["dimensions"] > 0
    except Exception as exc:
        record["success"] = False
        record["error"] = type(exc).__name__
        record["detail"] = str(exc)[:240]
    finally:
        ollama_unload(ollama_url, model)
    record["quality_claim"] = False
    record["role_approved"] = False
    return record


def bm25_baseline(fixtures: dict[str, Any]) -> dict[str, Any]:
    docs = fixtures["embedding_docs"]
    rows = []
    hits = 0
    mrr_total = 0.0
    for query in fixtures["embedding_queries"]:
        ranked = bm25_scores(query["query"], docs)
        metrics = retrieval_metrics([item[0] for item in ranked], query["relevant"])
        hits += int(metrics["hit_at_1"])
        mrr_total += metrics["mrr"]
        rows.append(
            {
                "query_sha256": sha256_text(query["query"]),
                "ranked_ids": [item[0] for item in ranked],
                **metrics,
            }
        )
    return {
        "runtime": "deterministic",
        "model": "bm25",
        "role": "embedding_baseline",
        "queries": rows,
        "hit_at_1": hits,
        "query_count": len(fixtures["embedding_queries"]),
        "mrr": round(mrr_total / max(len(fixtures["embedding_queries"]), 1), 4),
        "quality_claim": False,
    }


def installed_ollama_tags(base_url: str) -> set[str]:
    payload = _json_request(base_url, "/api/tags")
    names = set()
    for item in payload.get("models") or []:
        name = str(item.get("name") or "")
        names.add(name)
        names.add(name.split(":")[0])
    return names


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixtures", type=Path, default=Path("research/day2_frozen_fixtures.yaml"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--lm-studio-url", default=DEFAULT_LM_STUDIO)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA)
    parser.add_argument("--quick", action="store_true", help="1 warmup and 2 measured requests")
    parser.add_argument("--skip-lm-studio", action="store_true")
    parser.add_argument("--skip-large", action="store_true")
    parser.add_argument("--skip-embedding", action="store_true")
    parser.add_argument("--only-model", action="append", default=[])
    parser.add_argument("--num-predict", type=int, default=128)
    parser.add_argument("--warmups", type=int)
    parser.add_argument("--measured", type=int)
    args = parser.parse_args()
    if not _is_loopback_url(args.lm_studio_url) or not _is_loopback_url(args.ollama_url):
        parser.error("Only loopback endpoints are allowed.")

    fixtures = yaml.safe_load(args.fixtures.read_text(encoding="utf-8"))
    warmups = args.warmups if args.warmups is not None else (1 if args.quick else WARMUPS)
    measured = args.measured if args.measured is not None else (2 if args.quick else MEASURED)
    tags = installed_ollama_tags(args.ollama_url)

    chat_jobs: list[tuple[str, str, str, str]] = [
        ("ollama", "qwen3:8b", "coordinator", fixtures["coordinator_json"]["prompt"]),
        ("ollama", "qwen3:8b", "analyst", fixtures["analyst"]["prompt"]),
        ("ollama", "deepseek-r1:14b", "analyst", fixtures["analyst"]["prompt"]),
        ("ollama", "qwen2.5-coder:32b", "coding", fixtures["coding"]["prompt"]),
        ("ollama", "qwen3:32b", "analyst", fixtures["analyst"]["prompt"]),
    ]
    if "granite4:3b" in tags:
        chat_jobs.insert(1, ("ollama", "granite4:3b", "coordinator", fixtures["coordinator_json"]["prompt"]))
    if "granite4:350m" in tags:
        chat_jobs.insert(1, ("ollama", "granite4:350m", "coordinator", fixtures["coordinator_json"]["prompt"]))
    if "devstral-small-2:latest" in tags or "devstral-small-2" in tags:
        chat_jobs.append(("ollama", "devstral-small-2", "coding", fixtures["coding"]["prompt"]))
    if not args.skip_lm_studio:
        chat_jobs.extend(
            [
                ("lm_studio", "google/gemma-4-e4b", "coordinator", fixtures["coordinator_json"]["prompt"]),
                ("lm_studio", "qwen/qwen3.8-27b", "analyst", fixtures["analyst"]["prompt"]),
                ("lm_studio", "qwen/qwen3-coder-next", "coding", fixtures["coding"]["prompt"]),
            ]
        )
    if args.skip_large:
        large = {
            "qwen3:32b",
            "qwen2.5-coder:32b",
            "qwen/qwen3.8-27b",
            "qwen/qwen3-coder-next",
            "devstral-small-2",
        }
        chat_jobs = [job for job in chat_jobs if job[1] not in large]

    embed_models = ["nomic-embed-text:latest"]
    if "qwen3-embedding:0.6b" in tags or "qwen3-embedding" in tags:
        embed_models.append("qwen3-embedding:0.6b")
    if "bge-m3:latest" in tags or "bge-m3" in tags:
        embed_models.append("bge-m3")

    report: dict[str, Any] = {
        "schema_version": 1,
        "started_at_utc": datetime.now(UTC).isoformat(),
        "policy": {
            "loopback_only": True,
            "quality_claim": False,
            "role_approved": False,
            "warmups": warmups,
            "measured": measured,
            "quick": args.quick,
            "num_predict": args.num_predict,
            "only_model": args.only_model,
        },
        "bm25": bm25_baseline(fixtures),
        "chat": [],
        "embedding": [],
    }
    if args.only_model:
        chat_jobs = [job for job in chat_jobs if job[1] in set(args.only_model)]
        embed_models = [model for model in embed_models if model in set(args.only_model)]
    for runtime, model, role, prompt in chat_jobs:
        print(f"Bake-off {runtime} {model} {role}", flush=True)
        report["chat"].append(
            run_chat_candidate(
                runtime=runtime,
                model=model,
                role=role,
                prompt=prompt,
                fixtures=fixtures,
                ollama_url=args.ollama_url,
                lm_studio_url=args.lm_studio_url,
                warmups=warmups,
                measured=measured,
                num_predict=args.num_predict,
            )
        )
    if not args.skip_embedding:
        for model in embed_models:
            print(f"Bake-off embedding {model}", flush=True)
            report["embedding"].append(
                run_embedding_candidate(
                    model=model,
                    fixtures=fixtures,
                    ollama_url=args.ollama_url,
                    warmups=warmups,
                    measured=measured,
                )
            )

    report["finished_at_utc"] = datetime.now(UTC).isoformat()
    report["chat_success_count"] = sum(1 for item in report["chat"] if item.get("success"))
    report["embedding_success_count"] = sum(1 for item in report["embedding"] if item.get("success"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Bake-off report: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
