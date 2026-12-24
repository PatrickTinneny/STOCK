# Standing watch — Tesla (`TSLA`) autonomous robotaxi expansion

**Tied to:** `data/trading_system.md` §9.2 (draft TSLA satellite §5 + robotaxi growth thesis)  
**Status:** Removed from the active watch job on Dec 24, 2026 — do **not** sweep  
**Started / scope locked:** Dec 12, 2026 (America/New_York)  
**Cadence:** Off. Historical log kept; Tesla robotaxi is not on the reactivated watch list.

## Scope — what counts

Track **where Tesla’s autonomous robotaxi service has been released, approved, or announced to operate** — **Europe first priority**, then **any country / city worldwide**.

| Track | Detail |
|-------|--------|
| **Geography** | City + country/region (EU member states, UK, Asia, Middle East, LatAm, etc.) |
| **Approval status** | Regulatory permit, type approval, city/state ops license, pilot vs commercial, supervised vs unsupervised |
| **Launch / go-live** | Announced date, soft launch, public open |
| **Fleet** | Vehicle type (Model Y / Cybercab / other), disclosed or credible tracked counts |
| **Demand / economics** | Ridership, trips, utilization, fares, **revenue** if Tesla or credible third parties disclose |
| **Significance** | How it advances Tesla’s robotaxi / autonomy growth thesis (scale, margin, geography unlock) |

**In scope:** Unsupervised or paid robotaxi / Cybercab network launches; material regulatory green lights for **driverless** taxi ops; European (or other intl) first commercial cities.

**Related but separate (log only if material to robotaxi path):** FSD / Assisted Driving **supervised** approvals (esp. EU) — note as **enabler**, not as robotaxi launch. Do **not** equate Level-2 assisted driving with robotaxi.

**Out of scope noise:** Stock price alone, generic FSD marketing without geo/approval change, competitor Waymo news unless it directly changes Tesla’s approval timeline in the same market.

## How this watch works

1. Same weekday timer as `data/contract_watch.md`.  
2. On a **new** item not in Baseline/Log: report **location · approval status · launch/fleet/ridership-revenue if known · thesis significance**.  
3. Append dated Log row. No duplicate alerts.  
4. **Informational** — does not auto-trigger the §5 TSLA draft unless Patrick later links them.

## Sources to check (each sweep)

| Bucket | Primary |
|--------|---------|
| Tesla | ir.tesla.com · Tesla app / Robotaxi product pages · company X / press |
| US | TxDMV AV registry · CA DMV · NHTSA · city transport boards |
| Europe | RDW / national type-approval bodies · UNECE / EU AV rules · Germany / France / UK / Spain AV frameworks · Tesla Assisted Driving national rollouts (enabler only) |
| Press / trackers | Electrek · Teslarati · Reuters / Bloomberg · RobotaxiTracker (fleet/trip proxies — label as unofficial) |

## Baseline (as of Dec 12, 2026) — do not re-alert

### Operating / released (paid robotaxi network)

| Location | Status | Notes (fleet / ridership / revenue) |
|----------|--------|-------------------------------------|
| **Austin, TX (US)** | Live unsupervised robotaxi; **Cybercab** public rides from ~Sep 2026; Model Y also in network | Tesla claimed **300+ Cybercabs** serving Austin ~1 month after Cybercab public launch (Oct 2026). Community trackers later showed larger Texas Cybercab / total Tesla robotaxi counts — treat as **unofficial**. Median Austin fares ~$10–$13 (tracker). **No Tesla-disclosed robotaxi revenue line** in baseline. |
| **Dallas, Houston, Miami, Orlando, Tampa (US)** | Reported live in multi-city expansion (2026) | Confirm any **new** city beyond this list on sweeps. |
| **Fort Worth, TX (US)** | Unsupervised public Robotaxi live **2026-11-02** (~143 sq mi) — first logged on 2026-12-14 sweep | Was missing from initial baseline operating list |
| **San Antonio, TX (US)** | Unsupervised public Robotaxi live **2026-11-09** (~274 sq mi at launch) — first logged on 2026-12-14 sweep | Had been “coming soon” in baseline |
| **San Francisco Bay Area (US)** | Service present; often with **employee / safety rider** (supervised-style ops vs fully unsupervised) | Do not treat as equal to Austin unsupervised Cybercab until Tesla/regulators say otherwise. |

### Coming soon / announced (US — watch for go-live)

| Location | Status |
|----------|--------|
| Las Vegas, Jacksonville, Phoenix (US) | Cited as **coming soon** in late-2026 coverage — **not** “released” until go-live confirmed |

### Europe & rest of world — robotaxi

| Region | Robotaxi status | Related enabler |
|--------|-----------------|-----------------|
| **Europe (all cities)** | **No commercial Tesla robotaxi city announced or operating** as of Dec 16, 2026 | **Enabler (2026-12-15):** EU TCMV vote + Commission authorization → Dutch RDW says TAD (supervised L2) type approval is **valid EU-wide from Dec 15**. Still needs Official Journal publication + RDW admin amend + Tesla OTA (HW4+). **Not** driverless robotaxi/Cybercab. **Cybercab L4** still separate; small-series L4 cap (~1,500/yr) remains a constraint. |
| **App downloadability** | Robotaxi **app** available in many EU/global stores | **Rides still US-only** — app ≠ service launch |
| **Other countries** | No confirmed non-US commercial Tesla robotaxi city in baseline | Watch Asia, Middle East, LatAm, Australia, etc. |

### Regulatory overhang (do not re-alert unless status changes)

