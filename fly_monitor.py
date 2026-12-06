#!/usr/bin/env python3
"""Firefly Aerospace (FLY) ongoing monitor — programmed checks.

Checks:
  1) FLY vs SPCX price / trend + Yahoo news
  2) Social watchlist portals (X/Reddit/forums) for manual/API follow-up
  3) US gov / DLA-DoD keyword probes + known ties
  4) European (ESA / national agencies) keyword probes + known ties
  5) Launch cadence & mission outcomes (baseline + live mission/news scrape)
  6) Patent filings (baseline + USPTO PatentsView / public assignee probe)
  7) Launch site / infrastructure announcements
  8) Competing small-launch peers (Rocket Lab RKLB price + news)

Does not place trades or recommend exact sell prices.
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import feedparser
import requests
import yfinance as yf

from notify import send_sms

ROOT = Path(__file__).parent
CONFIG_PATH = ROOT / "config.json"
BASELINE_PATH = ROOT / "data" / "fly_baseline.json"
REPORT_PATH = ROOT / "reports" / "fly_latest.json"
STATE_PATH = ROOT / "reports" / "fly_state.json"

UA = {"User-Agent": "STOCK-fly-monitor/1.1 (+https://github.com/PatrickTinneny/STOCK)"}

CATALYST_KEYWORDS = (
    "contract",
    "award",
    "awarded",
    "agreement",
    "partnership",
    "selected",
    "tender",
    "procurement",
    "mission",
    "launch",
    "backlog",
    "CLPS",
    "DoD",
    "DLA",
    "ESA",
    "NASA",
    "patent",
    "Wallops",
    "Vandenberg",
    "Esrange",
    "failure",
    "success",
    "anomaly",
)

LAUNCH_KEYWORDS = re.compile(
    r"\b(alpha|blue ghost|elytra|eclipse|flight\s*\d+|launch|liftoff|anomaly|"
    r"return to flight|mission outcome|successfully launched|failed to reach)\b",
    re.I,
)
SITE_KEYWORDS = re.compile(
    r"\b(wallops|vandenberg|esrange|cape canaveral|mid-atlantic|mars pad|"
    r"launch site|launch pad|infrastructure|cleanroom|test stand)\b",
    re.I,
)
PATENT_KEYWORDS = re.compile(r"\b(patent|USPTO|intellectual property|IP filing)\b", re.I)


def load_json(path: Path, default):
    if not path.exists():
        return default
    with open(path) as f:
        return json.load(f)


def load_config() -> dict:
    with open(CONFIG_PATH) as f:
        return json.load(f)


def http_get(url: str, timeout: int = 25, **kwargs):
    try:
        resp = requests.get(url, timeout=timeout, headers=UA, **kwargs)
        resp.raise_for_status()
        return resp
    except Exception as exc:
        return exc


def price_snapshot(ticker: str) -> dict:
    stock = yf.Ticker(ticker)
    hist = stock.history(period="3mo")
    info = stock.fast_info
    price = float(getattr(info, "last_price", None) or hist["Close"].iloc[-1])
    prev = float(
        getattr(info, "previous_close", None)
        or (hist["Close"].iloc[-2] if len(hist) > 1 else price)
    )
    day_pct = ((price - prev) / prev) * 100 if prev else None

    def window_pct(bars: int):
        if len(hist) < bars:
            return None
        base = float(hist["Close"].iloc[-bars])
        return ((price / base) - 1) * 100 if base else None

    target = rec = analysts = None
    try:
        meta = stock.info
        target = meta.get("targetMeanPrice")
        rec = meta.get("recommendationKey")
        analysts = meta.get("numberOfAnalystOpinions")
    except Exception:
        pass

    return {
        "ticker": ticker,
        "price": round(price, 4),
        "previous_close": round(prev, 4),
        "day_pct": round(day_pct, 2) if day_pct is not None else None,
        "week_pct": round(window_pct(5), 2) if window_pct(5) is not None else None,
        "month_pct": round(window_pct(21), 2) if window_pct(21) is not None else None,
        "analyst_target": target,
        "analyst_rec": rec,
        "analyst_count": analysts,
    }


def yahoo_headlines(ticker: str, limit: int = 8) -> list[dict]:
    url = (
        "https://feeds.finance.yahoo.com/rss/2.0/headline"
        f"?s={quote(ticker)}&region=US&lang=en-US"
    )
    feed = feedparser.parse(url)
    out = []
    for entry in feed.entries[:limit]:
        title = entry.get("title", "")
        out.append(
            {
                "title": title,
                "link": entry.get("link"),
                "published": entry.get("published"),
                "catalyst": any(k.lower() in title.lower() for k in CATALYST_KEYWORDS),
                "launch_related": bool(LAUNCH_KEYWORDS.search(title)),
                "site_related": bool(SITE_KEYWORDS.search(title)),
                "patent_related": bool(PATENT_KEYWORDS.search(title)),
            }
        )
    return out


def company_news_rss(limit: int = 12) -> list[dict]:
    """Firefly IR / news feeds when available; falls back to Yahoo FLY."""
    feeds = [
        "https://investors.fireflyspace.com/rss/news-releases.xml",
        "https://investors.fireflyspace.com/rss",
    ]
    items = []
    for feed_url in feeds:
        feed = feedparser.parse(feed_url)
        if feed.bozo and not feed.entries:
            continue
        for entry in feed.entries[:limit]:
            title = entry.get("title", "")
            items.append(
                {
                    "source": feed_url,
                    "title": title,
                    "link": entry.get("link"),
                    "published": entry.get("published"),
                    "launch_related": bool(LAUNCH_KEYWORDS.search(title)),
                    "site_related": bool(SITE_KEYWORDS.search(title)),
                    "patent_related": bool(PATENT_KEYWORDS.search(title)),
                    "catalyst": any(k.lower() in title.lower() for k in CATALYST_KEYWORDS),
                }
            )
        if items:
            break
    if not items:
        items = [{"source": "yahoo-fallback", **h} for h in yahoo_headlines("FLY", limit)]
    return items[:limit]


def duckduckgo_news(query: str, limit: int = 5) -> list[dict]:
    resp = http_get(
        "https://api.duckduckgo.com/",
        params={"q": query, "format": "json", "no_redirect": 1},
    )
    if isinstance(resp, Exception):
        return [{"error": str(resp), "query": query}]
    try:
        data = resp.json()
    except Exception as exc:
        return [{"error": f"json: {exc}", "query": query, "status": resp.status_code}]
    if not isinstance(data, dict):
        return [{"error": "unexpected payload", "query": query}]
    results = []
    for item in data.get("RelatedTopics") or []:
        if "Text" in item:
            text = item["Text"]
            results.append(
                {
                    "title": text,
                    "url": item.get("FirstURL"),
                    "catalyst": any(k.lower() in text.lower() for k in CATALYST_KEYWORDS),
                }
            )
        if len(results) >= limit:
            break
    if data.get("Heading") and data.get("Abstract"):
        results.insert(
            0,
            {
                "title": f"{data['Heading']}: {data['Abstract'][:180]}",
                "url": data.get("AbstractURL"),
                "catalyst": True,
            },
        )
    return results[:limit]


def section_searches(terms: list[str]) -> dict:
    return {term: duckduckgo_news(term) for term in terms}


def scrape_missions_page() -> dict:
    """Pull mission names/dates from Firefly missions archive HTML."""
    url = "https://fireflyspace.com/missions/"
    resp = http_get(url)
    if isinstance(resp, Exception):
        return {"ok": False, "error": str(resp), "mentions": []}
    text = resp.text
    # Lightweight extraction — mission headings and dates in page copy
    names = re.findall(
        r"(Alpha Flight\s*\d+|Blue Ghost Mission\s*\d+|VICTUS\s+\w+|Stairway to Seven|"
        r"Message in a Booster|Ghost Riders in the Sky|Noise Of Summer|"
        r"Fly The Lightning|To The Black)",
        text,
        flags=re.I,
    )
    dates = re.findall(
        r"(January|February|March|April|May|June|July|August|September|October|"
        r"November|December)\s+\d{1,2},\s+20\d{2}",
        text,
    )
    outcomes = []
    for label, pattern in (
        ("success", r"successful|success|completed all mission"),
        ("failure", r"failure|anomaly|failed|mishap"),
        ("partial_failure", r"partial(?:ly)?\s+fail"),
    ):
        if re.search(pattern, text, re.I):
            outcomes.append(label)
    return {
        "ok": True,
        "url": url,
        "mission_mentions": sorted(set(names), key=str.lower),
        "dates_found": sorted(set(dates)),
        "outcome_keywords_present": outcomes,
    }


def check_launches(baseline: dict, news_items: list[dict]) -> dict:
    launches = baseline.get("launches", [])
    upcoming = baseline.get("upcoming", [])
    by_outcome = {}
    for L in launches:
        by_outcome.setdefault(L.get("outcome", "unknown"), 0)
        by_outcome[L["outcome"]] += 1
    alpha = [L for L in launches if L.get("vehicle", "").startswith("Alpha")]
    live = scrape_missions_page()
    news_hits = [n for n in news_items if n.get("launch_related")]
    known_ids = {L["id"] for L in launches} | {U["id"] for U in upcoming}
    # Detect news mentioning flights not in baseline ids/names
    novel = []
    known_text = " ".join(
        f"{L.get('id','')} {L.get('name','')} {L.get('vehicle','')}" for L in launches + upcoming
    ).lower()
    for n in news_hits:
        title = n.get("title", "")
        if LAUNCH_KEYWORDS.search(title) and not any(
            token in title.lower()
            for token in ("alpha flight 7", "blue ghost mission 1", "victus nox")
            if token in known_text
        ):
            # flag if looks like a new numbered flight beyond baseline
            m = re.search(r"alpha\s*(?:flight\s*)?(\d+)", title, re.I)
            if m and int(m.group(1)) > 7:
                novel.append(n)
            elif re.search(r"blue ghost mission\s*([2-9]|\d{2})", title, re.I):
                novel.append(n)
            elif SITE_KEYWORDS.search(title) and "launch" in title.lower():
                novel.append(n)
    return {
        "baseline_count": len(launches),
        "alpha_flights": len(alpha),
        "outcomes": by_outcome,
        "history": launches,
        "upcoming": upcoming,
        "live_missions_page": live,
        "launch_related_news": news_hits[:8],
        "possible_new_events": novel[:5],
        "known_ids": sorted(known_ids),
    }


def check_patents(baseline: dict) -> dict:
    granted = baseline.get("patents_granted_us", [])
    apps = baseline.get("patent_applications_watch", [])
    live = {"ok": False, "patents": [], "error": None}
    # PatentsView search API (assignee organization)
    url = "https://search.patentsview.org/api/v1/patent/"
    payload = {
        "q": {"_text_any": {"assignees.assignee_organization": "Firefly Aerospace"}},
        "f": [
            "patent_id",
            "patent_title",
            "patent_date",
            "assignees.assignee_organization",
        ],
        "o": {"size": 25},
    }
    try:
        resp = requests.post(url, json=payload, headers={**UA, "Content-Type": "application/json"}, timeout=30)
        if resp.status_code == 200:
            data = resp.json()
            patents = data.get("patents") or data.get("data") or []
            live = {"ok": True, "patents": patents, "raw_count": len(patents)}
        else:
            live = {"ok": False, "error": f"HTTP {resp.status_code}", "body": resp.text[:300]}
    except Exception as exc:
        live = {"ok": False, "error": str(exc)}

    live_numbers = set()
    for p in live.get("patents") or []:
        pid = str(p.get("patent_id") or p.get("patent_number") or "")
        if pid:
            live_numbers.add(pid.replace(",", ""))

    baseline_numbers = {str(p["number"]) for p in granted}
    new_vs_baseline = sorted(live_numbers - baseline_numbers) if live.get("ok") else []

    # Also probe news
    news_probe = duckduckgo_news("Firefly Aerospace patent USPTO")
    return {
        "baseline_granted": granted,
        "baseline_applications": apps,
        "live_patentsview": live,
        "new_patent_ids_vs_baseline": new_vs_baseline,
        "news_probe": news_probe,
    }


def check_launch_sites(baseline: dict, news_items: list[dict]) -> dict:
    sites = baseline.get("launch_sites", [])
    site_news = [n for n in news_items if n.get("site_related")]
    probes = section_searches(
        [
            "Firefly Aerospace Wallops",
            "Firefly Aerospace Esrange Sweden",
            "Firefly Aerospace Cape Canaveral launch site",
            "Firefly Aerospace Vandenberg expansion",
        ]
    )
    return {
        "baseline_sites": sites,
        "site_related_news": site_news[:8],
        "probes": probes,
    }


def check_competitors(config: dict, baseline: dict) -> dict:
    peers = config.get("fly_monitoring", {}).get("competitors", {})
    primary = peers.get("primary") or baseline.get("competitors", {}).get("primary", "RKLB")
    others = peers.get("tickers") or baseline.get("competitors", {}).get("others", [])
    snapshots = {primary: price_snapshot(primary)}
    for t in others[:3]:
        try:
            snapshots[t] = price_snapshot(t)
        except Exception as exc:
            snapshots[t] = {"ticker": t, "error": str(exc)}
    news = {
        primary: yahoo_headlines(primary, limit=5),
        "Firefly vs Rocket Lab": duckduckgo_news("Firefly Aerospace vs Rocket Lab small launch"),
    }
    return {
        "primary": primary,
        "snapshots": snapshots,
        "news": news,
        "relative_note": (
            "Compare FLY small-launch execution (Alpha cadence/reliability) vs "
            "Rocket Lab Electron/Neutron progress — monitoring only."
        ),
    }


def detect_changes(report: dict, prev_state: dict) -> list[str]:
    alerts = []
    prev_launch_news = {
        n.get("title") for n in (prev_state.get("launch_related_news") or []) if n.get("title")
    }
    for n in report.get("launches", {}).get("launch_related_news") or []:
        if n.get("title") and n["title"] not in prev_launch_news:
            alerts.append(f"LAUNCH NEWS: {n['title'][:100]}")
    for n in report.get("launches", {}).get("possible_new_events") or []:
        alerts.append(f"POSSIBLE NEW LAUNCH EVENT: {n.get('title', '')[:100]}")
    new_patents = report.get("patents", {}).get("new_patent_ids_vs_baseline") or []
    for pid in new_patents:
        alerts.append(f"NEW PATENT ID vs baseline: {pid}")
    for n in report.get("launch_sites", {}).get("site_related_news") or []:
        title = n.get("title")
        if title and title not in {
            x.get("title") for x in (prev_state.get("site_related_news") or [])
        }:
            alerts.append(f"SITE/INFRA NEWS: {title[:100]}")
    for h in report.get("news", {}).get("FLY", []) or []:
        if h.get("catalyst"):
            alerts.append(f"FLY HEADLINE: {h['title'][:100]}")
    # de-dupe preserve order
    seen = set()
    out = []
    for a in alerts:
        if a not in seen:
            seen.add(a)
            out.append(a)
    return out[:12]


def build_report(config: dict) -> dict:
    baseline = load_json(BASELINE_PATH, {})
    fly_cfg = config.get("fly_monitoring", {})
    focus = config.get("primary_watch", {}).get("focus", "FLY")
    compare = config.get("primary_watch", {}).get("compare", "SPCX")

    company_news = company_news_rss()
    fly_yahoo = yahoo_headlines(focus)
    # merge for launch/site scanners
    merged_news = company_news + [
        {**h, "source": "yahoo"} for h in fly_yahoo if h.get("title") not in {c.get("title") for c in company_news}
    ]

    launches = check_launches(baseline, merged_news)
    patents = check_patents(baseline)
    sites = check_launch_sites(baseline, merged_news)
    competitors = check_competitors(config, baseline)

    report = {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "disclaimer": (
            "Monitoring only — no trade placement and no exact sell-price advice. "
            "Patrick ~1700 FLY shares; SPCX buys contemplated in Fidelity."
        ),
        "prices": {
            focus: price_snapshot(focus),
            compare: price_snapshot(compare),
        },
        "news": {
            focus: fly_yahoo,
            compare: yahoo_headlines(compare),
            "company_ir": company_news,
        },
        "social_watchlist": fly_cfg.get("social", {}),
        "us_government": {
            "portals": fly_cfg.get("us_government", {}).get("portals", []),
            "known_ties": fly_cfg.get("known_ties", {}).get("us", []),
            "probe": section_searches(
                fly_cfg.get("us_government", {}).get("search_terms", [])[:4]
            ),
        },
        "europe": {
            "portals": fly_cfg.get("europe", {}).get("portals", []),
            "entities": fly_cfg.get("europe", {}).get("entities", []),
            "known_ties": fly_cfg.get("known_ties", {}).get("europe", []),
            "probe": section_searches(
                fly_cfg.get("europe", {}).get("search_terms", [])[:4]
            ),
        },
        "launches": launches,
        "patents": patents,
        "launch_sites": sites,
        "competitors": competitors,
    }

    prev = load_json(STATE_PATH, {})
    report["alerts"] = detect_changes(report, prev)
    return report


def format_sms(report: dict) -> str:
    fly = report["prices"]["FLY"]
    spcx = report["prices"]["SPCX"]
    rklb = (
        report.get("competitors", {})
        .get("snapshots", {})
        .get("RKLB", {})
    )
    lines = [
        "FLY MONITOR",
        f"FLY ${fly['price']} ({fly['day_pct']}% d / {fly['week_pct']}% w)",
        f"SPCX ${spcx['price']} ({spcx['day_pct']}% d)",
    ]
    if rklb.get("price") is not None:
        lines.append(f"RKLB ${rklb['price']} ({rklb.get('day_pct')}% d)")
    outcomes = report.get("launches", {}).get("outcomes") or {}
    lines.append(
        "Alpha/BG outcomes: "
        + ", ".join(f"{k}={v}" for k, v in outcomes.items())
    )
    alerts = report.get("alerts") or []
    if alerts:
        lines.append("ALERTS:")
        lines.extend(f"- {a}" for a in alerts[:4])
    else:
        lines.append("No new catalyst alerts vs prior state.")
    return "\n".join(lines)


def persist_state(report: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    state = {
        "updated_at_utc": report["generated_at_utc"],
        "launch_related_news": report.get("launches", {}).get("launch_related_news", []),
        "site_related_news": report.get("launch_sites", {}).get("site_related_news", []),
        "alerts": report.get("alerts", []),
        "fly_price": report.get("prices", {}).get("FLY", {}),
        "spcx_price": report.get("prices", {}).get("SPCX", {}),
        "rklb_price": report.get("competitors", {})
        .get("snapshots", {})
        .get("RKLB", {}),
    }
    STATE_PATH.write_text(json.dumps(state, indent=2))


def main() -> int:
    config = load_config()
    report = build_report(config)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.write_text(json.dumps(report, indent=2))
    persist_state(report)
    print(json.dumps(report, indent=2))
    msg = format_sms(report)
    print("\n" + msg)
    if report.get("alerts"):
        send_sms(msg)
    return 0


if __name__ == "__main__":
    sys.exit(main())
