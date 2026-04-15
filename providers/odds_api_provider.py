"""
Live odds provider backed by The Odds API (https://the-odds-api.com/).

Model probability is derived by de-vigging the consensus across all books:
  - Compute implied prob at every book for HOME and AWAY.
  - Average each side across books.
  - Normalize so home_avg + away_avg = 1.0 (strips the vig).
This gives an unbiased "true probability" estimate. Edge then appears at any
book whose posted implied prob on HOME is lower than that consensus.

This is a legitimate advantage-betting approach used by +EV operators.
It is one model among many — swap in your own by subclassing OddsProvider.
"""
from __future__ import annotations

import os
from typing import Optional

import requests

from .base import OddsProvider


BOOK_KEY_MAP = {
    "fanduel":      "FD",
    "draftkings":   "DK",
    "betmgm":       "MGM",
    "williamhill_us": "CSR",  # Caesars
}

LEAGUE_KEY_MAP = {
    "americanfootball_nfl": "NFL",
    "basketball_nba":       "NBA",
    "baseball_mlb":         "MLB",
    "icehockey_nhl":        "NHL",
}

DEFAULT_SPORTS = ("americanfootball_nfl", "basketball_nba", "baseball_mlb")


def american_to_prob(odds: int) -> float:
    if odds < 0:
        return -odds / (-odds + 100)
    return 100 / (odds + 100)


class OddsApiProvider(OddsProvider):
    name = "odds_api"

    def __init__(self, api_key: Optional[str] = None, sports: tuple = DEFAULT_SPORTS):
        self.api_key = api_key or os.environ.get("ODDS_API_KEY")
        if not self.api_key:
            raise RuntimeError(
                "ODDS_API_KEY is not set. Copy .env.example to .env and add your key, "
                "or set PROVIDER=mock to run offline."
            )
        self.sports = sports
        self._last_odds: dict = {}  # (game_id, book) -> american odds

    def _fetch_sport(self, sport_key: str) -> list:
        url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds"
        params = {
            "apiKey": self.api_key,
            "regions": "us",
            "markets": "h2h",
            "oddsFormat": "american",
        }
        try:
            r = requests.get(url, params=params, timeout=10)
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            return []

    def _normalize(self, raw_game: dict) -> Optional[dict]:
        league = LEAGUE_KEY_MAP.get(raw_game.get("sport_key"), raw_game.get("sport_title", "?"))
        home = raw_game.get("home_team", "")
        away = raw_game.get("away_team", "")
        if not home or not away:
            return None

        odds: dict = {}
        home_probs: list = []
        away_probs: list = []
        for bk in raw_game.get("bookmakers", []):
            code = BOOK_KEY_MAP.get(bk.get("key"))
            if not code:
                continue
            for market in bk.get("markets", []):
                if market.get("key") != "h2h":
                    continue
                home_price = away_price = None
                for o in market.get("outcomes", []):
                    if o.get("name") == home:
                        home_price = int(o.get("price", 0))
                    elif o.get("name") == away:
                        away_price = int(o.get("price", 0))
                if home_price is None or away_price is None:
                    continue
                odds[code] = home_price
                home_probs.append(american_to_prob(home_price))
                away_probs.append(american_to_prob(away_price))
                break

        if len(odds) < 2 or not home_probs or not away_probs:
            return None

        # De-vig the consensus to estimate true home-win probability.
        home_avg = sum(home_probs) / len(home_probs)
        away_avg = sum(away_probs) / len(away_probs)
        denom = home_avg + away_avg
        model_prob = (home_avg / denom) * 100.0 if denom > 0 else 50.0

        return {
            "id": raw_game.get("id"),
            "league": league,
            "away": away[:18],
            "home": home[:18],
            "odds": odds,
            "model_prob": round(model_prob, 1),
        }

    def _diff_moves(self, games: list) -> list:
        moves = []
        for g in games:
            for book, line in g["odds"].items():
                key = (g["id"], book)
                prev = self._last_odds.get(key)
                if prev is not None and prev != line:
                    moves.append({
                        "game_id": g["id"],
                        "game": f"{g['away']} @ {g['home']}",
                        "book": book,
                        "from": prev,
                        "to": line,
                        "dir": "UP" if line > prev else "DN",
                    })
                self._last_odds[key] = line
        return moves

    def scan(self) -> dict:
        games: list = []
        for sport in self.sports:
            for raw in self._fetch_sport(sport):
                norm = self._normalize(raw)
                if norm:
                    games.append(norm)
        games = games[:12]  # keep the UI tight

        moves = self._diff_moves(games)
        return {
            "games": games,
            "moves": moves,
            "news": None,  # live news feed not implemented — plug in your own
        }
