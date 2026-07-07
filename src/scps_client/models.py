"""Lightweight dataclasses for common SCPS payloads."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class LoginResult:
    code: str
    message: str
    token: str


@dataclass
class APIResponse:
    code: str
    message: str
    detail: str | None = None
    dataset: Any = None
    raw: dict | None = None
