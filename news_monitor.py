import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import feedparser

from notify import send_sms

CONFIG_PATH = Path(__file__).parent / "config.json"

POSITIVE = re.compile(
    r"\b(surge|soar|rally|gain|beat|record|growth|upgrade|bull)\b", re.I
)
NEGATIVE = re.compile(
    r"\b(plunge|drop|fall|miss|cut|downgrade|lawsuit|recall|bear)\b", re.I
)


def load_config():
    with open(CONFIG_PATH) as f:
        return json.load(f)


def sentiment_tag(title: str) -> str:
    if POSITIVE.search(title):
        return "+"
    if NEGATIVE.search(title):
        return "-"
    return "~"


def check_news():
    config = load_config()
    alerts = []

    for ticker in config["tickers"]:
        url = (
            "https://feeds.finance.yahoo.com/rss/2.0/headline"
            f"?s={quote(ticker)}&region=US&lang=en-US"
        )
        feed = feedparser.parse(url)
        if feed.bozo and not feed.entries:
            alerts.append(f"{ticker}: news feed unavailable")
            continue

        for entry in feed.entries[:3]:
            tag = sentiment_tag(entry.title)
            alerts.append(f"[{tag}] {ticker}: {entry.title}")

    if alerts:
        msg = "NEWS ALERT\n" + "\n".join(alerts[:10])
        print(msg)
        send_sms(msg)
    else:
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        print(f"[{now}] No news headlines found.")


if __name__ == "__main__":
    check_news()
    sys.exit(0)
