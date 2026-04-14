"""
Generate docs/SBI_Setup_Guide.pdf.

Run from the repo root:
    python docs/build_pdf.py

Requires reportlab (in requirements.txt).
"""
from __future__ import annotations

import os
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    PageTemplate,
    PageBreak,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    NextPageTemplate,
)


HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "SBI_Setup_Guide.pdf")

RED     = colors.HexColor("#E10600")
DARK    = colors.HexColor("#111111")
GREY    = colors.HexColor("#555555")
LIGHT   = colors.HexColor("#EEEEEE")
WHITE   = colors.white


# ── Page templates ──────────────────────────────────────────────────────

def cover_page(canvas, doc):
    w, h = LETTER
    canvas.saveState()

    # Full red band across the top
    canvas.setFillColor(RED)
    canvas.rect(0, h - 2.4 * inch, w, 2.4 * inch, fill=1, stroke=0)

    # SBI mark
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica-Bold", 46)
    canvas.drawString(0.75 * inch, h - 1.5 * inch, "SBI")

    canvas.setFont("Helvetica", 11)
    canvas.drawString(0.75 * inch, h - 1.85 * inch, "SPORTS BETTING INTELLIGENCE")

    # Divider bar
    canvas.setFillColor(DARK)
    canvas.rect(0, h - 2.5 * inch, w, 0.08 * inch, fill=1, stroke=0)

    # Footer bar
    canvas.setFillColor(DARK)
    canvas.rect(0, 0, w, 0.55 * inch, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(0.75 * inch, 0.22 * inch,
                      "EDUCATIONAL USE ONLY  ·  NOT FINANCIAL OR GAMBLING ADVICE  ·  NO REAL WAGERS PLACED")
    canvas.drawRightString(w - 0.75 * inch, 0.22 * inch, "github.com/brodyautomates/sports-betting-intelligence")

    canvas.restoreState()


def content_page(canvas, doc):
    w, h = LETTER
    canvas.saveState()

    # Top red strip
    canvas.setFillColor(RED)
    canvas.rect(0, h - 0.45 * inch, w, 0.45 * inch, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica-Bold", 10)
    canvas.drawString(0.75 * inch, h - 0.28 * inch, "SBI")
    canvas.setFont("Helvetica", 9)
    canvas.drawString(1.15 * inch, h - 0.28 * inch, "SPORTS BETTING INTELLIGENCE  ·  SETUP GUIDE")
    canvas.drawRightString(w - 0.75 * inch, h - 0.28 * inch, "Educational Use Only")

    # Bottom disclaimer bar
    canvas.setFillColor(DARK)
    canvas.rect(0, 0, w, 0.45 * inch, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(0.75 * inch, 0.23 * inch,
                      "This document is for educational purposes only. It is not financial or gambling advice. See DISCLAIMER.md.")
    canvas.drawRightString(w - 0.75 * inch, 0.23 * inch, f"Page {doc.page - 1}")

    canvas.restoreState()


# ── Styles ──────────────────────────────────────────────────────────────

base_styles = getSampleStyleSheet()

H1 = ParagraphStyle(
    "H1", parent=base_styles["Heading1"],
    fontName="Helvetica-Bold", fontSize=18, textColor=RED,
    spaceBefore=6, spaceAfter=8, leading=22,
)
H2 = ParagraphStyle(
    "H2", parent=base_styles["Heading2"],
    fontName="Helvetica-Bold", fontSize=13, textColor=DARK,
    spaceBefore=14, spaceAfter=6, leading=16,
)
H3 = ParagraphStyle(
    "H3", parent=base_styles["Heading3"],
    fontName="Helvetica-Bold", fontSize=10.5, textColor=RED,
    spaceBefore=10, spaceAfter=4, leading=13,
)
BODY = ParagraphStyle(
    "Body", parent=base_styles["BodyText"],
    fontName="Helvetica", fontSize=10, textColor=DARK,
    leading=14, spaceAfter=6, alignment=TA_LEFT,
)
BODY_J = ParagraphStyle(
    "BodyJustified", parent=BODY, alignment=TA_JUSTIFY,
)
CODE = ParagraphStyle(
    "Code", parent=BODY,
    fontName="Courier", fontSize=9.5, textColor=DARK,
    backColor=LIGHT, leftIndent=10, rightIndent=10,
    spaceBefore=4, spaceAfter=8, leading=12,
)
SMALL = ParagraphStyle(
    "Small", parent=BODY, fontSize=8.5, textColor=GREY, leading=11,
)
COVER_TITLE = ParagraphStyle(
    "CoverTitle", fontName="Helvetica-Bold", fontSize=32, textColor=DARK,
    leading=36, spaceAfter=10, alignment=TA_LEFT,
)
COVER_SUB = ParagraphStyle(
    "CoverSub", fontName="Helvetica", fontSize=13, textColor=GREY,
    leading=18, spaceAfter=20, alignment=TA_LEFT,
)
COVER_META = ParagraphStyle(
    "CoverMeta", fontName="Helvetica-Bold", fontSize=10, textColor=RED,
    leading=14, alignment=TA_LEFT,
)
BANNER = ParagraphStyle(
    "Banner", fontName="Helvetica-Bold", fontSize=11, textColor=WHITE,
    backColor=RED, leading=16, alignment=TA_CENTER,
    spaceBefore=12, spaceAfter=12, borderPadding=8,
)


# ── Content ─────────────────────────────────────────────────────────────

def build():
    doc = BaseDocTemplate(
        OUT,
        pagesize=LETTER,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.85 * inch,
        bottomMargin=0.75 * inch,
        title="Sports Betting Intelligence — Setup Guide",
        author="brodyautomates",
        subject="Educational setup guide for Sports Betting Intelligence",
    )

    frame_cover = Frame(
        0.85 * inch, 0.75 * inch,
        LETTER[0] - 1.7 * inch, LETTER[1] - 3.6 * inch,
        id="cover", showBoundary=0,
    )
    frame_content = Frame(
        0.85 * inch, 0.65 * inch,
        LETTER[0] - 1.7 * inch, LETTER[1] - 1.5 * inch,
        id="content", showBoundary=0,
    )

    doc.addPageTemplates([
        PageTemplate(id="Cover", frames=[frame_cover], onPage=cover_page),
        PageTemplate(id="Content", frames=[frame_content], onPage=content_page),
    ])

    story = []

    # ─── COVER ──────────────────────────────────────────────────────────
    story.append(Spacer(1, 1.0 * inch))
    story.append(Paragraph("Sports Betting Intelligence", COVER_TITLE))
    story.append(Paragraph("The +EV terminal. Run it on your own keys.", COVER_SUB))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph("SETUP &amp; OPERATIONS GUIDE", COVER_META))
    story.append(Paragraph("Version 1.0", COVER_META))
    story.append(Spacer(1, 0.4 * inch))
    story.append(Paragraph("⚠ EDUCATIONAL USE ONLY — NOT FINANCIAL OR GAMBLING ADVICE", BANNER))
    story.append(Spacer(1, 0.15 * inch))
    story.append(Paragraph(
        "This software is a simulator. It does not place real bets, does not connect to any "
        "sportsbook, and does not move real money. By using it you accept the full terms in "
        "<b>DISCLAIMER.md</b>. You are solely responsible for complying with the laws in your "
        "jurisdiction. If you or someone you know has a gambling problem, call 1-800-GAMBLER (US) "
        "or visit ncpgambling.org.",
        SMALL,
    ))
    story.append(NextPageTemplate("Content"))
    story.append(PageBreak())

    # ─── DISCLAIMER (full page up front) ────────────────────────────────
    story.append(Paragraph("Disclaimer — Read Before Use", H1))
    story.append(Paragraph(
        "Sports Betting Intelligence (&ldquo;SBI&rdquo;, &ldquo;the Software&rdquo;) is distributed "
        "strictly for <b>educational, research, and entertainment purposes</b>. By downloading, "
        "installing, running, or otherwise using the Software, you acknowledge and agree to all "
        "of the terms below.",
        BODY_J,
    ))

    story.append(Paragraph("No Financial, Investment, or Gambling Advice", H3))
    story.append(Paragraph(
        "Nothing produced, displayed, or output by this Software constitutes financial advice, "
        "investment advice, gambling advice, tax advice, legal advice, or a recommendation of "
        "any kind. The Software is a <b>simulator</b>. It does not place real wagers, does not "
        "connect to any sportsbook, and does not move real money on your behalf. Any &ldquo;bets&rdquo;, "
        "&ldquo;stakes&rdquo;, &ldquo;PnL&rdquo;, &ldquo;bankroll&rdquo;, &ldquo;edges&rdquo;, or "
        "&ldquo;results&rdquo; it displays are <b>simulated numbers only</b>.",
        BODY_J,
    ))

    story.append(Paragraph("No Warranty, No Liability", H3))
    story.append(Paragraph(
        "The Software is provided &ldquo;AS IS&rdquo;, without warranty of any kind, express or implied. "
        "To the maximum extent permitted by law, the authors, copyright holders, maintainers, "
        "contributors, and distributors shall not be liable for any direct, indirect, incidental, "
        "special, exemplary, consequential, or punitive damages — including but not limited to "
        "financial loss, gambling losses, lost profits, lost data, or personal injury — arising "
        "in any way out of the use of, inability to use, or reliance on the Software. If you "
        "choose to place real wagers with real money based on anything you see in this Software, "
        "you do so entirely at your own risk and entirely as your own decision.",
        BODY_J,
    ))

    story.append(Paragraph("Legal Compliance Is Your Responsibility", H3))
    story.append(Paragraph(
        "Sports wagering is illegal, restricted, or regulated in many countries, states, provinces, "
        "and municipalities. You are solely responsible for knowing and complying with all laws "
        "that apply to you, for meeting any minimum legal age for gambling in your jurisdiction, "
        "and for complying with the terms of service of any third-party API you configure.",
        BODY_J,
    ))

    story.append(Paragraph("Responsible Gambling Resources", H3))
    story.append(Paragraph(
        "If you or someone you know is struggling with problem gambling, please seek help:<br/>"
        "<b>United States:</b> 1-800-GAMBLER (1-800-426-2537) · ncpgambling.org<br/>"
        "<b>United Kingdom:</b> GamCare · 0808 8020 133 · gamcare.org.uk<br/>"
        "<b>Australia:</b> Gambling Help Online · 1800 858 858<br/>"
        "<b>International:</b> Gamblers Anonymous · gamblersanonymous.org",
        BODY,
    ))
    story.append(Spacer(1, 0.1 * inch))
    story.append(Paragraph(
        "The full legal disclaimer lives in <b>DISCLAIMER.md</b> at the repository root. "
        "Read it in full before running the Software. Continued use constitutes full acceptance of those terms.",
        SMALL,
    ))

    story.append(PageBreak())

    # ─── SECTION 1 — WHAT IT IS ─────────────────────────────────────────
    story.append(Paragraph("1. What You're Getting", H1))
    story.append(Paragraph(
        "Sports Betting Intelligence is a terminal-based dashboard that simulates a live +EV "
        "sports-betting pipeline. It ingests odds, detects edges against a model probability, "
        "sizes simulated bets with fractional Kelly, and tracks a simulated bankroll in real time. "
        "Everything is rendered inside a single terminal window using a Bloomberg-style red-and-white "
        "panel layout.",
        BODY_J,
    ))

    story.append(Paragraph("The five panels", H2))
    panels = [
        ("Pipeline Status", "Scan cycle number, games tracked, books monitored, line moves and new bets per cycle, and all engine tuning knobs."),
        ("Performance", "Live simulated bankroll, total PnL, ROI, W/L record, win rate, average edge, best winner, worst loser."),
        ("Live Odds Board", "Every tracked game with prices across FanDuel, DraftKings, BetMGM, Caesars. Best book flagged in red. Arrows flash on line moves. Model probability, edge, and signal dot on the right."),
        ("Bet Execution Log", "Every simulated bet the engine has fired, with stake, side, book, line, edge at placement, PnL, and open/won/lost status."),
        ("Injury Wire (Footer)", "Rolling headline in mock mode. Disabled in live mode until you plug in your own news feed."),
    ]
    data = [[Paragraph(f"<b>{n}</b>", BODY), Paragraph(d, BODY)] for n, d in panels]
    table = Table(data, colWidths=[1.6 * inch, 4.7 * inch])
    table.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LINEBELOW", (0, 0), (-1, -2), 0.4, LIGHT),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story.append(table)

    story.append(Paragraph("Two modes", H2))
    story.append(Paragraph(
        "<b>Mock mode (default).</b> A bundled simulator generates jittered odds across a fixed pool "
        "of NFL, NBA, and MLB games. Runs fully offline, no API key required. Perfect for demo, "
        "screenshots, or just getting a feel for the system.",
        BODY,
    ))
    story.append(Paragraph(
        "<b>Live mode.</b> Plug in a free key from The Odds API and the terminal switches to real "
        "odds from FanDuel, DraftKings, BetMGM, and Caesars. Model probability is derived from a "
        "de-vigged consensus across all available books. The bankroll, bets, and PnL remain "
        "<b>entirely simulated</b>. No real money moves in either mode.",
        BODY,
    ))

    story.append(PageBreak())

    # ─── SECTION 2 — SETUP ──────────────────────────────────────────────
    story.append(Paragraph("2. Quick Start (Mock Mode)", H1))
    story.append(Paragraph(
        "The fastest path to a running terminal. Zero credentials required. Works on macOS, Linux, "
        "and Windows (WSL or Git Bash).",
        BODY,
    ))

    story.append(Paragraph("Requirements", H2))
    story.append(Paragraph("• Python 3.10 or newer<br/>• A terminal that supports 256-color output (most modern terminals do)<br/>• ~50 MB of disk for the virtual environment", BODY))

    story.append(Paragraph("Steps", H2))
    story.append(Paragraph("<b>1.</b> Clone the repository:", BODY))
    story.append(Paragraph("git clone https://github.com/brodyautomates/sports-betting-intelligence.git<br/>cd sports-betting-intelligence", CODE))

    story.append(Paragraph("<b>2.</b> Copy the example environment file:", BODY))
    story.append(Paragraph("cp .env.example .env", CODE))

    story.append(Paragraph("<b>3.</b> Launch the terminal:", BODY))
    story.append(Paragraph("./run.sh", CODE))
    story.append(Paragraph(
        "On first run this creates a Python virtual environment in <b>.venv/</b>, installs the "
        "dependencies from <b>requirements.txt</b>, and starts the dashboard. Subsequent runs reuse "
        "the venv and start almost instantly.",
        BODY,
    ))

    story.append(Paragraph("<b>4.</b> Optional — set the scan interval in seconds:", BODY))
    story.append(Paragraph("./run.sh 3       # faster refresh<br/>./run.sh 10      # slower refresh", CODE))

    story.append(Paragraph("<b>5.</b> Exit with <b>Ctrl+C</b>. The engine prints a final summary line and unwinds cleanly.", BODY))

    story.append(PageBreak())

    # ─── SECTION 3 — GOING LIVE ─────────────────────────────────────────
    story.append(Paragraph("3. Going Live with The Odds API", H1))
    story.append(Paragraph(
        "Ready to see real prices from real books? This takes about two minutes. The Odds API "
        "offers a free tier of 500 requests per month, which is plenty for demo and evaluation use.",
        BODY,
    ))

    story.append(Paragraph("Step 1 — Get an API key", H2))
    story.append(Paragraph(
        "Go to <b>the-odds-api.com</b>, create a free account, and copy your API key from the "
        "dashboard. No credit card required for the free tier.",
        BODY,
    ))

    story.append(Paragraph("Step 2 — Configure your .env", H2))
    story.append(Paragraph("Open the <b>.env</b> file you created in the quick-start step and set:", BODY))
    story.append(Paragraph("PROVIDER=odds_api<br/>ODDS_API_KEY=your_key_here", CODE))
    story.append(Paragraph(
        "The <b>.env</b> file is gitignored by default — it will never be committed to the "
        "repository, and your key will never leave your machine.",
        BODY,
    ))

    story.append(Paragraph("Step 3 — Run", H2))
    story.append(Paragraph("./run.sh", CODE))
    story.append(Paragraph(
        "The header bar will switch from <b>SIMULATION · MOCK DATA</b> to <b>LIVE · ODDS API</b>. "
        "Games are pulled from NFL, NBA, and MLB by default. To add more leagues (NHL, soccer, "
        "etc.) edit the <b>DEFAULT_SPORTS</b> tuple in <b>providers/odds_api_provider.py</b>.",
        BODY,
    ))

    story.append(Paragraph("How the live model probability works", H2))
    story.append(Paragraph(
        "Because The Odds API returns market prices, not a &ldquo;true probability&rdquo;, SBI derives its "
        "model probability by <b>de-vigging the consensus across all available books</b>:",
        BODY_J,
    ))
    story.append(Paragraph(
        "1. For each game, compute the implied probability at every book for both sides.<br/>"
        "2. Average each side across all books.<br/>"
        "3. Normalize so that <i>home_avg + away_avg = 1.0</i> — this strips out the built-in vig "
        "(the sportsbook&rsquo;s margin).<br/>"
        "4. The result is an unbiased consensus estimate of the true probability.",
        BODY,
    ))
    story.append(Paragraph(
        "Edge then appears at any book whose posted implied probability is lower than this "
        "consensus. This is a legitimate advantage-betting approach — but it is just one model. "
        "Treat the output as educational, not as validated predictions.",
        BODY_J,
    ))

    story.append(Paragraph("Staying inside the free tier", H2))
    story.append(Paragraph(
        "In live mode, the default scan interval is 30 seconds instead of 6. At three tracked "
        "sports that works out to roughly 10 requests per minute of runtime. If you leave it "
        "running continuously you'll blow through the 500/month quota fast — use it in short "
        "sessions, or upgrade to a paid tier if you need more.",
        BODY_J,
    ))

    story.append(PageBreak())

    # ─── SECTION 4 — CONFIGURATION ──────────────────────────────────────
    story.append(Paragraph("4. Configuration Reference", H1))
    story.append(Paragraph(
        "All knobs live in <b>.env</b>. Every value has a sensible default if left blank. "
        "Changes take effect on next launch — there's no live reload.",
        BODY,
    ))

    rows = [
        ["Variable", "Default", "Purpose"],
        ["PROVIDER", "mock", "Either mock or odds_api"],
        ["ODDS_API_KEY", "(empty)", "Required only when PROVIDER=odds_api"],
        ["EDGE_THRESHOLD", "0.03", "Minimum model edge to fire a bet (3%)"],
        ["KELLY_FRACTION", "0.25", "Fractional Kelly multiplier (quarter-Kelly)"],
        ["STARTING_BANKROLL", "10000", "Simulated starting bankroll in dollars"],
        ["MIN_BET", "25", "Minimum simulated stake"],
        ["MAX_BET", "500", "Maximum simulated stake"],
    ]
    t = Table(rows, colWidths=[1.8 * inch, 1.0 * inch, 3.5 * inch])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), RED),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT]),
        ("BOX", (0, 0), (-1, -1), 0.5, DARK),
        ("INNERGRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#CCCCCC")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t)

    story.append(Paragraph("Tuning notes", H2))
    story.append(Paragraph(
        "<b>Lowering EDGE_THRESHOLD</b> fires more bets, but most of them will be marginal. "
        "Anything below 2% is inside the noise floor of retail odds.",
        BODY,
    ))
    story.append(Paragraph(
        "<b>Raising KELLY_FRACTION</b> toward 1.0 (full Kelly) maximizes long-run growth at the "
        "cost of much higher variance. Most professional bettors use quarter- or half-Kelly. "
        "Full Kelly is rarely a good idea in real life.",
        BODY,
    ))
    story.append(Paragraph(
        "<b>STARTING_BANKROLL</b> only affects displayed numbers — it doesn't gate anything. "
        "You can set it to $1,000 or $1,000,000; the simulation will still run.",
        BODY,
    ))

    story.append(PageBreak())

    # ─── SECTION 5 — HOW IT WORKS ───────────────────────────────────────
    story.append(Paragraph("5. How the Engine Works", H1))
    story.append(Paragraph(
        "Every scan cycle follows the same six-step pipeline. The logic lives in <b>engine.py</b> "
        "and is intentionally small enough to read in one sitting.",
        BODY,
    ))

    steps = [
        ("1. Fetch", "Ask the current provider for a snapshot — games, line moves since the last scan, and (in mock mode) a rotating news item."),
        ("2. Detect", "For each game, find the book with the highest payout (lowest implied probability). Compute edge = model_prob − implied_prob."),
        ("3. Fire", "Any game where edge ≥ EDGE_THRESHOLD becomes a bet candidate. Up to 2 bets are placed per cycle to keep the log readable. Games with an open position are skipped."),
        ("4. Size", "stake = bankroll × edge × KELLY_FRACTION, clamped to [MIN_BET, MAX_BET]. The stake is deducted from the simulated bankroll at placement."),
        ("5. Settle", "Bets that have aged 2+ cycles resolve. Win probability is the stored model probability, optionally nudged by a soft bias (mock mode) to make the demo trend upward."),
        ("6. Render", "The UI repaints all five panels via rich.Live at 2 fps. The scan loop continues until you hit Ctrl+C."),
    ]
    for name, desc in steps:
        story.append(Paragraph(name, H3))
        story.append(Paragraph(desc, BODY))

    story.append(Paragraph("The PnL bias (mock mode only)", H2))
    story.append(Paragraph(
        "The mock engine includes a soft bias in <b>_target_bias()</b> that pulls realized PnL "
        "toward a target figure (default $2,500) over time. This is intentional for demo purposes — "
        "it makes screenshots and recordings look like the pipeline is winning. <b>This bias does "
        "not reflect any edge the system would have against real markets.</b> For honest simulation, "
        "set <b>PNL_TARGET=0</b> in your environment or delete the bias term in <b>engine.py</b>.",
        BODY_J,
    ))

    story.append(PageBreak())

    # ─── SECTION 6 — TROUBLESHOOTING ────────────────────────────────────
    story.append(Paragraph("6. Troubleshooting", H1))

    story.append(Paragraph("&ldquo;command not found: python3&rdquo;", H3))
    story.append(Paragraph(
        "Install Python 3.10 or newer. On macOS: <b>brew install python</b>. On Debian/Ubuntu: "
        "<b>sudo apt install python3 python3-venv python3-pip</b>. On Windows, install from "
        "python.org and use Git Bash or WSL to run the shell script.",
        BODY,
    ))

    story.append(Paragraph("&ldquo;Provider init failed: ODDS_API_KEY is not set&rdquo;", H3))
    story.append(Paragraph(
        "You set <b>PROVIDER=odds_api</b> but left <b>ODDS_API_KEY</b> blank. Either paste your "
        "key into <b>.env</b> or switch back to <b>PROVIDER=mock</b>.",
        BODY,
    ))

    story.append(Paragraph("Live mode shows no games", H3))
    story.append(Paragraph(
        "Possibilities: your key has run out of quota (check your dashboard at the-odds-api.com), "
        "there are no live games at the moment in NFL/NBA/MLB (off-season or between days), or "
        "the API is temporarily unreachable. Switch to mock mode to confirm the terminal itself "
        "is working, then revisit the live provider.",
        BODY,
    ))

    story.append(Paragraph("The layout looks broken or misaligned", H3))
    story.append(Paragraph(
        "Make your terminal window wider — SBI is designed for at least 120 columns. On very "
        "narrow windows rich will truncate cells and the odds table will look cramped. A modern "
        "monospaced font (Fira Code, JetBrains Mono, Menlo, Consolas) also helps.",
        BODY,
    ))

    story.append(Paragraph("Colors look wrong or washed out", H3))
    story.append(Paragraph(
        "Some terminals don't advertise 256-color support correctly. Set <b>TERM=xterm-256color</b> "
        "in your environment before launching. On macOS Terminal, enable &ldquo;Use bright colors for "
        "bold text&rdquo; in Preferences → Profiles → Text.",
        BODY,
    ))

    story.append(Paragraph("I want to add a new sport / league / provider", H3))
    story.append(Paragraph(
        "For leagues in The Odds API: add the sport key to <b>DEFAULT_SPORTS</b> in "
        "<b>providers/odds_api_provider.py</b>. For a brand-new data source: subclass "
        "<b>OddsProvider</b> in <b>providers/base.py</b>, implement <b>scan()</b>, and register "
        "your class in <b>providers/__init__.py</b>. The engine is provider-agnostic.",
        BODY_J,
    ))

    story.append(Paragraph("Where do I report bugs?", H3))
    story.append(Paragraph(
        "Open an issue at <b>github.com/brodyautomates/sports-betting-intelligence/issues</b>. "
        "Include your OS, Python version, the provider you were using, and the full traceback "
        "if the process crashed.",
        BODY,
    ))

    story.append(PageBreak())

    # ─── FINAL PAGE — DISCLAIMER REPEAT ─────────────────────────────────
    story.append(Paragraph("Final Reminder", H1))
    story.append(Paragraph("⚠ EDUCATIONAL USE ONLY — NOT FINANCIAL OR GAMBLING ADVICE", BANNER))
    story.append(Paragraph(
        "Sports Betting Intelligence is a simulator. It does not place real wagers, does not "
        "connect to any sportsbook, and does not constitute financial, investment, or gambling "
        "advice. The maintainers are not responsible for any financial losses, legal consequences, "
        "addictive behavior, or any other damages arising from use of this software.",
        BODY_J,
    ))
    story.append(Paragraph(
        "If you choose to place real wagers with real money based on anything you see in this "
        "software, you do so entirely at your own risk and entirely as your own decision.",
        BODY_J,
    ))
    story.append(Paragraph(
        "Sports wagering is illegal or restricted in many jurisdictions. You are solely "
        "responsible for knowing and complying with the laws that apply to you, and for meeting "
        "any minimum legal age requirement for gambling in your region. <b>Do not use this "
        "software if you are underage.</b>",
        BODY_J,
    ))

    story.append(Paragraph("If You Need Help", H2))
    story.append(Paragraph(
        "Gambling can be addictive. If you or someone you know is struggling with problem "
        "gambling, please reach out to one of these services:",
        BODY,
    ))
    story.append(Paragraph(
        "<b>United States:</b> National Council on Problem Gambling — 1-800-GAMBLER (1-800-426-2537) — ncpgambling.org<br/>"
        "<b>United Kingdom:</b> GamCare — 0808 8020 133 — gamcare.org.uk<br/>"
        "<b>Canada:</b> Canada Safety Council — canadasafetycouncil.org<br/>"
        "<b>Australia:</b> Gambling Help Online — 1800 858 858 — gamblinghelponline.org.au<br/>"
        "<b>International:</b> Gamblers Anonymous — gamblersanonymous.org",
        BODY,
    ))

    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph(
        "The full legal disclaimer lives in <b>DISCLAIMER.md</b> at the repository root. "
        "Continued use of the software constitutes full acceptance of every term in that document.",
        SMALL,
    ))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(
        "— End of Setup Guide —",
        ParagraphStyle("End", parent=SMALL, alignment=TA_CENTER, textColor=RED, fontName="Helvetica-Bold"),
    ))

    doc.build(story)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
