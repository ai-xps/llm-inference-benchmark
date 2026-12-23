# ADR 0004: Backend-specific memory names

## Status

Accepted

## Context

Apple unified memory, CUDA VRAM, ROCm memory and CPU RSS measure different things.

## Decision

Reports keep platform-specific labels. The system never adds or equates incompatible counters.

## Consequences

Cross-platform memory charts are not produced as a single ranking.
