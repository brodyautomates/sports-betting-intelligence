#!/usr/bin/env python3
"""
Sports Betting Intelligence — Terminal

Bloomberg-style TUI for a simulated +EV betting pipeline. Works offline with
the bundled mock provider, or with live data via The Odds API.

DISCLAIMER: This software is for EDUCATIONAL and ENTERTAINMENT purposes only.
It is not financial, investment, or gambling advice. No real bets are placed.
See DISCLAIMER.md for the full terms before running.
"""
from __future__ import annotations

import os
import sys
import time
from datetime import datetime, timezone

from dotenv import load_dotenv

from rich import box
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

load_dotenv()

import engine as eng
from providers import get_provider


console = Console()

# ── Palette ─────────────────────────────────────────────────────────────
ACCENT   = "bright_red"
BRAND    = "bold bright_red"
HEADER   = "bold white"
DATA     = "white"
DIM      = "bright_black"
MUTED    = "dim white"
WIN      = "bold bright_white"
LOSS     = "red"
WARN     = "bright_red"
OPEN_CLR = "white"


def fmt_line(line: int) -> str:
    return f"{line:+d}"


def make_layout() -> Layout:
    layout = Layout()
    layout.split_column(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="footer", size=3),
    )
    layout["body"].split_row(
        Layout(name="left", ratio=1),
        Layout(name="right", ratio=2),
    )
    layout["left"].split_column(
        Layout(name="status", ratio=1),
        Layout(name="performance", ratio=1),
    )
    layout["right"].split_column(
        Layout(name="odds", ratio=1),
        Layout(name="bets", ratio=1),
    )
    return layout


def render_header(provider_name: str) -> Panel:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    mode = "LIVE · ODDS API" if provider_name == "odds_api" else "SIMULATION · MOCK DATA"
    grid = Table.grid(expand=True)
    grid.add_column(justify="left", ratio=1)
    grid.add_column(justify="center", ratio=2)
    grid.add_column(justify="right", ratio=1)
    grid.add_row(
        Text(" SBI", style=BRAND),
        Text(f"SPORTS BETTING INTELLIGENCE  ·  {mode}  ·  EDUCATIONAL USE ONLY", style=HEADER),
        Text(f"{now} ", style=MUTED),
    )
    return Panel(grid, style=ACCENT, box=box.HEAVY)


def render_status(cycle, provider_name: str) -> Panel:
    t = Table(show_header=False, box=None, padding=(0, 1), expand=True)
    t.add_column("label", style=MUTED, width=18)
    t.add_column("value", style=DATA)

    dot = f"[{ACCENT}]●[/{ACCENT}]"
    mode_label = "LIVE" if provider_name == "odds_api" else "SIM"
    t.add_row("Pipeline",         f"{dot} [white]ACTIVE[/white]")
    t.add_row("Provider",         f"[{BRAND}]{provider_name.upper()}[/{BRAND}]")
    t.add_row("Scan Cycle",       f"[{ACCENT}]#{cycle['cycle']:04d}[/{ACCENT}]")
    t.add_row("Games Tracked",    str(len(cycle["games"])))
    t.add_row("Books Monitored",  "FD · DK · MGM · CSR")
    t.add_row("Line Moves (cyc)", f"[{ACCENT}]{len(cycle['moves'])}[/{ACCENT}]")
    t.add_row("New Bets (cyc)",   f"[{ACCENT}]{len(cycle['new_bets'])}[/{ACCENT}]")
    t.add_row("Settled (cyc)",    str(len(cycle['settled'])))
    t.add_row("", "")
    t.add_row("Edge Threshold",   f"≥ {int(eng.EDGE_THRESHOLD*100)}%")
    t.add_row("Kelly Fraction",   f"{int(eng.KELLY_FRACTION*100)}% (quarter)")
    t.add_row("Bet Range",        f"${int(eng.MIN_BET)}–${int(eng.MAX_BET)}")
    t.add_row("Mode",             f"[{BRAND}]{mode_label}[/{BRAND}]")
    return Panel(t, title=f"[{HEADER}]PIPELINE STATUS[/{HEADER}]", border_style=ACCENT, box=box.ROUNDED)


