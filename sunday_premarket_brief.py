#!/usr/bin/env python3
"""Sunday pre-market ping for Patrick (Robinhood opens ~8 PM Eastern Sunday).

Summarizes:
  - Firefly (FLY) weekly price + catalyst headlines
  - Nvidia (NVDA) weekly price action + updates
  - Robinhood + Fidelity portfolio standings from data/portfolios.json

Sends SMS via notify.send_sms when Twilio (or gateway) is configured.
No trade execution.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

import feedparser
import yfinance as yf

from notify import send_sms

ROOT = Path(__file__).parent
CONFIG_PATH = ROOT / "config.json"
PORTFOLIOS_PATH = ROOT / "data" / "portfolios.json"
REPORT_PATH = ROOT / "reports" / "sunday_premarket_latest.txt"
ET = ZoneInfo("America/New_York")

CATALYST_WORDS = (
    "contract",
    "award",
    "launch",
    "earnings",
    "guidance",
    "NASA",
    "DoD",
    "ESA",
    "AI",
    "GTC",
    "CES",
    "patent",
    "Wallops",
    "anomaly",
    "beat",
    "miss",
)


def load_json(path: Path, default):
    if not path.exists():
        return default
    with open(path) as f:
        return json.load(f)


def week_snapshot(ticker: str) -> dict:
    stock = yf.Ticker(ticker)
    hist = stock.history(period="10d")
    info = stock.fast_info
    price = float(getattr(info, "last_price", None) or hist["Close"].iloc[-1])
    prev = float(
        getattr(info, "previous_close", None)
        or (hist["Close"].iloc[-2] if len(hist) > 1 else price)
    )
    day_pct = (price - prev) / prev * 100 if prev else None
    # ~5 trading sessions back for week
    week_pct = None
    week_hi = week_lo = None
    if len(hist) >= 2:
        bars = min(5, len(hist) - 1)
        base = float(hist["Close"].iloc[-(bars + 1)])
        week_pct = (price / base - 1) * 100 if base else None
        week_hi = float(hist["High"].tail(bars + 1).max())
        week_lo = float(hist["Low"].tail(bars + 1).min())
    return {
        "ticker": ticker,
        "price": round(price, 2),
        "day_pct": round(day_pct, 2) if day_pct is not None else None,
        "week_pct": round(week_pct, 2) if week_pct is not None else None,
        "week_hi": round(week_hi, 2) if week_hi is not None else None,
        "week_lo": round(week_lo, 2) if week_lo is not None else None,
    }


def headlines(ticker: str, limit: int = 5) -> list[str]:
    url = (
        "https://feeds.finance.yahoo.com/rss/2.0/headline"
        f"?s={quote(ticker)}&region=US&lang=en-US"
    )
    feed = feedparser.parse(url)
    out = []
    for entry in feed.entries[:limit]:
        title = entry.get("title", "").strip()
        if not title:
            continue
        tag = "!" if any(w.lower() in title.lower() for w in CATALYST_WORDS) else "~"
        out.append(f"[{tag}] {title}")
    return out


def mark_positions(positions: list[dict]) -> tuple[float | None, list[str]]:
    """Reprice known share counts with live last prices where possible."""
    lines = []
    total = 0.0
    priced_any = False
    for p in positions:
        t = p.get("ticker")
        shares = p.get("shares")
        if not t or shares is None:
            continue
        try:
            px = float(yf.Ticker(t).fast_info.last_price)
            val = px * float(shares)
            total += val
            priced_any = True
            lines.append(f"{t} {shares:g} sh @ ${px:.2f} = ${val:,.0f}")
        except Exception:
            mv = p.get("market_value")
            if mv is not None:
                total += float(mv)
                priced_any = True
                lines.append(f"{t} {shares:g} sh ~ ${float(mv):,.0f} (stale)")
            else:
                lines.append(f"{t} {shares:g} sh (price n/a)")
    return (round(total, 2) if priced_any else None, lines)


def portfolio_section(name: str, book: dict, focus: set[str]) -> list[str]:
    lines = [f"{name.upper()} ({book.get('role', '')})".strip()]
    if book.get("buying_power") is not None:
        lines.append(f"Buying power ${book['buying_power']:,.2f}")
    if book.get("stocks_etfs_total") is not None:
        lines.append(f"Last screenshot stocks/ETFs ${book['stocks_etfs_total']:,.2f}")
    if book.get("approx_net_positions") is not None:
        lines.append(f"Approx net positions ${book['approx_net_positions']:,.0f}")

    positions = book.get("positions") or []
    # Focus names first, then top by stale market_value
    focus_pos = [p for p in positions if p.get("ticker") in focus]
    others = sorted(
        [p for p in positions if p.get("ticker") not in focus],
        key=lambda p: float(p.get("market_value") or 0),
        reverse=True,
    )[:4]
    live_total, live_lines = mark_positions(focus_pos + others)
    if live_lines:
        lines.append("Live marks (focus + top):")
        lines.extend(f"  {x}" for x in live_lines[:8])
    if live_total is not None:
        lines.append(f"Sum of marked lines ${live_total:,.0f}")
    opts = book.get("short_calls_exp_2029_01_19") or []
    if opts:
        lines.append(f"Short 1/19/29 calls: {len(opts)} lines on book")
    for n in (book.get("notes") or [])[:2]:
        lines.append(f"Note: {n}")
    return lines


def build_brief() -> str:
    now_et = datetime.now(ET)
    portfolios = load_json(PORTFOLIOS_PATH, {})
    fly = week_snapshot("FLY")
    nvda = week_snapshot("NVDA")
    spcx = week_snapshot("SPCX")
    fly_news = headlines("FLY", 4)
    nvda_news = headlines("NVDA", 4)

    lines = [
        "SUNDAY PREMARKET PING",
        f"{now_et.strftime('%a %b %d %Y %I:%M %p %Z')}",
        "Robinhood overnight/premarket ~8:00 PM ET Sundays",
        "Monitoring only — no trades placed.",
        "",
        "=== FIREFLY (FLY) ===",
        f"${fly['price']}  day {fly['day_pct']}%  week {fly['week_pct']}%",
        f"Week range ${fly['week_lo']}–${fly['week_hi']}",
    ]
    if fly_news:
        lines.append("News/catalysts:")
        lines.extend(f"  {n}" for n in fly_news)
    else:
        lines.append("No Yahoo headlines pulled.")

    lines += [
        "",
        "=== NVIDIA (NVDA) ===",
        f"${nvda['price']}  day {nvda['day_pct']}%  week {nvda['week_pct']}%",
        f"Week range ${nvda['week_lo']}–${nvda['week_hi']}",
    ]
    if nvda_news:
        lines.append("Updates:")
        lines.extend(f"  {n}" for n in nvda_news)

    lines += [
        "",
        f"SPCX (compare) ${spcx['price']} day {spcx['day_pct']}% week {spcx['week_pct']}%",
        "",
    ]

    rh = portfolios.get("robinhood") or {}
    fid = portfolios.get("fidelity") or {}
    if rh:
        lines.extend(portfolio_section("Robinhood", rh, {"FLY", "NVDA", "SPCX"}))
        lines.append("")
    if fid:
        lines.extend(portfolio_section("Fidelity", fid, {"FLY", "NVDA", "SPCX", "WDC"}))
        lines.append("")

    lines.append("Holdings snapshot file: data/portfolios.json (update after trades).")
    return "\n".join(lines)


def main() -> int:
    brief = build_brief()
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(brief)
    print(brief)
    # Always attempt delivery for the Sunday ritual
    send_sms(brief[:1500])
    return 0


if __name__ == "__main__":
    sys.exit(main())
