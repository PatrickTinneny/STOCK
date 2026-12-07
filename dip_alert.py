import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yfinance as yf

from market_hours import is_market_open, now_et, session_name
from notify import send_sms

CONFIG_PATH = Path(__file__).parent / "config.json"


def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)


def check_dips():
    et = now_et()
    if not is_market_open(et):
        print(
            f"[{et.strftime('%Y-%m-%d %H:%M %Z')}] Market closed — "
            "skipping dip sweep (Nasdaq night session opens 9:00 PM ET)."
        )
        return

    config = load_config()
    threshold = config["dip_threshold_percent"]
    alerts = []
    session = session_name(et)

    for ticker in config["tickers"]:
        stock = yf.Ticker(ticker)
        hist = stock.history(period="2d")
        if len(hist) < 2:
            alerts.append(f"{ticker}: not enough price data")
            continue

        prev_close = hist["Close"].iloc[-2]
        current = hist["Close"].iloc[-1]
        change_pct = ((current - prev_close) / prev_close) * 100

        if change_pct <= -threshold:
            alerts.append(
                f"{ticker} down {abs(change_pct):.1f}% "
                f"(${prev_close:.2f} -> ${current:.2f})"
            )

    if alerts:
        msg = f"DIP ALERT ({session})\n" + "\n".join(alerts)
        print(msg)
        send_sms(msg)
    else:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        print(
            f"[{now}] session={session} — "
            f"No dips >= {threshold}% detected."
        )


if __name__ == "__main__":
    check_dips()
    sys.exit(0)