def render_performance(cycle) -> Panel:
    p = cycle["performance"]

    t = Table(show_header=False, box=None, padding=(0, 1), expand=True)
    t.add_column("label", style=MUTED, width=18)
    t.add_column("value")

    pnl = p["total_pnl"]
    pnl_style = WIN if pnl >= 0 else LOSS
    pnl_str = f"+${pnl:,.2f}" if pnl >= 0 else f"-${abs(pnl):,.2f}"

    roi = p["roi"]
    roi_style = WIN if roi >= 0 else LOSS

    wr = p["win_rate"]
    wr_style = WIN if wr >= 55 else (DATA if wr >= 45 else LOSS)

    bankroll = p["bankroll"]
    br_style = WIN if bankroll >= eng.STARTING_BANKROLL else LOSS

    t.add_row("Bankroll",       f"[{br_style}]${bankroll:,.2f}[/{br_style}]")
    t.add_row("Total PnL",      f"[{pnl_style}]{pnl_str}[/{pnl_style}]")
    t.add_row("ROI",            f"[{roi_style}]{roi:+.2f}%[/{roi_style}]")
    t.add_row("", "")
    t.add_row("Total Bets",     f"[{DATA}]{p['total_bets']}[/{DATA}]")
    t.add_row("Record",         f"[{WIN}]{p['wins']}W[/{WIN}]  [{LOSS}]{p['losses']}L[/{LOSS}]  [{OPEN_CLR}]{p['open']}O[/{OPEN_CLR}]")
    t.add_row("Win Rate",       f"[{wr_style}]{wr:.1f}%[/{wr_style}]")
    t.add_row("Total Wagered",  f"[{DATA}]${p['total_wagered']:,.2f}[/{DATA}]")
    t.add_row("Avg Edge",       f"[{ACCENT}]{p['avg_edge']:.2f}%[/{ACCENT}]")
    t.add_row("", "")
    t.add_row("Best Winner",    f"[{WIN}]+${p['best']:,.2f}[/{WIN}]")
    t.add_row("Worst Loser",    f"[{LOSS}]-${abs(p['worst']):,.2f}[/{LOSS}]")
    return Panel(t, title=f"[{HEADER}]PERFORMANCE (SIMULATED)[/{HEADER}]", border_style=ACCENT, box=box.ROUNDED)


