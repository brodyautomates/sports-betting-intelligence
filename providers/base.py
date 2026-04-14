"""Provider interface — any odds source plugs into the engine through this."""
from __future__ import annotations

from abc import ABC, abstractmethod


class OddsProvider(ABC):
    """A provider returns a normalized snapshot of games and line moves per scan."""

    name: str = "base"

    @abstractmethod
    def scan(self) -> dict:
        """
        Return a dict:
          {
            "games": [
              {
                "id": int|str,
                "league": "NFL"|"NBA"|"MLB"|...,
                "away": str,
                "home": str,
                "odds": {book_code: american_odds_int, ...},
                "model_prob": float,   # 0-100, probability HOME wins per the model
              },
              ...
            ],
            "moves": [
              {"game_id": ..., "book": str, "from": int, "to": int, "dir": "UP"|"DN", "game": str},
              ...
            ],
            "news": dict | None,
          }
        """
        raise NotImplementedError
