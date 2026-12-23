# ADR 0002: Missing metrics are null

## Status

Accepted

## Context

Zero is a valid measurement. Using zero for unavailable prefill or memory would corrupt summaries.

## Decision

Unavailable metrics are stored as JSON `null` and omitted from numeric summaries.

## Consequences

Reports can distinguish "not measured" from "measured as zero".
