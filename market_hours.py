"""Nasdaq Stock Market session hours (23/5 Global Trading Hours).

Official schedule (America/New_York), effective Dec 6, 2026:
  - Night session:     9:00 PM – 4:00 AM ET (week starts Sunday 9:00 PM)
  - Pre-market:        4:00 AM – 9:30 AM ET
  - Regular session:   9:30 AM – 4:00 PM ET
  - Post-market:       4:00 PM – 8:00 PM ET
  - Maintenance pause: 8:00 PM – 9:00 PM ET daily
  - Week ends:         Friday 8:00 PM ET
"""

from __future__ import annotations

from datetime import datetime, time
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")

NIGHT = "night"
PREMARKET = "premarket"
REGULAR = "regular"
POSTMARKET = "postmarket"


def now_et(moment: datetime | None = None) -> datetime:
    if moment is None:
        return datetime.now(ET)
    if moment.tzinfo is None:
        return moment.replace(tzinfo=ET)
    return moment.astimezone(ET)


def session_name(moment: datetime | None = None) -> str | None:
    """Return the active Nasdaq session name, or None if the market is closed."""
    now = now_et(moment)
    weekday = now.weekday()  # Mon=0 ... Sun=6
    t = now.time()

    # Saturday: closed all day
    if weekday == 5:
        return None

    # Sunday: closed until night session opens at 9:00 PM
    if weekday == 6:
        return NIGHT if t >= time(21, 0) else None

    # Friday: week ends at 8:00 PM (no Friday night session)
    if weekday == 4 and t >= time(20, 0):
        return None

    # Mon–Thu maintenance pause 8:00–9:00 PM
    if time(20, 0) <= t < time(21, 0):
        return None

    # Night session: 9:00 PM–midnight (Mon–Thu) or midnight–4:00 AM (Mon–Fri)
    if t >= time(21, 0) or t < time(4, 0):
        return NIGHT

    if time(4, 0) <= t < time(9, 30):
        return PREMARKET

    if time(9, 30) <= t < time(16, 0):
        return REGULAR

    if time(16, 0) <= t < time(20, 0):
        return POSTMARKET

    return None


def is_market_open(moment: datetime | None = None) -> bool:
    return session_name(moment) is not None
