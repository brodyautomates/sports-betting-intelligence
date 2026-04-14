"""Provider factory. Reads PROVIDER from env and returns an OddsProvider."""
from __future__ import annotations

import os

from .base import OddsProvider
from .mock_provider import MockProvider


def get_provider(name: str | None = None) -> OddsProvider:
    name = (name or os.environ.get("PROVIDER", "mock")).strip().lower()
    if name == "mock":
        return MockProvider()
    if name in ("odds_api", "theoddsapi", "odds-api"):
        from .odds_api_provider import OddsApiProvider
        return OddsApiProvider()
    raise ValueError(f"Unknown PROVIDER={name!r}. Use 'mock' or 'odds_api'.")


__all__ = ["OddsProvider", "MockProvider", "get_provider"]