| Item | Status |
|------|--------|
| NHTSA Cybercab FMVSS / certification audit | Open/active in Sep–Oct 2026 coverage — alert only on **resolution**, new findings, or ops impact |
| Texas AV authorization | Tesla Robotaxi LLC authorized (2026) — enables TX ops without per-model TxDMV approval |

## Log (new alerts after baseline)

| Alerted (ET) | Location (city/country) | Approval / ops status | Launch date | Fleet | Ridership / revenue | Significance | Source |
|--------------|-------------------------|-----------------------|-------------|-------|---------------------|--------------|--------|
| 2026-12-14 ~9:00 (catch-up) | **Fort Worth, TX** | Public **unsupervised** Robotaxi | 2026-11-02 | Not disclosed | Not disclosed | New TX metro; ~143 sq mi unsupervised | Not a Tesla App / local press |
| 2026-12-14 ~9:00 (catch-up) | **San Antonio, TX** | Public **unsupervised** Robotaxi | 2026-11-09 | Not disclosed | Sample trip ~$16 (KSAT) | Largest launch geofence (~274 sq mi); was baseline “coming soon” | Not a Tesla App / KSAT |
| 2026-12-14 ~9:00 (catch-up) | **Miami, FL** | **Cybercab** rides opened (beyond Model Y robotaxi already live) | 2026-12-10 | Not disclosed | Not disclosed | Purpose-built Cybercab expands beyond Austin | AVwhere / @robotaxi Dec 9–10 |
| 2026-12-15 ~9:00 | **EU (all 27)** | **Enabler only** — TCMV vote **approves** Tesla Assisted Driving (supervised L2) EU-wide; **not** robotaxi / Cybercab ops | Vote 2026-12-15; Commission publish pending (est. early 2027 in some coverage) | N/A (customer cars HW4+) | N/A | Unlocks supervised ADAS across EU; **does not** authorize driverless taxi. Still no European robotaxi city | Reuters / Euronews / Electrek / BMV / Tesla |
| 2026-12-16 ~9:00 | **EU (all 27)** | **Enabler status upgrade** — RDW: Commission authorized; TAD type approval **valid EU-wide from 2026-12-15**; OJ publish + OTA still ahead | Valid from 2026-12-15 (admin/OTA pending) | N/A (HW4+) | N/A | Clearer than vote-only: EU-wide supervised TAD path open; still **not** Cybercab/robotaxi | RDW 2026-12-15 explainer |
| 2026-12-16 ~9:00 (catch-up) | **Dallas, TX** | **Cybercab** public rides (Model Y robotaxi already live) | 2026-11-19 | Not disclosed | Not disclosed | Second Cybercab city after Austin; purpose-built AV expands | InsideEVs / Teslarati / Not a Tesla App |
| 2026-12-17 ~16:00 | **California (statewide path)** | **Regulatory step** — CA DMV confirms Tesla applied for **driverless testing** permit; under review (only such app). Bay Area remains **supervised**. Still needs deployment + CPUC ride-hail permits for unsupervised paid service | App received / reviewing as of 2026-12-16 | N/A | N/A | Opens door to unsupervised CA testing; **not** commercial robotaxi approval yet | TechCrunch / CA DMV via TechCrunch |
| 2026-12-18 ~16:00 (catch-up) | **Round Rock / Pflugerville, TX** (Austin metro) | **Ops pullback** — after an unoccupied Cybercab hit a barrier on RM 620 on **2026-12-15**, local coverage says the Robotaxi app marked Round Rock and Pflugerville **service blocked** (KXAN: still blocked Thursday night). Some Austin trips on faster roads also reported restricted. Central Austin Cybercab activity continued. NHTSA aware, **no formal investigation**. Tesla has not said when service resumes. Not a new city launch | Crash 2026-12-15; pause reported from 2026-12-16 | Not disclosed | Not disclosed | First logged service suspension inside a live unsupervised metro; scale-up hit on faster roads Tesla has said it needs | Round Rock PD via CBS Austin / KXAN / TechCrunch / Electrek |
| 2026-12-18 ~16:00 | **Texas fleet + Tesla mileage counter** | No new operating city. tesla.com/robotaxi still lists the same **8** hail cities | n/a | **Unofficial** TxDMV roster mirror: **2,347** authorized (1,613 Cybercab + 734 Model Y) as of 2026-12-18 — authorization ≠ cars in rider service | Tesla site counter: **15,692,074** estimated autonomous miles (company estimate, not a revenue line) | Fleet and mileage still scaling while geography stays at the known 8 cities | tesla.com/robotaxi; TeslaNorth / Robotaxi Radar / FSD Database mirror |
| 2026-12-18 ~16:00 | **Arizona / Phoenix** | **Unconfirmed report only** — a Tesla watcher said an ADOT administrator confirmed driverless-**testing** approval. ADOT public pages checked this sweep list Tesla as an AV tester and show a Tesla Robotaxi LLC TNC permit; they do **not** post a new driverless approval. **Not** a paid robotaxi launch. Phoenix stays “coming soon” | Report dated 2026-12-17/18 | N/A | N/A | Watch item for Phoenix path; do not treat as confirmed until ADOT or Tesla confirms | Drive Tesla Canada citing @teslayoda; ADOT pages checked 2026-12-18 |

## Alert template

**Robotaxi alert — TSLA**  
- **Location:**  
- **Approval / ops status:** (approved / piloting / public unsupervised / supervised rider / blocked)  
- **Launch / effective date:**  
- **Fleet:** (type + size if known)  
- **Ridership / revenue:** (or “not disclosed”)  
- **Why it matters for Tesla growth thesis:**  
- **Source / date:**  
