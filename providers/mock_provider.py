"""
Demo odds provider. Fully offline. Jitters a fixed pool of games so the
terminal has something to render with zero credentials.

This is the default provider — runs out of the box, no API key required.
Swap to the odds_api provider to pull real lines.
"""
from __future__ import annotations

import random
from datetime import datetime, timezone

from .base import OddsProvider


BOOKS = ("FD", "DK", "MGM", "CSR")

SPORTS_POOL = [
    {"id": 1, "league": "NFL", "away": "LV Raiders",   "home": "KC Chiefs",    "odds": {"FD": -115, "DK": -112, "MGM": -118, "CSR": -110}, "model_prob": 58.2},
    {"id": 2, "league": "NBA", "away": "BOS Celtics",  "home": "LA Lakers",    "odds": {"FD": +105, "DK": +108, "MGM": +102, "CSR": +110}, "model_prob": 52.8},
    {"id": 3, "league": "MLB", "away": "NY Yankees",   "home": "CHC Cubs",     "odds": {"FD": -140, "DK": -138, "MGM": -145, "CSR": -135}, "model_prob": 59.1},
    {"id": 4, "league": "NFL", "away": "DAL Cowboys",  "home": "PHI Eagles",   "odds": {"FD": +115, "DK": +118, "MGM": +110, "CSR": +120}, "model_prob": 45.3},
    {"id": 5, "league": "NBA", "away": "GSW Warriors", "home": "DEN Nuggets",  "odds": {"FD": -105, "DK": -108, "MGM": -102, "CSR": -110}, "model_prob": 54.7},
    {"id": 6, "league": "MLB", "away": "ATL Braves",   "home": "HOU Astros",   "odds": {"FD": +125, "DK": +128, "MGM": +122, "CSR": +130}, "model_prob": 48.2},
    {"id": 7, "league": "NFL", "away": "BUF Bills",    "home": "MIA Dolphins", "odds": {"FD": -130, "DK": -128, "MGM": -135, "CSR": -125}, "model_prob": 57.8},
    {"id": 8, "league": "NBA", "away": "PHX Suns",     "home": "OKC Thunder",  "odds": {"FD": +135, "DK": +138, "MGM": +132, "CSR": +140}, "model_prob": 44.1},
    {"id": 9, "league": "MLB", "away": "LA Dodgers",   "home": "SF Giants",    "odds": {"FD": -155, "DK": -152, "MGM": -158, "CSR": -150}, "model_prob": 62.4},
]

NEWS_POOL = [
    ("ESPN",     "Patrick Mahomes",  "KC Chiefs",    "Limited in practice — ankle",      "HIGH"),
    ("Athletic", "Jayson Tatum",     "BOS Celtics",  "Cleared — no injury designation",  "MED"),
    ("ESPN",     "Freddie Freeman",  "LA Dodgers",   "Day-to-day — wrist soreness",      "MED"),
    ("Athletic", "Josh Allen",       "BUF Bills",    "Full practice — no designation",   "LOW"),
    ("ESPN",     "LeBron James",     "LA Lakers",    "Questionable — left knee",         "HIGH"),
    ("Athletic", "Jalen Hurts",      "PHI Eagles",   "Upgraded to full participant",     "MED"),
    ("ESPN",     "Nikola Jokic",     "DEN Nuggets",  "Rest day — will not play",         "HIGH"),
    ("Athletic", "Ronald Acuna Jr.", "ATL Braves",   "Cleared from IL — starting today", "HIGH"),
    ("Reuters",  "Stephen Curry",    "GSW Warriors", "Listed probable — minor illness",  "LOW"),
    ("ESPN",     "Tyreek Hill",      "MIA Dolphins", "Questionable — foot injury",       "MED"),
    ("Athletic", "Manny Machado",    "SD Padres",    "Out 4-6 weeks — finger fracture",  "HIGH"),
    ("Reuters",  "Saquon Barkley",   "PHI Eagles",   "Returns to practice — full go",    "MED"),
    ("ESPN",     "Anthony Davis",    "LA Lakers",    "Upgraded to questionable",         "MED"),
    ("Athletic", "Aaron Judge",      "NY Yankees",   "Benched for rest day",             "MED"),
    ("Reuters",  "Luka Doncic",      "DAL Mavs",     "Full go — no restrictions",        "LOW"),
]


class MockProvider(OddsProvider):
    name = "mock"

    def __init__(self):
        self.games = [{**g, "odds": dict(g["odds"])} for g in SPORTS_POOL]
        self.news_counter = 0

    def _jitter(self) -> list:
        moves = []
        n = random.randint(1, 3)
        for _ in range(n):
            g = random.choice(self.games)
            book = random.choice(BOOKS)
            delta = random.choice([-4, -3, -2, -1, 1, 2, 3, 4])
            old = g["odds"][book]
            new = old + delta
            if -180 <= new <= +180 and new != 0 and abs(new) >= 100:
                g["odds"][book] = new
                moves.append({
                    "game_id": g["id"],
                    "game": f"{g['away']} @ {g['home']}",
                    "book": book,
                    "from": old,
                    "to": new,
                    "dir": "UP" if delta > 0 else "DN",
                })
        return moves

    def _next_news(self) -> dict:
        self.news_counter += 1
        src, player, team, headline, impact = NEWS_POOL[(self.news_counter - 1) % len(NEWS_POOL)]
        return {
            "id": self.news_counter,
            "source": src,
            "player": player,
            "team": team,
            "headline": headline,
            "impact": impact,
            "time": datetime.now(timezone.utc),
        }

    def scan(self) -> dict:
        moves = self._jitter()
        return {
            "games": [{**g, "odds": dict(g["odds"])} for g in self.games],
            "moves": moves,
            "news": self._next_news(),
        }