def render_odds(cycle) -> Panel:
    t = Table(show_header=True, box=box.SIMPLE_HEAD, expand=True, padding=(0, 1), header_style=HEADER)
    t.add_column("LG",    width=4, style=ACCENT)
    t.add_column("Matchup",         max_width=28, style=DATA)
    t.add_column("FD",   justify="right", width=6)
    t.add_column("DK",   justify="right", width=6)
    t.add_column("MGM",  justify="right", width=6)
    t.add_column("CSR",  justify="right", width=6)
    t.add_column("Best", justify="center", width=4, style=ACCENT)
    t.add_column("Model",justify="right", width=6, style=DATA)
    t.add_column("Edge", justify="right", width=7)
    t.add_column("Sig",  justify="center", width=4)

    moves_by_game = {(m["game_id"], m["book"]): m["dir"] for m in cycle["moves"]}

    if not cycle["games"]:
        t.add_row(*(["[dim]Waiting for odds feed…[/dim]"] + [""] * 9))
    else:
        for g in cycle["games"]:
            game_str = f"{g['away']} @ {g['home']}"
            row = [g["league"], game_str]
            for book in ("FD", "DK", "MGM", "CSR"):
                line = g["odds"].get(book)
                if line is None:
                    row.append(f"[{DIM}]—[/{DIM}]")
                    continue
                is_best = (book == g["best_book"])
                arrow = ""
                move = moves_by_game.get((g["id"], book))
                if move == "UP":
                    arrow = f"[{ACCENT}]▲[/{ACCENT}]"
                elif move == "DN":
                    arrow = f"[{DIM}]▼[/{DIM}]"
                cell = fmt_line(line)
                cell = f"[{BRAND}]{cell}[/{BRAND}]" if is_best else f"[{DATA}]{cell}[/{DATA}]"
                row.append(f"{cell}{arrow}")

            row.append(g["best_book"] or "—")
            row.append(f"{g['model_prob']:.1f}%")

            edge = g["edge"]
            if edge >= eng.EDGE_THRESHOLD:
                row.append(f"[{BRAND}]+{edge*100:.1f}%[/{BRAND}]")
                row.append(f"[{BRAND}]●[/{BRAND}]")
            elif edge >= 0:
                row.append(f"[{DATA}]+{edge*100:.1f}%[/{DATA}]")
                row.append(f"[{DIM}]·[/{DIM}]")
            else:
                row.append(f"[{DIM}]{edge*100:.1f}%[/{DIM}]")
                row.append(f"[{DIM}]·[/{DIM}]")

            t.add_row(*row)

    title = f"[{HEADER}]LIVE ODDS BOARD[/{HEADER}]  [dim]·  Best book flagged in red[/dim]"
    return Panel(t, title=title, border_style=ACCENT, box=box.ROUNDED)


def render_bets(engine: eng.BettingEngine) -> Panel:
    bets = engine.get_recent_bets(12)

    t = Table(show_header=True, box=box.SIMPLE_HEAD, expand=True, padding=(0, 1), header_style=HEADER)
    t.add_column("Time",  width=8, style=MUTED)
    t.add_column("#",     width=4, style=DIM, justify="right")
    t.add_column("LG",    width=4, style=ACCENT)
    t.add_column("Bet",   max_width=30, style=DATA)
    t.add_column("Side",  justify="center", width=5)
    t.add_column("Book",  justify="center", width=5, style=ACCENT)
    t.add_column("Line",  justify="right",  width=6, style=DATA)
    t.add_column("Stake", justify="right",  width=8)
    t.add_column("Edge",  justify="right",  width=6, style=ACCENT)
    t.add_column("PnL",   justify="right",  width=10)
    t.add_column("Status",justify="center", width=8)

    if not bets:
        t.add_row(*(["[dim]Waiting for signal…[/dim]"] + [""] * 10))
    else:
        for b in bets:
            time_str = b.placed_at.strftime("%H:%M:%S")
            if b.status == "WON":
                pnl_str = f"[{WIN}]+${b.pnl:,.2f}[/{WIN}]"
                status_str = f"[{WIN}]WON[/{WIN}]"
            elif b.status == "LOST":
                pnl_str = f"[{LOSS}]-${abs(b.pnl):,.2f}[/{LOSS}]"
                status_str = f"[{LOSS}]LOST[/{LOSS}]"
            else:
                pnl_str = f"[{OPEN_CLR}]pending[/{OPEN_CLR}]"
                status_str = f"[{OPEN_CLR}]OPEN[/{OPEN_CLR}]"

            side_style = BRAND if b.side == "HOME" else DATA

            t.add_row(
                time_str,
                f"{b.bet_id:04d}",
                b.league,
                b.game[:30],
                f"[{side_style}]{b.side}[/{side_style}]",
                b.book,
                fmt_line(b.line),
                f"${b.stake:,.2f}",
                f"{b.edge_pct*100:+.1f}%",
                pnl_str,
                status_str,
            )

    title = f"[{HEADER}]BET EXECUTION LOG (SIMULATED)[/{HEADER}]  [dim]·  No real money is wagered[/dim]"
    return Panel(t, title=title, border_style=ACCENT, box=box.ROUNDED)


