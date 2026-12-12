# Patrick Trading System v1.2 — FLY · NVDA · SPCX

**As of:** Dec 12, 2026  
**Not investment advice.** Written rules only — no gut overrides.  
**Books stay separate:** Robinhood = test / swing · Fidelity IRA = compound / hold.

Live refs (RTH close Dec 11): FLY ~$19.82 · NVDA ~$127.41 · SPCX ~$144.88 · WDC ~$303.83

---

## 0. Hard laws (never break)

1. **Two books, two jobs.** Robinhood executes swings and tests. Fidelity only buys/holds cores (no short-term sells).
2. **Only three cores.** FLY, NVDA, SPCX. Everything else is noise until cores are sized and rules are followed for 20 trading days.
3. **No new far-dated covered calls.** Lesson locked. Strike touch ≠ shares called away.
4. **No trade without a written trigger** from this doc (number + condition). If it isn’t here, don’t trade.
5. **One open swing thesis at a time** on SPCX (Robinhood). Finish or cancel before starting another.
6. **Valid session only for that broker.** Place **no order** outside the allowed window for the broker that will execute it (§0.1–§0.2). Wrong broker + wrong clock = **no trade**.
7. **Overnight / 23/5 banned for v1** on both brokers (even if an exchange is open).
8. **Hard share floor = 135.** Patrick will **not sell below 135 shares** in **any** core position — **FLY, NVDA, or SPCX** — on **either** broker. Chart, price action, stops, and swing triggers **do not override** this. If a sell would leave that core below **135 sh** in that book, **do not place the sell**.

### 0.1 US equity market hours (Eastern Time)

All times **America/New_York**. Weekdays only unless noted. Closed most US exchange holidays (and early close days — see below).

| Session | Hours (ET) | Exchange reality |
|---------|------------|------------------|
| **Regular (RTH)** | **9:30 AM – 4:00 PM** | Official open/close auctions; reference prices for all “daily close” rules |
| **Pre-market** | **4:00 AM – 9:30 AM** | Extended hours |
| **After-hours** | **4:00 PM – 8:00 PM** | Extended hours |
| **Overnight / 23/5** | **~9:00 PM – 4:00 AM** (pause **8:00–9:00 PM**) | Live on Nasdaq/NYSE Arca since **Dec 6, 2026**; **not used** by this system |
| **Weekend** | Sat–Sun | No system trades (Sunday 9 PM may start exchange overnight — still **banned** here) |

#### Broker constraint (Patrick — locked)

| Broker | Allowed order windows for this system |
|--------|----------------------------------------|
| **Robinhood** | **RTH + pre-market + after-hours** (4:00 AM–8:00 PM ET combined). Limit orders preferred off-RTH. **No overnight (9 PM–4 AM).** |
| **Fidelity (IRA)** | **Regular New York session only: 9:30 AM – 4:00 PM ET.** **No** pre-market. **No** after-hours. **No** overnight. |

**Hard rule:** If the clock is outside that broker’s row, **do not place the order** — wait for the next valid window. Do not route a Fidelity idea through “I’ll just do it on Robinhood after-hours” unless the **position lives on Robinhood**.

#### Recent change (awareness)

- **Dec 6, 2026:** Nasdaq / NYSE Arca **23/5** hours. Regular **9:30–4:00 ET unchanged**.  
- Early closes (e.g. day after Thanksgiving / Christmas Eve when applicable): Fidelity “RTH” ends at the **early close**; Robinhood extended still follows broker rules but triggers still use that day’s official close.  
- If the app rejects the order, **stop** — do not switch sessions/brokers ad hoc.

### 0.2 Core × broker × valid session map

Triggers (highs, closes, stops) always use **RTH daily data**. **Order placement** must match this table:

