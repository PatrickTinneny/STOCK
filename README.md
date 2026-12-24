# Stock Alerts

Text alerts when configured tickers drop hard, plus news headlines.

**Market data:** Yahoo Finance (free), via the `yfinance` library — any ticker Yahoo lists works (including SPCX).

**Default day-over-day threshold:** 20% (edit `config.json`).

**SPCX lockup absolute alert:** 5% below after-hours reference **$134.93** → trigger **$128.18**.

```bash
# Config sweep (Yahoo Finance)
python dip_alert.py --dry-run

# Any ticker, absolute % drop from a reference price
python dip_alert.py --ticker SPCX --reference 134.93 --drop-percent 5 --dry-run
python dip_alert.py -t AAPL --reference 200 --drop-percent 5 --dry-run
```


## SpaceX Form 144 monitor

`form144_monitor.py` watches SEC EDGAR for **Form 144** filings on
**Space Exploration Technologies Corp.** (CIK `0001181412`, ticker SPCX).

**When Patrick gets pinged**
- **Only substantial filings:** **100,000+ shares** or **$1M+** estimated value
  (minor/routine Form 144s stay silent)
- Downside-pressure note: executive/director role, cluster/repeat filings, size vs prior
- Action-needed note: e.g. review position exposure, consider a Rule 10b5-1 plan,
  check disclosure obligations — with a plain **what** and **why**

Runs every **15 minutes** via `.github/workflows/form144-alerts.yml` (plus agent timer).
Informational public-filing monitor only — **not trading advice**.

```bash
python form144_monitor.py          # alert on newly seen filings
python form144_monitor.py --dry-run
python form144_monitor.py --force  # re-alert even if already seen
```

## What you need to do (3 steps)

### Step 1: Push this code to GitHub

Your repo is at https://github.com/PatrickTinneny/STOCK (currently empty).

From a computer with Git installed, run:

```bash
git clone https://github.com/PatrickTinneny/STOCK.git
cd STOCK
# Copy these files into the folder, then:
git add .
git commit -m "Add stock alert system"
git push origin main
```

Or start a **new Cursor agent** at [cursor.com/agents](https://cursor.com/agents), select the **STOCK** repo, and ask it to push this code.

### Step 2: Set up Twilio (for text messages)

1. Sign up free at https://www.twilio.com/try-twilio
2. Get a Twilio phone number (free trial includes one)
3. Copy your **Account SID**, **Auth Token**, and **Twilio phone number**
4. In your GitHub repo, go to **Settings → Secrets and variables → Actions** and add:

| Secret name | Value |
|---|---|
| `TWILIO_ACCOUNT_SID` | Your Account SID |
| `TWILIO_AUTH_TOKEN` | Your Auth Token |
| `TWILIO_PHONE_NUMBER` | Your Twilio number (e.g. +15551234567) |
| `ALERT_PHONE_NUMBER` | Your phone (e.g. +18394328004) |

### Step 3: Turn on alerts

1. Go to your repo on GitHub → **Actions** tab
2. Click **Stock Alerts** → **Run workflow** to test
3. If it works, alerts will run automatically every 30 min during market hours

## Test locally

```bash
pip install -r requirements.txt
python dip_alert.py
python news_monitor.py
```

Set env vars for Twilio to actually send texts:

```bash
export TWILIO_ACCOUNT_SID=your_sid
export TWILIO_AUTH_TOKEN=your_token
export TWILIO_PHONE_NUMBER=+15551234567
export ALERT_PHONE_NUMBER=+18394328004
```

## Broker books (kept separate)

Two accounts, two strategies — never merge them:

| File | Broker | Strategy |
|------|--------|----------|
| [`data/robinhood.json`](data/robinhood.json) | Robinhood | Quick-profits / higher-risk idea testing |
| [`data/fidelity.json`](data/fidelity.json) | Fidelity | Long-term growth — buy and hold (do not sell) |

Robinhood results inform what to buy in Fidelity; they are not the same playbook. Update each file after big trades or new screenshots.

## Config

Edit `config.json` to change tickers or dip threshold.

## Note on carrier email-to-SMS

Your earlier test to `txt.att.net` failed. Straight Talk may use a different gateway (often `vtext.com` for Verizon-based plans). Twilio is more reliable and is the recommended path.
