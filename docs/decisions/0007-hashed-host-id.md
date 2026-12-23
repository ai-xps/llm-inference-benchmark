# ADR 0007: Hashed host identity

## Status

Accepted

## Context

Raw hardware serial numbers are unnecessary for reproducibility and should not be published.

## Decision

`host_id` is the SHA-256 of hostname plus machine UUID. Serial numbers are not written to snapshots or JSONL.

## Consequences

Public results can still distinguish hosts without exposing device serials.
