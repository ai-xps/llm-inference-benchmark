# ADR 0005: Qwen3 thinking disabled

## Status

Accepted

## Context

Qwen3 thinking mode can emit variable-length reasoning tokens and recommends sampling rather than greedy decoding.

## Decision

Prompts are rendered with `enable_thinking=False`. Generation uses temperature 0 and a fixed output-token cap.

## Consequences

The benchmark measures inference systems under a controlled decode length. It does not evaluate reasoning quality.
