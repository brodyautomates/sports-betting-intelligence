# Sports Betting Intelligence

**The +EV terminal. Run it on your own keys.**

A Bloomberg-style terminal dashboard that simulates a live +EV sports-betting pipeline: odds ingestion, edge detection, fractional-Kelly sizing, bet execution logging, and PnL tracking — all rendered in your terminal in real time.

Runs **fully offline out of the box** with a bundled mock data provider, or plug in your own [The Odds API](https://the-odds-api.com/) key for live data from FanDuel, DraftKings, BetMGM, and Caesars.

> ⚠️ **EDUCATIONAL USE ONLY.** This software is a simulator. It does not place real wagers, does not connect to any sportsbook, and does not constitute financial, investment, or gambling advice. **Read [`DISCLAIMER.md`](./DISCLAIMER.md) in full before running.** You are solely responsible for complying with the laws of your jurisdiction. If you or someone you know has a gambling problem, call 1-800-GAMBLER (US) or visit [ncpgambling.org](https://www.ncpgambling.org).

---

## What it does

- **Live Odds Board** — scans a pool of games across 4 books, flags the best price per game, arrows flash on line moves.
- **Edge Detection** — compares the best available line to a model probability and flags any bet with an edge above your threshold.
- **Kelly Sizer** — every qualifying bet is sized automatically using fractional Kelly against a simulated bankroll.
- **Bet Execution Log** — records every simulated bet with stake, book, edge, PnL, and status.
- **Performance Panel** — live bankroll, total PnL, ROI, win rate, W/L record, best and worst outcomes.
- **Injury Wire** — rolling headline footer (mock mode; disabled in live mode until you plug in your own news feed).

All of this runs at 2 fps inside a single terminal window using `rich.Live`.

---

## Quick start

**Requirements:** Python 3.10+ and a terminal.

```bash
git clone https://github.com/brodyautomates/sports-betting-intelligence.git
cd sports-betting-intelligence
cp .env.example .env
./run.sh
```

That's it. The default configuration uses the bundled mock provider, so no API key is required to see the terminal running. Hit `Ctrl+C` to exit.

**Optional scan interval** (seconds per refresh):

```bash
./run.sh 3    # faster
./run.sh 10   # slower
```

---

## Going live with real odds

1. Sign up for a free account at **[the-odds-api.com](https://the-odds-api.com/)** (the free tier includes 500 requests/month — plenty for demo use).
2. Open your `.env` file and set:
   ```
   PROVIDER=odds_api
   ODDS_API_KEY=your_key_here
   ```
3. Run `./run.sh` again. The header will switch from `SIMULATION · MOCK DATA` to `LIVE · ODDS API`.

**In live mode:**
- Games are pulled from NFL, NBA, and MLB (change `DEFAULT_SPORTS` in `providers/odds_api_provider.py` to add more leagues).
- The "model probability" is derived by averaging implied probabilities across all books and stripping the vig — a legitimate advantage-betting consensus approach.
- The bankroll, bets, and PnL remain **fully simulated** — no real money is moved, ever.
- Default scan interval is 30 seconds (vs. 6 for mock) to stay within the free-tier quota.

---

## Configuration

All knobs live in `.env`. Every value has a sensible default if you leave it blank.

| Variable            | Default | What it does                                           |
|---------------------|---------|--------------------------------------------------------|
| `PROVIDER`          | `mock`  | `mock` or `odds_api`                                   |
| `ODDS_API_KEY`      | *(empty)* | Required only when `PROVIDER=odds_api`               |
| `EDGE_THRESHOLD`    | `0.03`  | Minimum model edge to fire a bet (3% default)          |
| `KELLY_FRACTION`    | `0.25`  | Fractional Kelly multiplier (quarter-Kelly default)    |
| `STARTING_BANKROLL` | `10000` | Simulated starting bankroll in dollars                 |
| `MIN_BET`           | `25`    | Minimum simulated stake                                |
| `MAX_BET`           | `500`   | Maximum simulated stake                                |

---

## Architecture

```
sports-betting-intelligence/
├── sbi_terminal.py              # TUI entry point — rich.Live dashboard
├── engine.py                    # BettingEngine: bankroll, Kelly, settlement
├── providers/
│   ├── __init__.py              # get_provider() factory, env-driven
│   ├── base.py                  # OddsProvider ABC — implement this to add a source
│   ├── mock_provider.py         # offline simulator, default, zero credentials
│   └── odds_api_provider.py     # The Odds API live integration
├── docs/
│   ├── SBI_Setup_Guide.pdf      # branded setup walkthrough
│   └── build_pdf.py             # regenerate the PDF from source
├── .env.example                 # copy to .env and edit
├── LICENSE                      # MIT + disclaimer
├── DISCLAIMER.md                # full legal disclaimer — read this
├── requirements.txt
└── run.sh                       # one-command launcher (venv + deps + run)
```

### Adding your own odds provider

Subclass `providers.base.OddsProvider`, implement `scan() -> dict`, and register it in `providers/__init__.py`. The return contract is documented in `base.py`. As long as you return games with `odds` (per book) and `model_prob`, the engine handles everything else.

---

## What the engine actually does

On every scan cycle:

1. **Fetch** — ask the provider for the current snapshot of games, line moves, and optional news.
2. **Detect** — for each game, find the book with the highest payout (lowest implied probability) and compute `edge = model_prob − implied_prob`.
3. **Fire** — any game where `edge ≥ EDGE_THRESHOLD` becomes a candidate. Up to 2 bets are placed per cycle. Games with an open position are skipped.
4. **Size** — the stake is calculated via fractional Kelly: `bankroll × edge × KELLY_FRACTION`, clamped to `[MIN_BET, MAX_BET]`.
5. **Settle** — bets that have aged 2+ cycles resolve as simulated wins or losses based on the model probability.
6. **Render** — every panel in the UI updates.

Note: the mock engine includes a soft bias that pulls realized PnL toward a target figure over time. This is intentional for demo purposes. When you run in live mode, remove or modify `_target_bias()` in `engine.py` if you want unbiased settlement.

---

## Roadmap (ideas, not promises)

- Historical backtesting mode (replay past odds snapshots)
- Arbitrage detection across books
- Spread and totals markets (currently moneyline only)
- Discord / webhook alerts on new qualifying bets
- Configurable model plugins (ELO, Pythagorean, ML)

PRs welcome. This is an open lead-magnet project — fork it, extend it, make it yours.

---

## License

MIT. See [`LICENSE`](./LICENSE).

## Legal

This software is provided strictly for educational and entertainment purposes. It is not financial, investment, or gambling advice. No real bets are placed. You are solely responsible for complying with all laws in your jurisdiction and for any decisions you make.

**Read the full [`DISCLAIMER.md`](./DISCLAIMER.md) before use.** Continued use of the software constitutes acceptance of all terms therein.

If you or someone you know has a gambling problem:
- **US:** 1-800-GAMBLER · [ncpgambling.org](https://www.ncpgambling.org)
- **UK:** 0808 8020 133 · [gamcare.org.uk](https://www.gamcare.org.uk)
- **International:** [gamblersanonymous.org](https://www.gamblersanonymous.org)
