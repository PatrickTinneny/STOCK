#!/usr/bin/env python3
"""
SpaceX (Space Exploration Technologies Corp.) Form 144 monitor.

Polls SEC EDGAR for new Form 144 filings (proposed sales of restricted/
control securities). Alerts on:
  - Substantial filings (share or dollar thresholds)
  - Downward price-pressure signals (exec/director, clusters, sentiment)
  - Suggested concrete actions (exposure review, 10b5-1, disclosure, etc.)

Informational monitoring of public SEC filings only — not trading advice.
"""

from __future__ import annotations

import json
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from notify import send_sms

CONFIG_PATH = Path(__file__).parent / "config.json"
STATE_PATH = Path(__file__).parent / "form144_state.json"
USER_AGENT = "PatrickTinneny STOCK-alerts (ruberbucket@gmail.com)"

NS = {
    "edgar": "http://www.sec.gov/edgar/ownership",
    "com": "http://www.sec.gov/edgar/common",
}

EXEC_KEYWORDS = re.compile(
    r"\b(officer|director|ceo|cfo|coo|cto|president|executive|"
    r"chairman|chief|10%|ten percent|affiliate)\b",
    re.I,
)


@dataclass
class Form144Filing:
    accession: str
    filing_date: str
    filer_name: str
    shares: float
    value: float
    relationships: list[str] = field(default_factory=list)
    approx_sale_date: str = ""
    exchange: str = ""
    nature_of_acquisition: str = ""
    plan_adoption_date: str = ""
    shares_outstanding: float = 0.0
    index_url: str = ""

    @property
    def is_executive_or_director(self) -> bool:
        blob = " ".join(self.relationships)
        return bool(EXEC_KEYWORDS.search(blob))

    @property
    def pct_of_float(self) -> float | None:
        if self.shares_outstanding and self.shares_outstanding > 0:
            return (self.shares / self.shares_outstanding) * 100.0
        return None


def load_config() -> dict[str, Any]:
    with open(CONFIG_PATH) as f:
        return json.load(f)


def load_state() -> dict[str, Any]:
    if STATE_PATH.exists():
        with open(STATE_PATH) as f:
            return json.load(f)
    return {"seen_accessions": [], "history": []}


def save_state(state: dict[str, Any]) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2) + "\n")


def http_get(url: str, timeout: int = 30) -> bytes:
    req = Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    with urlopen(req, timeout=timeout) as resp:
        return resp.read()


def _local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _text(el: ET.Element | None) -> str:
    if el is None or el.text is None:
        return ""
    return el.text.strip()


def _find_text(root: ET.Element, path: str) -> str:
    el = root.find(path, NS)
    if el is None:
        # Fallback: ignore namespaces
        parts = path.replace("edgar:", "").replace("com:", "").split("/")
        cur: ET.Element | None = root
        for part in parts:
            if cur is None:
                return ""
            nxt = None
            for child in cur:
                if _local(child.tag) == part:
                    nxt = child
                    break
            cur = nxt
        return _text(cur)
    return _text(el)


def _find_all_text(root: ET.Element, local_name: str) -> list[str]:
    out = []
    for el in root.iter():
        if _local(el.tag) == local_name and el.text and el.text.strip():
            out.append(el.text.strip())
    return out


