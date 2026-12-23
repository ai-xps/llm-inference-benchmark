# ADR 0003: No automatic model download

## Status

Accepted

## Context

Core checkpoints are multi-gigabyte downloads. Hidden downloads make runs non-reproducible and can surprise the operator.

## Decision

Only `inference-bench prepare-models` downloads or converts weights. `run` fails with exit code 3 if local weights are absent.

## Consequences

A clean clone can run unit tests without network model access. Hardware runs require an explicit prepare step.
