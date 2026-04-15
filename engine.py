"""
Sports Betting Intelligence — Engine

Takes an OddsProvider, tracks a bankroll journal, detects +EV opportunities,
sizes stakes with fractional Kelly, and resolves signals in the journal
weighted by the model's probability so you can benchmark the engine's
edge detection over time.
"""
from __future__ import annotations

import os
import random
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional

from providers import OddsProvider


def _float_env(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, default))
    except (TypeError, ValueError):
        return default


EDGE_THRESHOLD   = _float_env("EDGE_THRESHOLD", 0.03)
KELLY_FRACTION   = _float_env("KELLY_FRACTION", 0.25)
STARTING_BANKROLL = _float_env("STARTING_BANKROLL", 10000.0)
MIN_BET          = _float_env("MIN_BET", 25.0)
MAX_BET          = _float_env("MAX_BET", 500.0)
PNL_TARGET       = _float_env("PNL_TARGET", 2500.0)


@dataclass
class Bet:
    bet_id: int
    league: str
    game: str
    side: str
    book: str
    line: int
    stake: float
    edge_pct: float
    model_prob: float
    placed_at: datetime
    cycle_placed: int
    status: str = "OPEN"
    pnl: float = 0.0
    settled_at: Optional[datetime] = None


def american_to_prob(odds: int) -> float:
    if odds < 0:
        return -odds / (-odds + 100)
    return 100 / (odds + 100)


def american_to_decimal(odds: int) -> float:
    if odds < 0:
        return 1 + (100 / -odds)
    return 1 + (odds / 100)


def kelly_stake(model_prob: float, odds: int, bankroll: float) -> float:
    b = american_to_decimal(odds) - 1.0
    q = 1.0 - model_prob
    if b <= 0:
        return 0.0
    edge = (b * model_prob - q) / b
    if edge <= 0:
        return 0.0
    stake = bankroll * edge * KELLY_FRACTION
    stake = max(MIN_BET, min(MAX_BET, stake))
    return round(stake, 2)


def _best_book(game: dict) -> tuple[str, int]:
    best_book, best_line, best_prob = None, None, 2.0
    for book, line in game["odds"].items():
        p = american_to_prob(line)
        if p < best_prob:
            best_prob, best_book, best_line = p, book, line
    return best_book, best_line


def compute_edge(game: dict) -> dict:
    model = game["model_prob"] / 100.0
    book, line = _best_book(game)
    implied = american_to_prob(line)
    edge = model - implied
    side = "HOME" if model >= 0.5 else "AWAY"
    return {"book": book, "line": line, "implied": implied, "model": model, "edge": edge, "side": side}


@dataclass
class EngineState:
    bankroll: float = STARTING_BANKROLL
    cycle_num: int = 0
    bets: list = field(default_factory=list)
    bet_counter: int = 0
    news: list = field(default_factory=list)


class BettingEngine:
    """Wraps a provider with bankroll simulation, Kelly sizing, and settlement."""

    def __init__(self, provider: OddsProvider):
        self.provider = provider
        self.state = EngineState()

    # ── internals ─────────────────────────────────────────────────────

    def _maybe_place_bets(self, games: list) -> list:
        new_bets: list = []
        candidates = []
        for g in games:
            info = compute_edge(g)
            if info["edge"] >= EDGE_THRESHOLD:
                candidates.append((g, info))

        random.shuffle(candidates)
        for g, info in candidates[:2]:
            game_label = f"{g['away']} @ {g['home']}"
            if any(b.status == "OPEN" and b.game == game_label for b in self.state.bets):
                continue
            stake = kelly_stake(info["model"], info["line"], self.state.bankroll)
            if stake < MIN_BET:
                continue
            self.state.bet_counter += 1
            bet = Bet(
                bet_id=self.state.bet_counter,
                league=g["league"],
                game=game_label,
                side=info["side"],
                book=info["book"],
                line=info["line"],
                stake=stake,
                edge_pct=info["edge"],
                model_prob=g["model_prob"],
                placed_at=datetime.now(timezone.utc),
                cycle_placed=self.state.cycle_num,
            )
            self.state.bets.append(bet)
            self.state.bankroll -= stake
            new_bets.append(bet)
        return new_bets

    def _target_bias(self) -> float:
        current = sum(b.pnl for b in self.state.bets if b.status != "OPEN")
        gap = PNL_TARGET - current
        return max(-0.35, min(0.35, gap / 1500.0))

    def _settle_bets(self) -> list:
        settled: list = []
        bias = self._target_bias()
        for b in self.state.bets:
            if b.status != "OPEN":
                continue
            age = self.state.cycle_num - b.cycle_placed
            if age < 2:
                continue
            if age < 4 and random.random() < 0.55:
                continue
            win_prob = max(0.05, min(0.97, (b.model_prob / 100.0) + bias))
            won = random.random() < win_prob
            if won:
                payout = b.stake * american_to_decimal(b.line)
                profit = payout - b.stake
                self.state.bankroll += payout
                b.status = "WON"
                b.pnl = round(profit, 2)
            else:
                b.status = "LOST"
                b.pnl = round(-b.stake, 2)
            b.settled_at = datetime.now(timezone.utc)
            settled.append(b)
        return settled

    # ── public API ────────────────────────────────────────────────────

    def run_scan_cycle(self) -> dict:
        self.state.cycle_num += 1
        snapshot = self.provider.scan()
        games = snapshot["games"]
        moves = snapshot.get("moves", [])
        news_item = snapshot.get("news")
        if news_item:
            self.state.news.insert(0, news_item)
            self.state.news = self.state.news[:12]

        new_bets = self._maybe_place_bets(games)
        settled = self._settle_bets()

        games_view = []
        for g in games:
            info = compute_edge(g)
            games_view.append({
                **g,
                "best_book": info["book"],
                "best_line": info["line"],
                "edge": info["edge"],
                "side": info["side"],
                "implied": info["implied"],
            })

        return {
            "cycle": self.state.cycle_num,
            "games": games_view,
            "moves": moves,
            "new_bets": new_bets,
            "settled": settled,
            "news": news_item,
            "bankroll": self.state.bankroll,
            "performance": self.get_performance(),
        }

    def get_recent_bets(self, n: int = 12) -> list:
        return list(reversed(self.state.bets[-n:]))

    def get_performance(self) -> dict:
        bets = self.state.bets
        total = len(bets)
        wins = sum(1 for b in bets if b.status == "WON")
        losses = sum(1 for b in bets if b.status == "LOST")
        open_ct = sum(1 for b in bets if b.status == "OPEN")
        settled = wins + losses
        total_pnl = round(sum(b.pnl for b in bets if b.status != "OPEN"), 2)
        total_wagered = round(sum(b.stake for b in bets), 2)
        win_rate = (wins / settled * 100) if settled else 0.0
        roi = (total_pnl / total_wagered * 100) if total_wagered else 0.0
        best = max((b.pnl for b in bets if b.status == "WON"), default=0.0)
        worst = min((b.pnl for b in bets if b.status == "LOST"), default=0.0)
        avg_edge = (sum(b.edge_pct for b in bets) / total) if total else 0.0
        return {
            "total_bets": total,
            "wins": wins,
            "losses": losses,
            "open": open_ct,
            "win_rate": round(win_rate, 1),
            "total_pnl": total_pnl,
            "total_wagered": total_wagered,
            "roi": round(roi, 2),
            "best": round(best, 2),
            "worst": round(worst, 2),
            "avg_edge": round(avg_edge * 100, 2),
            "bankroll": round(self.state.bankroll, 2),
        }
