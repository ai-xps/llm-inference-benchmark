"""Typed errors with CLI exit codes. Failures are never swallowed."""

from __future__ import annotations


class InferenceBenchError(Exception):
    """Base error for expected benchmark failures."""

    exit_code = 1

    def __init__(self, message: str, *, exit_code: int | None = None) -> None:
        super().__init__(message)
        if exit_code is not None:
            self.exit_code = exit_code


class ConfigError(InferenceBenchError):
    exit_code = 1


class BackendUnavailableError(InferenceBenchError):
    exit_code = 2


class WeightsMissingError(InferenceBenchError):
    exit_code = 3


class PromptConstructionError(InferenceBenchError):
    exit_code = 1
