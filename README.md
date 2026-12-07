# Stock Alerts

Text alerts when TSLA, SPCX, or PLTR drop 20%+ in a day, plus news headlines.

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
3. If it works, alerts will run automatically every 30 min during Nasdaq 23/5 hours
   (night session **9:00 PM–4:00 AM ET** starting Sunday night, plus pre/regular/post
   sessions through Friday 8:00 PM ET)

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

## Nasdaq schedule (23/5)

Sweeps use `market_hours.py` (America/New_York) as the source of truth:

| Session | Hours (ET) |
|---|---|
| Night | 9:00 PM – 4:00 AM (week starts Sunday 9:00 PM) |
| Pre-market | 4:00 AM – 9:30 AM |
| Regular | 9:30 AM – 4:00 PM |
| Post-market | 4:00 PM – 8:00 PM |
| Pause | 8:00 PM – 9:00 PM daily |
| Closed | Friday 8:00 PM → Sunday 9:00 PM |

GitHub Actions cron is UTC and runs every 30 minutes across those windows; each job skips when the ET session gate says the market is closed.

## Note on carrier email-to-SMS

Your earlier test to `txt.att.net` failed. Straight Talk may use a different gateway (often `vtext.com` for Verizon-based plans). Twilio is more reliable and is the recommended path.