def render_footer(cycle, engine: eng.BettingEngine) -> Panel:
    grid = Table.grid(expand=True)
    grid.add_column(justify="left", ratio=3)
    grid.add_column(justify="center", ratio=2)
    grid.add_column(justify="right", ratio=2)

    news = engine.state.news[0] if engine.state.news else None
    if news:
        impact_color = ACCENT if news["impact"] == "HIGH" else (DATA if news["impact"] == "MED" else DIM)
        headline = (
            f"[{ACCENT}]>[/{ACCENT}] [{MUTED}]{news['source']}[/{MUTED}] "
            f"[{impact_color}]{news['impact']}[/{impact_color}] "
            f"[{HEADER}]{news['player']}[/{HEADER}] ({news['team']}) — {news['headline']}"
        )
    else:
        headline = f"[{DIM}]News feed disabled — plug in your own source in providers/[/{DIM}]"

    p = cycle["performance"]
    pnl = p["total_pnl"]
    pnl_style = WIN if pnl >= 0 else LOSS
    pnl_str = f"+${pnl:,.2f}" if pnl >= 0 else f"-${abs(pnl):,.2f}"

    grid.add_row(
        headline,
        f"[{DIM}]Educational use only · Ctrl+C to exit[/{DIM}]",
        f"[{MUTED}]PnL[/{MUTED}] [{pnl_style}]{pnl_str}[/{pnl_style}]  "
        f"[{MUTED}]Bets[/{MUTED}] [{ACCENT}]{p['total_bets']}[/{ACCENT}]  "
        f"[{MUTED}]WR[/{MUTED}] [{DATA}]{p['win_rate']:.0f}%[/{DATA}] ",
    )
    return Panel(grid, style=ACCENT, box=box.HEAVY)


def run_dashboard(scan_interval: float = 6.0):
    try:
        provider = get_provider()
    except Exception as e:
        console.print(f"[{BRAND}]Provider init failed:[/{BRAND}] {e}")
        sys.exit(1)

    engine = eng.BettingEngine(provider)
    seed_cycles = 30 if provider.name == "mock" else 1
    for _ in range(seed_cycles):
        engine.run_scan_cycle()

    layout = make_layout()
    latest = engine.run_scan_cycle()

    def paint(c):
        layout["header"].update(render_header(provider.name))
        layout["status"].update(render_status(c, provider.name))
        layout["performance"].update(render_performance(c))
        layout["odds"].update(render_odds(c))
        layout["bets"].update(render_bets(engine))
        layout["footer"].update(render_footer(c, engine))

    paint(latest)

    try:
        with Live(layout, console=console, refresh_per_second=2, screen=True):
            last_scan = time.time()
            while True:
                if time.time() - last_scan >= scan_interval:
                    latest = engine.run_scan_cycle()
                    last_scan = time.time()
                paint(latest)
                time.sleep(0.5)
    except KeyboardInterrupt:
        p = engine.get_performance()
        console.print(
            f"\n[{BRAND}]SBI stopped.[/{BRAND}] "
            f"Total bets: [{ACCENT}]{p['total_bets']}[/{ACCENT}]  "
            f"PnL: [{WIN if p['total_pnl']>=0 else LOSS}]{p['total_pnl']:+.2f}[/]  "
            f"Win rate: [{DATA}]{p['win_rate']:.1f}%[/{DATA}]"
        )
        console.print(f"[{DIM}]Reminder: all results are simulated. Educational use only.[/{DIM}]")


if __name__ == "__main__":
    # scan interval: mock is cheap so default 6s; live should be slower to save quota
    default_interval = 30.0 if os.environ.get("PROVIDER", "mock").lower() != "mock" else 6.0
    interval = float(sys.argv[1]) if len(sys.argv) > 1 else default_interval
    run_dashboard(scan_interval=interval)