def parse_form144_xml(xml_bytes: bytes, accession: str, filing_date: str) -> Form144Filing:
    root = ET.fromstring(xml_bytes)
    filer = _find_text(
        root, "edgar:formData/edgar:issuerInfo/edgar:nameOfPersonForWhoseAccountTheSecuritiesAreToBeSold"
    )
    if not filer:
        names = _find_all_text(root, "nameOfPersonForWhoseAccountTheSecuritiesAreToBeSold")
        filer = names[0] if names else "Unknown filer"

    relationships = _find_all_text(root, "relationshipToIssuer")

    shares_raw = _find_text(root, "edgar:formData/edgar:securitiesInformation/edgar:noOfUnitsSold")
    if not shares_raw:
        shares_list = _find_all_text(root, "noOfUnitsSold")
        shares_raw = shares_list[0] if shares_list else "0"

    value_raw = _find_text(
        root, "edgar:formData/edgar:securitiesInformation/edgar:aggregateMarketValue"
    )
    if not value_raw:
        values = _find_all_text(root, "aggregateMarketValue")
        value_raw = values[0] if values else "0"

    outstanding_raw = _find_text(
        root, "edgar:formData/edgar:securitiesInformation/edgar:noOfUnitsOutstanding"
    )
    if not outstanding_raw:
        outs = _find_all_text(root, "noOfUnitsOutstanding")
        outstanding_raw = outs[0] if outs else "0"

    sale_date = _find_text(root, "edgar:formData/edgar:securitiesInformation/edgar:approxSaleDate")
    if not sale_date:
        dates = _find_all_text(root, "approxSaleDate")
        sale_date = dates[0] if dates else ""

    exchange = _find_text(
        root, "edgar:formData/edgar:securitiesInformation/edgar:securitiesExchangeName"
    )
    if not exchange:
        exchanges = _find_all_text(root, "securitiesExchangeName")
        exchange = exchanges[0] if exchanges else ""

    nature = _find_text(
        root, "edgar:formData/edgar:securitiesToBeSold/edgar:natureOfAcquisitionTransaction"
    )
    if not nature:
        natures = _find_all_text(root, "natureOfAcquisitionTransaction")
        nature = natures[0] if natures else ""

    plan = _find_text(
        root, "edgar:formData/edgar:noticeSignature/edgar:planAdoptionDates/edgar:planAdoptionDate"
    )
    if not plan:
        plans = _find_all_text(root, "planAdoptionDate")
        plan = plans[0] if plans else ""

    cik_digits = "1181412"
    acc_nodash = accession.replace("-", "")
    index_url = (
        f"https://www.sec.gov/Archives/edgar/data/{cik_digits}/"
        f"{acc_nodash}/{accession}-index.htm"
    )

    return Form144Filing(
        accession=accession,
        filing_date=filing_date,
        filer_name=filer,
        shares=_to_float(shares_raw),
        value=_to_float(value_raw),
        relationships=relationships,
        approx_sale_date=sale_date,
        exchange=exchange,
        nature_of_acquisition=nature,
        plan_adoption_date=plan,
        shares_outstanding=_to_float(outstanding_raw),
        index_url=index_url,
    )


def _to_float(raw: str) -> float:
    try:
        return float(str(raw).replace(",", "").strip() or 0)
    except ValueError:
        return 0.0


def fetch_company_144_index(cik: str) -> list[dict[str, str]]:
    """Return recent Form 144 filings for issuer CIK from submissions JSON."""
    padded = cik.zfill(10)
    url = f"https://data.sec.gov/submissions/CIK{padded}.json"
    data = json.loads(http_get(url))
    recent = data.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    dates = recent.get("filingDate", [])
    accessions = recent.get("accessionNumber", [])
    out = []
    for i, form in enumerate(forms):
        if str(form).strip() == "144":
            out.append(
                {
                    "accession": accessions[i],
                    "filing_date": dates[i],
                    "form": form,
                }
            )
    return out


def fetch_filing_xml(cik: str, accession: str) -> bytes:
    acc_nodash = accession.replace("-", "")
    cik_int = str(int(cik))
    base = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_nodash}"
    # Try common primary doc names
    for name in ("primary_doc.xml", f"{accession}.txt"):
        try:
            content = http_get(f"{base}/{name}")
            if name.endswith(".xml"):
                return content
            # Extract embedded XML from .txt submission
            match = re.search(
                rb"(<\?xml[^>]*\?>\s*<edgarSubmission[\s\S]*?</edgarSubmission>)",
                content,
            )
            if match:
                return match.group(1)
        except HTTPError as e:
            if e.code == 404:
                continue
            raise
    raise FileNotFoundError(f"No Form 144 XML for {accession}")


def is_substantial(filing: Form144Filing, cfg: dict[str, Any]) -> bool:
    min_shares = float(cfg.get("min_shares", 100_000))
    min_value = float(cfg.get("min_value_usd", 1_000_000))
    return filing.shares >= min_shares or filing.value >= min_value


