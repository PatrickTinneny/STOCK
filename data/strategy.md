# Dual-book profit plan

**As of:** Dec 12, 2026 (~1:00 AM ET)  
**Not investment advice** — planning snapshot only. No trade execution.

Two brokers, two playbooks. Never blend them.

| Book | File | Playbook |
|------|------|----------|
| Robinhood | `robinhood.json` | Higher-risk idea testing with defined exits |
| Fidelity IRA | `fidelity.json` | Long-term compound — buy, don't sell for short-term P&L |

## Robinhood (~$59.8k, −19% vs cost)

**Target shape:** 1 core 35–45% · 1–2 active trades 15–25% each · 15–25% cash

1. Sell noise: GME, AMD, tiny FLY (~$746)
2. Decide INTC in 48h (thesis or trim half) — −$8.3k hole
3. Cap specs at 2–3 keepers; exit the rest
4. Run NVDA with stop + trim rules
5. Next adds only with catalyst + $3k–$8k size

## Fidelity Rollover IRA ($232,034.12)

1. Do not sell stock to “fix” underwater marks
2. Starve losers of new cash: APLD, STDN, XE, KTOS
3. When cash appears, feed: NVDA, AVGO (scale), SPCX on dips, CRWD
4. SPCX + WDC ≈ 56% of longs — these *are* the portfolio
5. **Covered-call LEAPS are live (Jan 19 2029, ~769 DTE)** — they explained the ~$39.6k gap:

| Package | Covered | Short call | Strategy value | Strategy P&L |
|---------|---------|------------|----------------|--------------|
| APLD | 200 | −2 × $27C | $1,413 | −$2,880 (−67%) |
| CRWD | 100 | −1 × $270C | $15,405 | −$4,068 (−21%) |
| SPCX | 100 | −1 × $150C | $9,676 | −$1,076 (−10%) |
| SPCX | 100 | −1 × $165C | $10,221 | −$1,076 (−10%) |
| WDC | 200 | −2 × $380C | $38,658 | −$34,679 (−47%) |

6. **Options rules for this IRA:** do not sell new long-dated calls against NVDA / uncapped SPCX / AVGO. Buying back shorts needs cash you don’t have ($0.97) — so no new LEAPS until dry powder exists. Uncovered SPCX (~357 sh) and WDC (~31 sh) keep some uncapped upside.

### Lesson locked (Patrick · Dec 12, 2026)

**Wrong assumption:** “As soon as the stock hits my strike, the shares get called away.”  
**Reality:** Touching the strike only means the call is at/near the money. Far-dated calls still have lots of **time value**, so buyers almost never exercise early — especially 2029 LEAPS. Assignment usually waits until **near expiration** when the call is ITM (sometimes earlier around dividends).  

That is why these packages can sit underwater for years **without** giving the clean exit he expected, while still capping upside. **Rule:** no more far-dated covered calls. If calls are used later, short-dated only — and strike touch ≠ automatic call-away.

## Cross-book edge

- Promote RH winners into Fidelity adds — never copy RH losers into the IRA
- Do not raid the IRA to fund Robinhood
- Keep RH ≤ 4 names; Fidelity compounds the conviction list