| Core | Broker | Valid entry/exit order windows | Notes |
|------|--------|--------------------------------|-------|
| **NVDA** | **Robinhood** | Pre-market **4:00–9:30** · RTH **9:30–4:00** · After-hours **4:00–8:00** | Stops/trims: evaluate on RTH close; may **execute** RH stop/trim in AH the same day **or** pre-market next day (limit ≤1% from last). |
| **NVDA** | **Fidelity** | **RTH 9:30–4:00 only** | Buy-only adds. If signal appears after 4:00, wait until **next RTH**. |
| **FLY** | **Robinhood** | Pre **4:00–9:30** · RTH **9:30–4:00** · AH **4:00–8:00** | Test sleeve only after SPCX swing live 20 sessions. |
| **FLY** | **Fidelity** | **RTH 9:30–4:00 only** | Core adds/holds. No AH/pre. |
| **SPCX** (listed) | **Robinhood** | Pre **4:00–9:30** · RTH **9:30–4:00** · AH **4:00–8:00** | **Swing sells/rebuys:** prefer **RTH**; allowed in RH pre/AH **only** after an RTH trigger already fired (limit, ≤1% slip). |
| **SPCX** (listed) | **Fidelity** | **RTH 9:30–4:00 only** | **No swing sells.** Core hold / rare floor-respecting activity RTH only. |
| **Private SpaceX** (non-`SPCX`) | N/A / tender platform | **Only during published tender/secondary window** | Not exchange hours. Document window before any order (§6). |

**Rule:** “Daily close” = official **regular-session** close (or early-close print) — **never** a pre-market, after-hours, or overnight print.

---

## 1. Account map (current)

| Name | Robinhood | Fidelity IRA | Role |
|------|-----------|--------------|------|
| **NVDA** | ~213 sh (~$27k, ~46% of RH) | ~191 sh (~$24k) | Core compounder both books |
| **FLY** | ~11 sh (noise) | **1,300 sh (~$26k)** | Core in Fidelity; RH ignore until sized |
| **SPCX** | **18 sh** (swing sleeve seed) | **557 sh (~$81k)**; 200 covered by Jan’29 calls | Core hold in Fidelity; **swings only in RH** |
| **WDC** | — | 231 sh + −2 Jan’29 $380C | **Outside system** — conflict (see §5) |

**Implied capital for rules:**  
- RH deployable after noise cuts ≈ aim **$45–60k** focused book.  
- Fidelity fund **~$232k** (almost $0 cash).

---

## 2. Position sizing (all three)

### 2.1 Target weights (after cleanup)

**Robinhood (swing / test book) — % of RH equity**

| Sleeve | Min | Target | Max | Notes |
|--------|-----|--------|-----|-------|
| NVDA core | 30% | **40%** | 50% | Hold with stop; not a day-trade |
| SPCX swing | 10% | **20%** | 25% | Only capital used for sell-the-rip / buy-the-dip |
| FLY test | 0% | **10%** | 15% | Optional; only after RH SPCX sleeve is live |
| Cash | 15% | **20%** | 30% | Required for rebuys |
| Other | 0% | 0% | 5% | Temporary only |

**Fidelity (IRA compound book) — % of IRA equity**

| Sleeve | Min | Target | Max | Notes |
|--------|-----|--------|-----|-------|
| SPCX core | 25% | **30–35%** | 40% | Do **not** swing-sell |
| NVDA core | 10% | **15–20%** | 25% | Add on weakness with cash |
| FLY core | 8% | **10–12%** | 15% | Launch/catalyst hold |
| Cash | 5% | **10%** | 20% | Build via contributions / settlements — not by selling cores |
| Everything else | — | shrink | — | Starve; no new cash |

### 2.2 Risk per action

| Action | Max risk |
|--------|----------|
| Single RH swing sell | ≤ **33%** of RH SPCX sleeve shares **and** leave ≥ **135** RH SPCX |
| Single RH swing rebuy | ≤ **cash reserved for SPCX** (see §4); never margin panic |
| New Fidelity buy (any core) | ≤ **5%** of IRA per fill; wait 5 sessions between adds |
| Hard stop (RH NVDA) | Close/trim if RH NVDA closes **below $120** on a daily basis (adjust only in writing) — **stop at 135 sh floor** |
| Any core sell | **Forbidden** if remaining shares in that book would be **&lt; 135** |

### 2.3 Share floors (never sell below)

**Universal hard floor (Patrick — locked):** **135 shares** for **FLY, NVDA, and SPCX** in **each** book that holds them. Non-negotiable. Applies to every sell, trim, stop, and swing exit.