def cluster_stats(
    filing: Form144Filing, history: list[dict[str, Any]], window_days: int
) -> dict[str, Any]:
    try:
        filed = datetime.strptime(filing.filing_date, "%Y-%m-%d").date()
    except ValueError:
        filed = datetime.now(timezone.utc).date()
    cutoff = filed - timedelta(days=window_days)
    peers = []
    for h in history:
        try:
            d = datetime.strptime(h["filing_date"], "%Y-%m-%d").date()
        except (KeyError, ValueError):
            continue
        if d < cutoff or d > filed:
            continue
        if h.get("accession") == filing.accession:
            continue
        peers.append(h)

    same_filer = [p for p in peers if p.get("filer_name", "").lower() == filing.filer_name.lower()]
    total_shares = filing.shares + sum(float(p.get("shares", 0)) for p in peers)
    total_value = filing.value + sum(float(p.get("value", 0)) for p in peers)
    return {
        "window_days": window_days,
        "peer_count": len(peers),
        "same_filer_count": len(same_filer),
        "cluster_shares": total_shares,
        "cluster_value": total_value,
        "peers": peers,
    }


def assess_downside_impact(
    filing: Form144Filing, cluster: dict[str, Any], history: list[dict[str, Any]]
) -> dict[str, Any]:
    """Heuristic, informational market-pressure note — not trading advice."""
    flags: list[str] = []
    score = 0  # 0-5 qualitative pressure score

    if filing.is_executive_or_director:
        flags.append("executive_or_director")
        score += 2

    if filing.shares >= 250_000 or filing.value >= 10_000_000:
        flags.append("very_large_size")
        score += 2
    elif filing.shares >= 100_000 or filing.value >= 1_000_000:
        flags.append("substantial_size")
        score += 1

    if cluster["peer_count"] >= 2:
        flags.append("clustered_filings")
        score += 1
    if cluster["same_filer_count"] >= 1:
        flags.append("repeated_filer")
        score += 1

    # Size vs prior Form 144 average
    prior_values = [float(h.get("value", 0)) for h in history if h.get("accession") != filing.accession]
    prior_avg = (sum(prior_values) / len(prior_values)) if prior_values else None
    vs_prior = None
    if prior_avg and prior_avg > 0:
        vs_prior = filing.value / prior_avg
        if vs_prior >= 2:
            flags.append("large_vs_prior_filings")
            score += 1

    # Planned vs discretionary — plans reduce surprise, but not for very large sales
    if filing.plan_adoption_date:
        flags.append("10b5-1_plan_referenced")
        if "very_large_size" not in flags:
            score = max(0, score - 1)

    # Officer/director + very large sale is always at least elevated
    if filing.is_executive_or_director and "very_large_size" in flags:
        score = max(score, 4)

    score = min(5, score)
    if score >= 4:
        level = "elevated"
        note = (
            f"Elevated near-term downward pressure signal: {filing.filer_name} is "
            f"{'/'.join(filing.relationships) or 'an insider'} proposing sale of "
            f"{_fmt_shares(filing.shares)} shares (~${_fmt_money(filing.value)})."
        )
    elif score >= 2:
        level = "moderate"
        note = (
            f"Moderate downward pressure signal from size and/or role "
            f"({'/'.join(filing.relationships) or 'insider'}; "
            f"{_fmt_shares(filing.shares)} shares / ${_fmt_money(filing.value)})."
        )
    else:
        level = "limited"
        note = (
            f"Limited immediate pressure signal on size/role alone "
            f"({_fmt_shares(filing.shares)} shares / ${_fmt_money(filing.value)})."
        )

    if cluster["peer_count"] >= 2:
        note += (
            f" Cluster: {cluster['peer_count']} other Form 144(s) in "
            f"{cluster['window_days']}d (~${_fmt_money(cluster['cluster_value'])} combined)."
        )
    if vs_prior and vs_prior >= 2:
        note += f" About {vs_prior:.1f}x the average value of prior tracked Form 144s."
    if filing.plan_adoption_date:
        note += f" Filing references a Rule 10b5-1 plan dated {filing.plan_adoption_date}."

    note += " Informational only — not trading advice."

    return {
        "level": level,
        "score": score,
        "flags": flags,
        "note": note,
        "vs_prior_avg_value": vs_prior,
    }


