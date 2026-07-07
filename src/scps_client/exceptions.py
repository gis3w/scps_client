"""Custom exceptions for the SCPS client."""
from __future__ import annotations

from typing import Any


class SCPSError(Exception):
    """Base exception for all SCPS client errors."""


class SCPSHTTPError(SCPSError):
    """Raised when the HTTP layer returns a non-2xx (e.g. 401, 505) or a network error."""

    def __init__(self, status_code: int, message: str, body: Any = None):
        super().__init__(f"HTTP {status_code}: {message}")
        self.status_code = status_code
        self.body = body


class SCPSAPIError(SCPSError):
    """Raised when the WS responds with a failure code (1X/2X/3X)."""

    def __init__(
        self,
        code: str,
        message: str,
        detail: str | None = None,
        payload: dict | None = None,
    ):
        super().__init__(f"[{code}] {message}" + (f" - {detail}" if detail else ""))
        self.code = code
        self.message = message
        self.detail = detail
        self.payload = payload or {}


class SCPSAuthError(SCPSAPIError):
    """Raised specifically for authentication / invalid token issues (11, 12)."""
