# Stock Alerts

Text alerts for dips, Firefly/Nvidia monitoring, and a **Sunday ~8 PM ET Robinhood premarket ping**.

Primary focus: **FLY** (trim watch) + **NVDA** + **SPCX**, with portfolio snapshots for Robinhood (practice) and Fidelity (long-term). Monitoring only — no trade execution.

See `FLY_MONITOR.md` for the full Firefly checklist (launches, patents, sites, Rocket Lab, US/EU contracts, social).

## Sunday premarket ping

```bash
python sunday_premarket_brief.py
```

GitHub Action `Sunday Premarket Ping` runs Monday 01:00 UTC (Sunday 8 PM EST). Needs Twilio repo secrets.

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

## Config

Edit `config.json` to change tickers or dip threshold.

## Note on carrier email-to-SMS

Your earlier test to `txt.att.net` failed. Straight Talk may use a different gateway (often `vtext.com` for Verizon-based plans). Twilio is more reliable and is the recommended path.