def suggest_actions(
    filing: Form144Filing, cluster: dict[str, Any], impact: dict[str, Any], cfg: dict[str, Any]
) -> list[dict[str, str]]:
    """Concrete follow-up actions suggested by filing/cluster patterns."""
    actions: list[dict[str, str]] = []
    min_shares = float(cfg.get("min_shares", 100_000))
    min_value = float(cfg.get("min_value_usd", 1_000_000))

    if filing.shares >= min_shares or filing.value >= min_value:
        actions.append(
            {
                "action": "Review SPCX / SpaceX-related position exposure",
                "why": (
                    f"Substantial proposed sale by {filing.filer_name} "
                    f"({_fmt_shares(filing.shares)} shares, ${_fmt_money(filing.value)}) "
                    f"can add supply overhang; confirm sizing and risk limits."
                ),
            }
        )

    if filing.is_executive_or_director and (
        filing.shares >= min_shares or filing.value >= min_value
    ):
        actions.append(
            {
                "action": "Consider whether a Rule 10b5-1 (or similar) plan is appropriate for your own trading",
                "why": (
                    "An officer/director Form 144 highlights active insider liquidity. "
                    "If you trade around SpaceX/SPCX news, a pre-planned framework "
                    "reduces timing risk and disclosure stress. Not legal advice."
                ),
            }
        )

    if cluster["peer_count"] >= 2 or cluster["same_filer_count"] >= 1:
        actions.append(
            {
                "action": "Review clustered insider selling for broader sentiment",
                "why": (
                    f"{cluster['peer_count']} other Form 144(s) in "
                    f"{cluster['window_days']} days "
                    f"(${_fmt_money(cluster['cluster_value'])} combined cluster value) "
                    f"may indicate coordinated or repeated selling pressure."
                ),
            }
        )

    if impact["level"] == "elevated":
        actions.append(
            {
                "action": "Check disclosure / compliance calendar",
                "why": (
                    "Elevated insider-sale signal: verify you have no personal "
                    "disclosure obligations, blackout conflicts, or reporting "
                    "deadlines tied to SpaceX/SPCX holdings or related entities."
                ),
            }
        )

    if not filing.plan_adoption_date and filing.is_executive_or_director:
        actions.append(
            {
                "action": "Note discretionary (non-10b5-1) insider sale optics",
                "why": (
                    "No plan adoption date on the Form 144 increases the chance "
                    "the market reads this as opportunistic selling versus a "
                    "pre-scheduled plan."
                ),
            }
        )

    # Deduplicate by action text
    seen = set()
    unique = []
    for a in actions:
        if a["action"] not in seen:
            seen.add(a["action"])
            unique.append(a)
    return unique


def _fmt_shares(n: float) -> str:
    return f"{n:,.0f}"


def _fmt_money(n: float) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.2f}M"
    if n >= 1_000:
        return f"{n/1_000:.1f}K"
    return f"{n:,.0f}"


def format_alert(
    filing: Form144Filing,
    impact: dict[str, Any],
    actions: list[dict[str, str]],
    substantial: bool,
) -> str:
    roles = "/".join(filing.relationships) or "n/a"
    lines = [
        "SPACEX FORM 144 ALERT",
        f"Filer: {filing.filer_name} ({roles})",
        f"Shares: {_fmt_shares(filing.shares)}",
        f"Est. value: ${_fmt_money(filing.value)}",
        f"Filed: {filing.filing_date}",
    ]
    if filing.approx_sale_date:
        lines.append(f"Approx sale: {filing.approx_sale_date}")
    # Base trigger: every new Form 144 pings; substantial is an extra flag
    lines.append("Trigger: NEW Form 144 (any size)")
    if substantial:
        lines.append("Flag: SUBSTANTIAL (100k+ shares or $1M+)")
    else:
        lines.append("Flag: below substantial threshold (still alerting)")
    lines.append(f"Impact: {impact['level'].upper()} — {impact['note']}")
    if actions:
        lines.append("Suggested action:")
        top = actions[0]
        lines.append(f"→ {top['action']}")
        lines.append(f"  Why: {top['why']}")
        if len(actions) > 1:
            for extra in actions[1:]:
                lines.append(f"→ Also: {extra['action']} ({extra['why']})")
    lines.append("Informational public-filing monitor — not trading advice.")
    if filing.index_url:
        lines.append(filing.index_url)
    return "\n".join(lines)


def should_ping(
    filing: Form144Filing,
    substantial: bool,
    actions: list[dict[str, str]],
    impact: dict[str, Any],
) -> bool:
    """Base trigger: ping on every new Form 144, any size.

    Substantial / impact / action logic still enrich the message; they are
    not required to fire the ping.
    """
    return True


