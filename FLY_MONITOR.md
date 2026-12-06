# Firefly Aerospace (FLY) Monitoring

Ongoing watch for Patrick’s FLY / NVDA / SPCX plan (Robinhood practice book; Fidelity long-term). **Monitoring only — no trade placement and no exact sell-price advice.**

## What runs

| Script | Purpose |
|--------|---------|
| `sunday_premarket_brief.py` | **Sunday ~8 PM ET** Robinhood premarket ping: FLY + NVDA week, catalysts, RH/Fidelity standings → SMS |
| `fly_monitor.py` | FLY + SPCX prices, Yahoo/IR headlines, social portals, US + Europe contract probes, **launches**, **patents**, **launch sites**, **Rocket Lab (RKLB)**; writes `reports/fly_latest.json` |
| `dip_alert.py` | Large single-day dips (config tickers) |
| `news_monitor.py` | Headline SMS sweep for config tickers |

### GitHub Actions

- `.github/workflows/sunday-premarket.yml` — Mondays 01:00 UTC (= Sunday 8 PM EST) + early EDT-adjacent slot; also manual `workflow_dispatch`
- `.github/workflows/fly-monitor.yml` — weekdays during US market hours + manual run

Twilio secrets required for SMS: `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER`, `ALERT_PHONE_NUMBER`.

## Sunday premarket ping

Robinhood’s overnight/Sunday session typically opens around **8:00 PM Eastern** for Monday. The brief includes:

1. Firefly price (day/week) + catalyst-tagged headlines  
2. Nvidia price action + updates  
3. Robinhood + Fidelity standings from `data/portfolios.json` (live-marked focus tickers when Yahoo data works)

Update `data/portfolios.json` after big trades so the ping stays accurate.

Local test:

```bash
pip install -r requirements.txt
python sunday_premarket_brief.py
```

## Programmed FLY checks (fly_monitor.py)

1. **Launches / outcomes** — baseline in `data/fly_baseline.json` + scrape `fireflyspace.com/missions/` + launch-tagged news; flags possible new Alpha/Blue Ghost events  
2. **Patents** — baseline granted/apps + PatentsView assignee probe + patent news keywords  
3. **Launch sites / infra** — Vandenberg / Wallops / Esrange / Cape baselines + site-tagged news probes  
4. **Competitors** — Rocket Lab (`RKLB`) price + peer headlines  
5. **Social** — X/Reddit/Stocktwits portal list (X full-archive may need elevated billing scopes)  
6. **US gov / DLA** — SAM.gov, USAspending, DLA/SSC portals + keyword probes (no direct DLA primes found; DoD/NASA active)  
7. **Europe** — ESA eTendering, UKSA, DLR, CNES, ASI, EU funding portals + known ties (Lunar Pathfinder, QASCOM/ASI COLLINS, Nammo UK)

## European tracking — where to look

| Source | URL |
|--------|-----|
| ESA esa-star | https://esastar-publication-ext.sso.esa.int/ |
| ESA Newsroom | https://www.esa.int/Newsroom |
| UK Space Agency | https://www.gov.uk/government/organisations/uk-space-agency |
| DLR | https://www.dlr.de/en/latest |
| CNES | https://cnes.fr/en |
| ASI | https://www.asi.it/en/ |
| EU Funding & Tenders | https://ec.europa.eu/info/funding-tenders/opportunities/portal/screen/home |
| EU Defence Industry & Space | https://defence-industry-space.ec.europa.eu/ |

## Data files

- `data/fly_baseline.json` — launch history, patents, sites, peer list  
- `data/portfolios.json` — Robinhood + Fidelity snapshot for Sunday brief  