| Ticker | Fidelity floor | Robinhood floor |
|--------|----------------|-----------------|
| **All cores (hard)** | **≥ 135 sh** | **≥ 135 sh** |
| SPCX (preferred buffer) | **350 sh** preferred (keep above covered 200 + buffer; don’t touch covered 200 for swings) | Hard floor **135**; only shares **above 135** are swingable |
| NVDA (preferred) | **150 sh** preferred (≥ hard 135) | **150 sh** preferred (≥ hard 135) |
| FLY (preferred) | **1,000 sh** preferred (≥ hard 135) | No sells until sleeve ≥ **135**; preferred test size ≥ 200 |

**Math for any sell:** `shares_after_sell ≥ 135` in that broker for that ticker, else **cancel the sell**. If the position is already **below 135**, **hold** — do not sell further until adds bring it above the floor.

---

## 3. Entry / exit rules by name

### 3.1 NVDA — “engine”

**Fidelity (RTH 9:30–4:00 only):** Buy-only. Add when: (a) cash ≥ $3k, AND (b) NVDA is ≥ **5% below** its 20-session high, AND (c) no other IRA add in last 5 sessions. Place the buy **during RTH**; if decided after the close, wait until **next RTH**.  
**Robinhood (pre / RTH / AH):** Hold core.  
- **Trim 10% of RH NVDA** only if weight > 50% after a ≥ **12%** rip from local swing low (RTH closes) **and** shares remaining after trim ≥ **135**. May fill trim in RH pre/AH with a limit.  
- **Hard risk:** RTH daily close **below $120** → sell enough RH NVDA to fund 20% cash (once; then rewrite stop here) **but never below 135 sh**. If funding 20% cash would breach 135, sell only down to **135** and rewrite the cash plan in writing. May execute that sell in RH after-hours same day or pre-market next day.  
- **No covered calls** on NVDA.  
- **Never** place NVDA orders on Fidelity outside 9:30–4:00 ET.  
- **Floor:** never sell NVDA (either book) below **135 sh**, regardless of chart.

### 3.2 FLY — “catalyst hold”

**Fidelity (RTH only):** Hold ≥ preferred floor (1,000) and never below **135**. Add only on: failed launch recovery (price −15% from pre-event within 10 RTH sessions) OR new major contract headline **and** cash available — max 5% IRA. Order **9:30–4:00 ET only**.  
**Do not** sell FLY in IRA for SPCX swings. **Do not** sell FLY in either book if remaining shares would be **&lt; 135**.  
**Robinhood (pre / RTH / AH):** Ignore 11-sh stub (already below floor — **hold**, no sell). Build FLY test sleeve only after SPCX swing rules are followed for 20 RTH sessions; no FLY sells until RH FLY ≥ **135** after the sell.

### 3.3 SPCX — split personality (critical)

| Book | Mode | Order clock |
|------|------|-------------|
| **Fidelity** | **Core hold.** No swing sells. Hard floor **135**; preferred **350**. Covered 200 sh locked by Jan’29 calls. | **9:30 AM – 4:00 PM ET only** |
| **Robinhood** | **Only place swings are allowed.** See §4. Hard floor **135** — swing only shares **above** 135. | Pre **4:00–9:30** · RTH **9:30–4:00** · AH **4:00–8:00** (no overnight) |

**Public vs private:** `SPCX` is **listed Class A common**. Swing rules assume **brokerage SPCX**. Private SpaceX lots (tenders/secondaries) stay **out of scope** until lot size + window are documented (§6).

---

## 4. SPCX swing plan (Robinhood) — first deliverable

### 4.1 Mechanics (public SPCX only · Robinhood clocks)

- **Broker:** Robinhood only (Fidelity SPCX is not swing inventory).  
- **Hard floor:** RH SPCX must stay ≥ **135 sh** after every sell. Only the excess above 135 is swing inventory.  
- **Trigger clock:** RTH highs/closes only (§0.1).  
- **Order clock:** After a trigger fires, place the limit during RH **pre-market, RTH, or after-hours** — **not** overnight. Prefer RTH fills.  
- Max slip: limit within **1%** of last trade.  
- Settlement: cash must be available **before** rebuy if the account blocks unsettled reuse.  
- Options: **do not** use options for this swing v1.