def process_filing(
    filing: Form144Filing,
    cfg: dict[str, Any],
    history: list[dict[str, Any]],
) -> dict[str, Any] | None:
    f144_cfg = cfg.get("form144", {})
    window = int(f144_cfg.get("cluster_window_days", 14))
    cluster = cluster_stats(filing, history, window)
    impact = assess_downside_impact(filing, cluster, history)
    substantial = is_substantial(filing, f144_cfg)
    actions = suggest_actions(filing, cluster, impact, f144_cfg)

    # Always build an alert for any new filing (should_ping is always True).
    if not should_ping(filing, substantial, actions, impact):
        return None

    msg = format_alert(filing, impact, actions, substantial)
    return {
        "message": msg,
        "substantial": substantial,
        "impact": impact,
        "actions": actions,
        "cluster": {k: v for k, v in cluster.items() if k != "peers"},
        "filing": asdict(filing),
    }


def run(force_resend: bool = False, alert: bool = True) -> int:
    cfg = load_config()
    f144_cfg = cfg.get("form144", {})
    cik = str(f144_cfg.get("cik", "0001181412"))
    issuer = f144_cfg.get("issuer_name", "Space Exploration Technologies Corp.")

    state = load_state()
    seen = set(state.get("seen_accessions", []))
    history = list(state.get("history", []))

    print(f"Checking Form 144 filings for {issuer} (CIK {cik})...")
    try:
        index = fetch_company_144_index(cik)
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as e:
        print(f"EDGAR lookup failed: {e}", file=sys.stderr)
        return 1

    if not index:
        print("No Form 144 filings found in recent EDGAR submissions.")
        return 0

    alerts_sent = 0
    new_history_entries = []

    # Process oldest-first so cluster math builds correctly
    for item in sorted(index, key=lambda x: x["filing_date"]):
        accession = item["accession"]
        filing_date = item["filing_date"]
        already_seen = accession in seen

        try:
            xml_bytes = fetch_filing_xml(cik, accession)
            filing = parse_form144_xml(xml_bytes, accession, filing_date)
        except Exception as e:
            print(f"Failed to parse {accession}: {e}", file=sys.stderr)
            continue

        hist_entry = {
            "accession": filing.accession,
            "filing_date": filing.filing_date,
            "filer_name": filing.filer_name,
            "shares": filing.shares,
            "value": filing.value,
            "relationships": filing.relationships,
        }

        # Build history without current for relative comparisons if new
        prior_history = [h for h in history if h.get("accession") != accession]
        result = process_filing(filing, cfg, prior_history)

        if accession not in {h.get("accession") for h in history}:
            new_history_entries.append(hist_entry)
            history.append(hist_entry)

        if already_seen and not force_resend:
            print(
                f"Seen: {filing.filer_name} {_fmt_shares(filing.shares)} "
                f"shares ${_fmt_money(filing.value)} filed {filing.filing_date}"
            )
            continue

        print(
            f"New: {filing.filer_name} {_fmt_shares(filing.shares)} shares "
            f"${_fmt_money(filing.value)} filed {filing.filing_date} "
            f"roles={filing.relationships}"
        )

        if result and alert:
            print("--- ALERT ---")
            print(result["message"])
            print("-------------")
            send_sms(result["message"])
            alerts_sent += 1
            state.setdefault("alert_log", []).append(
                {
                    "accession": accession,
                    "sent_at": datetime.now(timezone.utc).isoformat(),
                    "substantial": result["substantial"],
                    "impact_level": result["impact"]["level"],
                    "actions": [a["action"] for a in result["actions"]],
                }
            )
        elif result:
            print("(alert suppressed)")
            print(result["message"])

        seen.add(accession)

    state["seen_accessions"] = sorted(seen)
    # Keep last 200 history rows
    by_acc = {h["accession"]: h for h in history}
    state["history"] = list(by_acc.values())[-200:]
    state["last_check_utc"] = datetime.now(timezone.utc).isoformat()
    save_state(state)

    print(f"Done. Alerts sent: {alerts_sent}. Tracked filings: {len(state['history'])}.")
    return 0


if __name__ == "__main__":
    force = "--force" in sys.argv
    dry = "--dry-run" in sys.argv
    sys.exit(run(force_resend=force, alert=not dry))
