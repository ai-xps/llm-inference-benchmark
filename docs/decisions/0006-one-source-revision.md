# ADR 0006: One pinned source revision

## Status

Accepted

## Context

Community MLX checkpoints may be converted with older tools or different revisions.

## Decision

Core BF16, 8-bit and 4-bit artefacts are converted locally from `Qwen/Qwen3-8B` revision `b968826d9c46dd6066d109eabc6255188de91218`.

## Consequences

Within the Apple track, quantisation cells share a source checkpoint. Cross-runtime comparisons remain indicative.
