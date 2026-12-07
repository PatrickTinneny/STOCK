# Patrick's Setup Checklist

Follow these steps in order. Check each box as you go.

---

## PART A: Finish Twilio (text messages)

You already started a Twilio account! You just need to finish it.

### A1. Verify your email
- [ ] Open Gmail on your phone
- [ ] Find email from **Twilio** — "Verify your Email"
- [ ] Enter code **M8U72W** on the Twilio website (or click the link in the email)
  - If the code expired, go to https://www.twilio.com/login and request a new one

### A2. Get a Twilio phone number
- [ ] Log in at https://console.twilio.com
- [ ] Click **Get a trial phone number** (or go to Phone Numbers → Buy a number)
- [ ] Pick any US number — it's free on trial
- [ ] Write it down: `+1__________`

### A3. Copy your credentials
- [ ] On the Twilio Console home page, find:
  - **Account SID** — starts with `AC...`
  - **Auth Token** — click to reveal
  - **Your Twilio phone number** — from step A2
- [ ] Keep these handy for Part C

### A4. Verify your personal phone (required for trial)
- [ ] In Twilio Console: **Phone Numbers → Manage → Verified Caller IDs**
- [ ] Click **Add a new Caller ID**
- [ ] Enter your phone: **(839) 432-8004**
- [ ] Twilio will text/call you a code — enter it to verify

---

## PART B: Push code to GitHub

### B1. Start a new Cursor agent WITH your repo
This is the step that was missing before.

- [ ] On your **computer** (not phone), go to: https://cursor.com/agents
- [ ] Click the **+ New Agent** button
- [ ] When it asks for a repo, select: **PatrickTinneny/STOCK**
- [ ] In the message box, paste this exactly:

```
Push the stock alert code to this repo. The code includes:
- dip_alert.py (20% drop monitor for TSLA, SPCX, PLTR)
- news_monitor.py (headline alerts)
- notify.py (Twilio SMS)
- .github/workflows/alerts.yml (runs every 30 min during Nasdaq 23/5 hours, incl. 9 PM–4 AM ET night session)
- config.json, requirements.txt, README.md

Merge to main branch.
```

- [ ] Wait for the agent to finish — you should see files appear at:
  https://github.com/PatrickTinneny/STOCK

### B2. Confirm it worked
- [ ] Visit https://github.com/PatrickTinneny/STOCK
- [ ] You should see files like `dip_alert.py`, `README.md`, etc.
- [ ] If the repo is still empty, tell that agent: "The repo is still empty. Please push the code."

---

## PART C: Connect Twilio to GitHub (so alerts actually text you)

### C1. Add secrets to your repo
- [ ] Go to: https://github.com/PatrickTinneny/STOCK/settings/secrets/actions
- [ ] Click **New repository secret** for each of these:

| Name | What to paste |
|------|---------------|
| `TWILIO_ACCOUNT_SID` | Your Account SID (starts with AC) |
| `TWILIO_AUTH_TOKEN` | Your Auth Token |
| `TWILIO_PHONE_NUMBER` | Your Twilio number (e.g. +15551234567) |
| `ALERT_PHONE_NUMBER` | Your phone: +18394328004 |

### C2. Test it
- [ ] Go to: https://github.com/PatrickTinneny/STOCK/actions
- [ ] Click **Stock Alerts** on the left
- [ ] Click **Run workflow** → **Run workflow** (green button)
- [ ] Wait ~30 seconds, then check your phone for a text

---

## PART D: You're done!

Once Part C works, alerts run automatically every 30 minutes during Nasdaq 23/5 hours: night session 9:00 PM–4:00 AM ET (starts Sunday night), plus pre-market, regular, and post-market through Friday 8:00 PM ET.

### To change which stocks are monitored:
Edit `config.json` in your repo and change the `tickers` list.

### If something breaks:
Come back to Cursor and start a new agent on the STOCK repo. Say what went wrong and I'll fix it.

---

## Quick links

| What | URL |
|------|-----|
| Your GitHub repo | https://github.com/PatrickTinneny/STOCK |
| Twilio Console | https://console.twilio.com |
| Cursor Agents | https://cursor.com/agents |
| GitHub Secrets | https://github.com/PatrickTinneny/STOCK/settings/secrets/actions |
| Run alerts manually | https://github.com/PatrickTinneny/STOCK/actions |
