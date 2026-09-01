import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import yfinance as yf

from notify import send_sms

CONFIG_PATH = Path(__file__).parent / "config.json"


def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)


def check_dips():
    config = load_config()
    threshold = config["dip_threshold_percent"]
    alerts = []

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
        msg = "DIP ALERT\n" + "\n".join(alerts)
        print(msg)
        send_sms(msg)
    else:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        print(f"[{now}] No dips >= {threshold}% detected.")


if __name__ == "__main__":
    check_dips()
    sys.exit(0)
