#!/usr/bin/env python3
"""Price-drop alerts for any Yahoo Finance ticker.

Checks:
1) Day-over-day dip vs previous close (config tickers / --threshold)
2) Absolute drop vs an optional reference price (config absolute_alerts
   or --ticker + --reference + --drop-percent)

Examples:
  python dip_alert.py
  python dip_alert.py --ticker SPCX --reference 134.93 --drop-percent 5
  python dip_alert.py --ticker TSLA --drop-percent 8
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yfinance as yf

from notify import send_sms

CONFIG_PATH = Path(__file__).parent / "config.json"


def load_config() -> dict:
    with open(CONFIG_PATH) as f:
        return json.load(f)


def fetch_price(ticker: str) -> dict | None:
    """Return last / previous close / optional after-hours price via Yahoo Finance."""
    stock = yf.Ticker(ticker.upper())
    hist = stock.history(period="5d", auto_adjust=True)
    if hist is None or hist.empty:
        return None

    prev_close = float(hist["Close"].iloc[-2]) if len(hist) >= 2 else None
    last_close = float(hist["Close"].iloc[-1])

    # Prefer a live / extended-hours mark when Yahoo exposes one.
    current = last_close
    info = {}
    try:
        info = stock.fast_info or {}
    except Exception:
        info = {}

    for key in ("last_price", "lastPrice", "regular_market_price"):
        val = info.get(key) if isinstance(info, dict) else getattr(info, key, None)
        if val is not None:
            try:
                current = float(val)
                break
            except (TypeError, ValueError):
                pass

    try:
        meta = stock.info or {}
    except Exception:
        meta = {}
    for key in (
        "postMarketPrice",
        "preMarketPrice",
        "currentPrice",
        "regularMarketPrice",
    ):
        val = meta.get(key)
        if val is not None:
            try:
                current = float(val)
                break
            except (TypeError, ValueError):
                continue

    return {
        "ticker": ticker.upper(),
        "current": current,
        "last_close": last_close,
        "prev_close": prev_close,
    }


def pct_change(new: float, old: float) -> float:
    return ((new - old) / old) * 100.0


def check_day_over_day(tickers: list[str], threshold: float) -> list[str]:
    alerts = []
    for ticker in tickers:
        price = fetch_price(ticker)
        if not price or price["prev_close"] is None:
            alerts.append(f"{ticker}: not enough price data")
            continue
        change = pct_change(price["current"], price["prev_close"])
        if change <= -threshold:
            alerts.append(
                f"{ticker} down {abs(change):.1f}% vs prior close "
                f"(${price['prev_close']:.2f} -> ${price['current']:.2f})"
            )
    return alerts


def check_absolute_drop(
    ticker: str,
    reference: float,
    drop_percent: float,
    trigger_price: float | None = None,
) -> str | None:
    price = fetch_price(ticker)
    if not price:
        return f"{ticker}: not enough price data"

    trigger = (
        trigger_price
        if trigger_price is not None
        else round(reference * (1 - drop_percent / 100.0), 2)
    )
    change = pct_change(price["current"], reference)
    if price["current"] <= trigger or change <= -drop_percent:
        return (
            f"{ticker} DROP ALERT: ${price['current']:.2f} "
            f"({change:+.2f}% from ref ${reference:.2f}; "
            f"trigger ${trigger:.2f} / -{drop_percent:g}%)"
        )
    return None


def run_from_config(config: dict) -> list[str]:
    alerts = check_day_over_day(
        config.get("tickers", []),
        float(config.get("dip_threshold_percent", 20)),
    )
    for item in config.get("absolute_alerts", []):
        hit = check_absolute_drop(
            ticker=item["ticker"],
            reference=float(item["reference_price"]),
            drop_percent=float(item["drop_percent"]),
            trigger_price=(
                float(item["trigger_price"]) if "trigger_price" in item else None
            ),
        )
        if hit:
            alerts.append(hit)
    return alerts


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Yahoo Finance price-drop alerts for any ticker"
    )
    p.add_argument(
        "--ticker",
        "-t",
        action="append",
        dest="tickers",
        help="Ticker to check (repeatable). Default: config.json tickers",
    )
    p.add_argument(
        "--threshold",
        type=float,
        help="Day-over-day drop %% to alert on (default: config dip_threshold_percent)",
    )
    p.add_argument(
        "--reference",
        type=float,
        help="Reference price for an absolute %% drop (requires --ticker)",
    )
    p.add_argument(
        "--drop-percent",
        type=float,
        default=None,
        help="Absolute drop %% from --reference (default 5 if --reference set)",
    )
    p.add_argument(
        "--trigger-price",
        type=float,
        help="Optional hard floor; defaults to reference * (1 - drop%%/100)",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="Print only; do not send SMS",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    config = load_config()
    alerts: list[str] = []

    if args.reference is not None:
        if not args.tickers:
            print("--reference requires at least one --ticker", file=sys.stderr)
            return 2
        drop_pct = args.drop_percent if args.drop_percent is not None else 5.0
        for ticker in args.tickers:
            hit = check_absolute_drop(
                ticker=ticker,
                reference=args.reference,
                drop_percent=drop_pct,
                trigger_price=args.trigger_price,
            )
            if hit:
                alerts.append(hit)
            else:
                price = fetch_price(ticker)
                trigger = (
                    args.trigger_price
                    if args.trigger_price is not None
                    else round(args.reference * (1 - drop_pct / 100.0), 2)
                )
                cur = price["current"] if price else float("nan")
                print(
                    f"{ticker}: ${cur:.2f} — no absolute drop yet "
                    f"(ref ${args.reference:.2f}, trigger ${trigger:.2f})"
                )
    elif args.tickers:
        threshold = (
            args.threshold
            if args.threshold is not None
            else float(config.get("dip_threshold_percent", 20))
        )
        alerts.extend(check_day_over_day(args.tickers, threshold))
    else:
        # Full config sweep, with optional CLI threshold override for DoD checks.
        if args.threshold is not None:
            config = {**config, "dip_threshold_percent": args.threshold}
        alerts.extend(run_from_config(config))

    if alerts:
        msg = "DIP ALERT\n" + "\n".join(alerts)
        print(msg)
        if not args.dry_run:
            send_sms(msg)
    else:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        print(f"[{now}] No configured dips detected.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
