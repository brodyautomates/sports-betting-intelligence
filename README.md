# Sports Betting Intelligence

**The +EV intelligence terminal. Run it on your own keys.**

A Bloomberg-style terminal that runs a live +EV sports-betting pipeline: real-time odds ingestion, edge detection, fractional-Kelly sizing, signal logging, and a performance journal — all rendered in your terminal in real time.

Point it at [The Odds API](https://the-odds-api.com/) and it becomes a working intelligence layer across FanDuel, DraftKings, BetMGM, and Caesars. **It finds the edges. The execution is yours.**

---

## What it does

- **Live Odds Board** — scans a pool of games across 4 books, flags the best price per game, arrows flash on line moves.
- **Edge Detection** — compares the best available line to a model probability and flags any bet with an edge above your threshold.
- **Kelly Sizer** — every qualifying bet is sized automatically using fractional Kelly against your configured bankroll.
- **Signal Log** — records every qualifying opportunity with stake, book, edge, PnL, and status.
- **Performance Journal** — live bankroll, total PnL, ROI, win rate, W/L record, best and worst outcomes.
- **News Footer** — rolling headline in demo mode; disabled in live mode until you plug in your own feed.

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

That's it. The default configuration uses the bundled demo provider, so no API key is required to see the terminal running. Hit `Ctrl+C` to exit.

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
3. Run `./run.sh` again. The header will switch from `DEMO FEED` to `LIVE FEED · ODDS API`.

**In live mode:**
- Games are pulled from NFL, NBA, and MLB (change `DEFAULT_SPORTS` in `providers/odds_api_provider.py` to add more leagues).
- The model probability is derived by averaging implied probabilities across all books and stripping the vig — a legitimate advantage-betting consensus approach.
- Default scan interval is 30 seconds (vs. 6 for demo) to stay within the free-tier quota.

---

## A Note on Execution

SBI is the intelligence engine. It ingests real odds, detects real +EV opportunities, sizes stakes with fractional Kelly, and logs every signal to a performance journal.

What it does not ship with is the execution hook — the layer that places bets on your behalf. Automated bet placement sits in a legal gray area I can't distribute inside a public repository, and I'm not going to pretend otherwise. If you choose to connect your own execution layer to the engine on your end, that's entirely your call. The `providers/` pattern is extensible by design — the interface is there waiting.

Everything on your side of that line is your decision.

---

## Configuration

All knobs live in `.env`. Every value has a sensible default if you leave it blank.

| Variable            | Default | What it does                                           |
|---------------------|---------|--------------------------------------------------------|
| `PROVIDER`          | `mock`  | `mock` (demo feed) or `odds_api` (live feed)           |
| `ODDS_API_KEY`      | *(empty)* | Required only when `PROVIDER=odds_api`               |
| `EDGE_THRESHOLD`    | `0.03`  | Minimum model edge to fire a signal (3% default)       |
| `KELLY_FRACTION`    | `0.25`  | Fractional Kelly multiplier (quarter-Kelly default)    |
| `STARTING_BANKROLL` | `10000` | Starting bankroll for the performance journal          |
| `MIN_BET`           | `25`    | Minimum stake size                                     |
| `MAX_BET`           | `500`   | Maximum stake size                                     |

---

## Architecture

```
sports-betting-intelligence/
├── sbi_terminal.py              # TUI entry point — rich.Live dashboard
├── engine.py                    # BettingEngine: bankroll, Kelly, journal
├── providers/
│   ├── __init__.py              # get_provider() factory, env-driven
│   ├── base.py                  # OddsProvider ABC — extend this to add a source
│   ├── mock_provider.py         # offline demo feed, default, zero credentials
│   └── odds_api_provider.py     # The Odds API live integration
├── docs/
│   ├── SBI_Setup_Guide.pdf      # branded setup walkthrough
│   └── build_pdf.py             # regenerate the PDF from source
├── .env.example                 # copy to .env and edit
├── LICENSE                      # MIT
├── DISCLAIMER.md                # legal notes — read before use
├── requirements.txt
└── run.sh                       # one-command launcher (venv + deps + run)
```

### Extending the provider layer

Subclass `providers.base.OddsProvider`, implement `scan() -> dict`, and register it in `providers/__init__.py`. The return contract is documented in `base.py`. As long as you return games with `odds` (per book) and `model_prob`, the engine handles everything else.

The same extension pattern applies if you want to wire in your own execution layer — keep it cleanly separated, plug it into the engine's bet-placement path, and the UI will reflect it.

---

## How the engine works

On every scan cycle:

1. **Fetch** — ask the provider for the current snapshot of games and line moves.
2. **Detect** — for each game, find the book with the highest payout (lowest implied probability) and compute `edge = model_prob − implied_prob`.
3. **Fire** — any game where `edge ≥ EDGE_THRESHOLD` becomes a qualifying signal. Up to 2 signals are logged per cycle. Games with an open position are skipped.
4. **Size** — the stake is calculated via fractional Kelly: `bankroll × edge × KELLY_FRACTION`, clamped to `[MIN_BET, MAX_BET]`.
5. **Journal** — bets that have aged 2+ cycles resolve in the journal based on the model probability, so you can benchmark the engine's edge detection over time.
6. **Render** — every panel in the UI updates.

---

## Roadmap (ideas, not promises)

- Historical backtesting mode (replay past odds snapshots)
- Arbitrage detection across books
- Spread and totals markets (currently moneyline only)
- Discord / webhook alerts on new qualifying signals
- Configurable model plugins (ELO, Pythagorean, ML)

PRs welcome. Fork it, extend it, make it yours.

---

## License

MIT. See [`LICENSE`](./LICENSE).

## Legal

This software is a +EV signal engine. The legal notes in [`DISCLAIMER.md`](./DISCLAIMER.md) cover liability, jurisdiction compliance, and responsible-gambling resources. Please read them before use. Continued use of the software constitutes acceptance of those terms.

If you or someone you know has a gambling problem:
- **US:** 1-800-GAMBLER · [ncpgambling.org](https://www.ncpgambling.org)
- **UK:** 0808 8020 133 · [gamcare.org.uk](https://www.gamcare.org.uk)
- **International:** [gamblersanonymous.org](https://www.gamblersanonymous.org)