### 4.2 Sleeve setup (one-time)

1. Cut RH noise per `strategy.md` (GME/AMD/tiny FLY; decide INTC).  
2. Allocate **20% of RH equity** to SPCX swing sleeve (cash + shares).  
3. Seed: existing **18 RH SPCX** count toward sleeve; **no sells** until sleeve is large enough that a tranche still leaves ≥ **135**. Buy more when §4.4 rebuy triggers fire **or** initial build if sleeve &lt; 10% RH / below swingable size.  
4. Write down **Swing Entry Anchor (SEA)** = average cost of current RH SPCX sleeve after each fill.  
5. **Swingable shares** = `max(0, RH_SPCX_shares − 135)`.

### 4.3 When to SELL (scale out)

Sell **one tranche only** when **all** are true:

1. RH SPCX **swingable** shares (`sleeve − 135`) ≥ **50** (if sleeve ≤ 135 or swingable &lt; 50 → **no sell**; build first), AND  
2. Price is **≥ +12%** above the active SEA (or above last rebuy fill if mid-swing), AND  
3. Price makes a **new 10-session high**, AND  
4. Same day or next day: **closes red** after that high **or** intraday gives back **≥ 4%** from the session high, AND  
5. After the sell, RH SPCX shares remaining ≥ **135** (hard floor — chart cannot override).

**Sell size:** **25%** of **swingable** shares (`sleeve − 135`), round down to whole shares — **never** more than would breach 135.  
**Cap:** at most **one** sell tranche per **5 trading sessions**.  
**Park proceeds** in RH cash earmarked “SPCX rebuy” — do not spend on other tickers.

### 4.4 When the bounce is “confirmed” enough to REBUY

After a sell, set **Local High (LH)** = highest close in the 5 sessions around the sell.  

Rebuy **one tranche** when **all** are true:

1. Price has pulled back **≥ 8%** from LH, AND  
2. At least **2 sessions** have traded since the sell, AND  
3. **Bounce confirmation (pick A or B — both allowed):**  
   - **A (close confirm):** 2 consecutive daily closes **up**, and the second close is **above** the prior day’s high, OR  
   - **B (level reclaim):** daily close back **above** the 50% retracement of the LH→swing-low move (i.e. recovered half the dip), AND  
4. Rebuy limit is **≤ LH − 6%** (don’t chase back near the high).

**Rebuy size:** min of  
- shares sold in the last tranche, OR  
- 100% of earmarked SPCX cash / price.  

**If 15 sessions pass with no rebuy trigger:** cancel the swing; either hold cash or restart SEA with a written note (no revenge size-up).

### 4.5 Abort rules (mandatory)

- Abort swing (stop selling) if RH SPCX **swingable** shares drop **below 50** (i.e. sleeve ≤ **185** with a 50-share minimum tranche, or at the **135** floor).  
- Abort rebuy if SPCX has a **−20%** crash from LH in &lt; 5 sessions — wait for a new 10-session base (flat range) before any buy.  
- Never sell Fidelity SPCX to fund a RH rebuy.  
- Never sell SPCX that is **legally/broker-locked** (restricted, tender escrow, etc.).  
- **Never** sell any core (FLY / NVDA / SPCX) below **135 sh** in that book — floor beats every trigger.

### 4.6 Worked example (numbers only)

Assume SEA = $145, sleeve = **200 sh** (swingable = 200 − 135 = **65**).  
- Sell trigger when SPCX ≥ $145 × 1.12 = **$162.40**, new 10-day high, then red/giveback → sell **25% of 65 ≈ 16 sh** (leave ≥ 135).  
- After sell: 184 sh (≥ 135 ✓).  
- LH = $165. Pullback need = $165 × 0.92 = **$151.80**.  
- Rebuy when dip ≤ $151.80 and bounce A or B fires; limit ≤ $165 × 0.94 = **$155.10**.  
- Buy back ≤ 16 sh with earmarked cash.  
- **Counter-example:** sleeve = 18 sh (current seed) → swingable = 0 → **no sells** until built past 135 + tranche size.

---

