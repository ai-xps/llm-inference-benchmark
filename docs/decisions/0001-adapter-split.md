# ADR 0001: Shared engine, separate adapters

## Status

Accepted

## Context

MLX and CUDA are different execution environments. Sharing low-level timers would hide synchronisation and memory-model differences.

## Decision

The runner owns orchestration and persistence. Adapters own load, tokenize, stream, runtime metadata and native memory.

## Consequences

Cross-platform comparison stays at the metric-definition layer. Device-specific bugs remain isolated.
