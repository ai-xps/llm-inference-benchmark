# ADR 0008 — Token-level streaming for Transformers

## Status

Accepted, 23 December 2026.

## Context

The Transformers adapter previously consumed `TextIteratorStreamer` text chunks and treated the first re-tokenised id of each chunk as a token event. Chunk boundaries are not token boundaries. That made client-observed decode throughput indefensible.

Installed Transformers 5.25.1 `BaseStreamer.put(value)` receives token tensors from `.generate()`.

## Decision

Use a token-id streamer. Skip the prompt payload, then yield one event per generated token id. Compute client decode throughput only from those token events. If a backend emits only text chunks, store `decode_tps_client` as null and label the event kind as `chunk`.

## Consequences

- TTFT on Transformers is the first client-observed generated token id.
- Chunked text can still be stored, but it is not used as a token clock.
- Historical Apple MLX JSONL is unchanged. Those runs already recorded MLX token ids.