## 5. Western Digital short calls — fit vs conflict

### Conflicts with this system

| Conflict | Why it matters |
|----------|----------------|
| **Not a core** | WDC is outside FLY/NVDA/SPCX — competes for attention and IRA weight (~26% of Fidelity longs). |
| **Caps upside / locks shares** | −2 Jan’29 $380 calls cover **200 / 231** WDC sh until 2029 unless bought back. |
| **Blocks cash** | Buy-to-close costs **~$19–22k**; IRA cash **$0.97** → cannot fund NVDA/SPCX/FLY adds or option cleanup. |
| **Opposite lesson** | System bans new LEAPS; existing WDC package is the largest strategy loss (−$34.7k). |

### How it fits (narrowly)

- **Ignore WDC for swing signals.** No WDC trades in v1 except: (a) hold stock per IRA buy/hold, (b) optional future buy-to-close when cash ≥ close debit + $5k buffer.  
- **Uncapped ~31 WDC sh** are irrelevant to the three-core system — do not add.  
- **Priority:** free RH cash first (noise/INTC rules); build Fidelity cash via contributions; only then consider closing WDC shorts if Patrick still wants uncapped WDC.

**Rule:** Until WDC shorts are closed or expire, treat WDC as **frozen inventory**, not a trading sleeve.

---

## 6. Needs Patrick’s input (blockers)

Reply with numbers/choices so v1.1 can lock:

1. **Confirm:** SPCX swings **Robinhood-only** (recommended) — or do you authorize limited Fidelity trims above the floor?  
2. **Floors (locked):** Hard floor **135** on FLY / NVDA / SPCX every book. Preferred buffers still SPCX Fid 350 / NVDA 150 / FLY Fid 1000 unless you change them.  
3. **RH SPCX sleeve target:** 20% OK, or pick a **fixed share count** (must support ≥ **135** floor + swingable tranche, e.g. **200+**).  
4. **NVDA hard stop $120** on RH — accept or give alternate price (still capped by 135-sh floor).  
5. **Private SpaceX:** Any shares **outside** brokerage `SPCX`? If yes: lot size, broker/platform, next tender/secondary window.  
6. **Cash plan:** Will you sell RH noise + decide INTC this week to fund the sleeve?  
7. **WDC:** Hold shorts until expiry, or commit to buy-to-close when cash hits $25k?

---

## 7. Daily checklist (no gut)

**Before any order**  
- [ ] Which **broker** holds this position?  
- [ ] Is now inside that broker’s allowed window (§0.1–§0.2)? If **no** → **do not place**  
- [ ] If this is a **sell** of FLY / NVDA / SPCX: will shares remaining stay ≥ **135**? If **no** → **do not place**  

**Open (by 9:45 ET)**  
- [ ] Note FLY / NVDA / SPCX **RTH** prior close and RH cash  
- [ ] If in SPCX swing: write LH, SEA, earmarked cash, and **swingable = shares − 135** on one line  
- [ ] Fidelity adds only if clock is **9:30–4:00**; else wait  

**Close (after 4:00 ET)**  
- [ ] Did any §3 or §4 **RTH** trigger fire?  
- [ ] Yes + **Robinhood** position → may place RH limit in **after-hours (to 8:00)** or pre-market tomorrow **only if floor still holds**  
- [ ] Yes + **Fidelity** position → **wait until next RTH 9:30–4:00** (no Fid AH/pre)  
- [ ] No trigger → **no trade**  
- [ ] Log fill or “no trade / waiting for window / floor block” in one sentence  

**Weekly**  
- [ ] Weights vs §2 targets  
- [ ] Every core position still ≥ **135 sh** (or hold stub with no sells)  
- [ ] WDC ignored unless cash ≥ close plan  
- [ ] Still ≤ one SPCX swing thesis  
- [ ] No overnight orders slipped in  

---

## 8. Versioning

- **v1** — initial system + hours.  
- **v1.1** — broker session split: RH = pre/RTH/AH; Fidelity = RTH only.  
- **v1.2** — hard share floor **135** on FLY / NVDA / SPCX every book; swing/sell math uses shares above 135 only.  
- Change a number only by editing this file and dating the change — not mid-trade by feeling.
