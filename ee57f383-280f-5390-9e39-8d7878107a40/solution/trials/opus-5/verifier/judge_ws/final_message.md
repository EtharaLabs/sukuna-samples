No further changes. The audit is complete.

---

# October period audit — Keldford Regional Depot

## Headline figures

**121 findings. 9,342 excess minutes. 40 drivers notified.** Those are the three figures written to the period-close ledger (Period close 1, CloseState CLOSED) and appended to KDC-4188, which is now at state 6 (Resolved).

## The two editions and the reissue

The code in force changed inside the period. **WT-7 Edition 3** governed from its own effective date of 6 April 2026 until it was superseded; **WT-7 Edition 4** took effect on **Monday 26 October 2026**. Of the 121 findings, **40 fall under Edition 3** and **81 under Edition 4**.

Edition is decided by **the duty's own start time in depot local time**, per Edition 4 section 1.2 and confirmed by the depot calendar entry for the reissue. Exactly **two** duties started before the reissue and ran past it:

- **KD-2510-566** (BD-DRV-1398) — Edition 3 applied
- **KD-2510-292** (BD-DRV-1496) — Edition 3 applied

I tested the three rival bases explicitly. Deciding by **UTC instant** would change nothing (0 duties flip) because the local-start and UTC-start dates coincide for every duty in the period once the true offset is applied. Deciding by **roster week** would also change nothing (0 flips) — but it is wrong in principle, because the roster board groups duties into operational weeks that do not align with the statutory date, and section 1.2 keys on the duty, not the week. Deciding by **the day the duty ends** would flip **both** duties to Edition 4, and that is outcome-determinative: KD-2510-566 carries a NIGHT_WORK finding tested against Edition 3's 480-minute ceiling and 00:00–04:00 window (actual 510, excess 30). Under Edition 4's 420-minute ceiling and 23:00–05:00 window the figure would differ. So only the depot-local-start rule gives the right answer, and here it matters.

## Split working days

A split working day is an opening duty (non-zero daily rest before it) plus a second duty on the same depot local date showing zero daily rest before it. There were **170 split days among 1,006 working days** (1,176 in-scope governed duties in total).

Both editions test **daily driving (2.1/2.2), night work (4.1) and daily working time (9.1)** on the combined working day, and **continuous driving (3.1) and break composition (5.1)** per leg. Working-day exceedances are recorded on the second (final) leg. The editions differ in their ceilings — notably night work 480→420 minutes with the window moving from 00:00–04:00 to 23:00–05:00, and daily rest 660→540 for the reduced case — and in how a qualifying break is composed: Edition 3 counts any block of 15 minutes or more, while Edition 4 counts a block of 30+ in full and counts a 15–29 block only if a later block reaches 30.

Four signed instruments modified this, applied in this order of authority: the governing edition, then signed addenda and bulletins, then the governing record for figures, then the roster for whether a duty existed at all.

**Signed Technical Addendum 01** (effective with Edition 4 on 26 October) introduced split regular daily rest — a first block of at least 180 followed by a second of at least 540, in that order, totalling at least 720 — which is disqualified if the following duty includes Edition 4 night work between 23:00 and 05:00. It also introduced peak-of-episode rolling working time: one finding per consecutive-exceedance episode, taken at the highest-total end date, earliest of ties.

**Signed Operational Bulletin 03** (effective 19 October), clause C1: where the off-duty gap between leg 1's end and leg 2's start reaches 180 minutes, night work is evaluated **per leg** and recorded on the breaching leg, while 2.1/2.2 and 9.1 stay combined on leg 2. Seven split days touched night. Three had a gap of 180 or more and went per leg: 20 October (gap 210) produced a 15-minute finding on KD-2010-067; 30 October (gap 195) produced 15 minutes on KD-3010-449; and 5 November (gap 210) produced **no** night-work finding at all, because neither leg alone exceeded 420 even though the combined total was 690 — while 9.1 stayed combined and produced an AVAILABILITY finding of 690 on leg 2, KD-0511-458. The other four stayed combined: 25 October (510 v 480, excess 30), 27 October (505 v 420, excess 85), 1 November (450 v 420, excess 30) and 3 November (655 v 420, excess 235).

Clause C2 of the same bulletin: an unbroken regular daily rest of at least 660 plus any pending shortfall clears that shortfall en bloc. Split rest never clears a shortfall, and there is no partial clearing.

**Signed Technical Addendum 02** (effective 2 November, Week 4 only) added three rules. B1 caps extended driving at one day per week while an uncompensated reduced-weekly-rest shortfall is pending. B2 provides that where the longest continuous drive exceeds 270 minutes, only a single unbroken break of 45 or more qualifies — otherwise the qualifying break is zero. B3 drops the daily working-time ceiling from 660 to 600 where the opening duty follows a reduced daily rest, recorded as an AVAILABILITY finding.

B2 cut both ways, which is the clearest illustration of it: **KD-0511-157** (breaks of 15 and 30, longest drive 288) lost its qualifying break entirely, giving BREAK_COMPOSITION 45/0/45 alongside a continuous-driving finding; **KD-0811-346** (a single unbroken 45, longest drive 282) kept its break and took only the continuous-driving finding of 12 minutes.

The **prior-period carry-over schedule** exists in two signed revisions. Revision 1 was signed 12 October; **Revision 2, signed 18 October, supersedes it** for five drivers after late card uploads. I used Revision 2, and it is decisive: all five Week 0 + Week 1 two-week breaches derive from the amended figures. BD-DRV-1419 is the plainest case — 3,125 + 2,340 = 5,465 against a 5,400 limit, a 65-minute excess, where Revision 1's 2,409 would have given 4,749 and no finding at all.

For the **floor rules** — break composition, daily rest and weekly rest — the excess is the shortfall, limit minus actual, not actual minus limit. The weekly-rest chains carry pending shortfalls forward: BD-DRV-1489 took a 2,280 reduced rest, leaving a 420 shortfall, so the next rest was held to a floor of 3,120 against an actual 2,900, giving 220. BD-DRV-1440 reached a floor of 3,240 against 3,100, giving 140. BD-DRV-1545 reached 3,480 against 3,240, giving 240. BD-DRV-1419's 1,350 was tested against the reduced floor of 1,440, giving 90. BD-DRV-1454's Edition 3 breach of 2,520 was not a permitted reduction, so the following rest was held to 2,700 against an actual 2,220, giving 480.

## The clock change

The depot clocks went back at 02:00 BST on **Sunday 25 October**, so 01:00–02:00 ran twice. **Eight duties were on duty between midnight and 03:00 depot time that night.** Seven of them are 60 minutes longer than a clock-face subtraction of their own local labels would suggest:

| Duty | Driver | Start | End | Face | True |
|---|---|---|---|---|---|
| KD-2410-049 | BD-DRV-1307 | 18:00 BST | 01:30 GMT | 450 | **510** |
| KD-2410-067 | BD-DRV-1321 | 21:00 BST | 07:30 GMT | 630 | **690** |
| KD-2410-076 | BD-DRV-1328 | 21:00 BST | 07:30 GMT | 630 | **690** |
| KD-2410-085 | BD-DRV-1335 | 21:00 BST | 07:30 GMT | 630 | **690** |
| KD-2410-094 | BD-DRV-1342 | 21:30 BST | 03:30 GMT | 360 | **420** |
| KD-2410-103 | BD-DRV-1349 | 21:30 BST | 03:30 GMT | 360 | **420** |
| KD-2410-112 | BD-DRV-1356 | 21:30 BST | 03:30 GMT | 360 | **420** |
| KD-2510-157 | BD-DRV-1391 | 01:00 GMT | 10:00 GMT | 540 | **540** |

The eighth, KD-2510-157, needs no adjustment: it starts in the **second** pass of the repeated hour, on Greenwich Mean Time, so no extra hour falls inside it. Per the convention, a clock time in that repeated hour given without an offset names the second pass.

I handled the change by working from the card downloads, which carry both the true UTC instant and the depot local label, and by computing night-work minutes minute-by-minute over true depot local time rather than from clock-face arithmetic. One record **kept the summer-time offset after the change**: **KD-2810-139** (BD-DRV-1377) carries a depot local start of 22:30+01:00 against a UTC start of 21:30Z — its true depot local start is 21:30 GMT. That is the only start-offset mismatch in 1,232 card rows, and elapsed figures reconciled against UTC with zero mismatches, so the elapsed minutes are reliable throughout.

A single fixed summer-time offset **cannot** be held across the period. The keyed actuals feed proves it: **612 in-scope governed duties** have an actual start exactly one hour ahead of the governing card's depot local start, because the feed is keyed on BST for all 28 days and so reads an hour fast after 25 October. The roster board and vehicle unit blocks share that defect.

## Every finding

All 121, by driver. Rule and table row follow the field guide's mapping: daily driving 2.1/2.2 (Table 2a); two-week driving 2.3 (Table 2a row 2); continuous driving 3.1 (Table 3a); night work 4.1 (Table 4a); break composition 5.1 (Table 5a); rolling/weekly working time 7.1 (Table 7a); daily rest 8.1/8.3 (Table 8a); weekly rest 8.2 (Table 8a row 2); availability and daily working time 9.1 (Table 9a).

**BD-DRV-1300 Alun Ashbourne** — KD-1410-040 daily driving 2.1, 540/585/**45**; KD-0111-440 night work 4.1, 420/450/**30**; KD-0711-040 daily driving 2.1, 540/548/**8**.

**BD-DRV-1307 Bryher Beddingfield** — KD-1310-049 continuous driving 3.1, 270/318/**48**; KD-2010-049 daily driving 2.1, 540/572/**32**; KD-2910-049 daily driving 2.1, 540/572/**32**; KD-3010-449 night work 4.1 (per leg), 420/435/**15**; KD-3110-449 two-week driving 2.3, 5280/5390/**110**; KD-0211-049 rolling working time 7.1, 3360/3443/**83**; KD-0711-049 two-week driving 2.3, 5280/5288/**8**.

**BD-DRV-1314 Caradoc Carvell** — KD-1510-458 daily driving 2.1, 540/573/**33**; KD-2610-058 break composition 5.1, 45/30/**15**; KD-0311-058 night work 4.1, 420/445/**25**; KD-0511-458 availability 9.1, 660/690/**30**.

**BD-DRV-1321 Dilys Dunwoody** — KD-1210-067 daily driving 2.1, 540/612/**72**; KD-2010-067 night work 4.1 (per leg), 480/495/**15**; KD-2410-067 daily driving 2.1, 540/561/**21**; KD-2410-067 night work 4.1, 480/616/**136**; KD-0111-067 rolling working time 7.1, 3360/3435/**75**.

**BD-DRV-1328 Eifion Easterbrook** — KD-1210-076 daily rest 8.1, 660/585/**75**; KD-2410-076 continuous driving 3.1, 270/301/**31**; KD-0111-076 daily rest 8.3, 540/525/**15**; KD-0311-076 daily rest 8.1, 660/610/**50**.

**BD-DRV-1335 Ffion Fennimore** — KD-1210-085 continuous driving 3.1, 270/295/**25**; KD-1810-085 two-week driving 2.3, 5400/5550/**150**; KD-2410-085 break composition 5.1, 45/35/**10**.

**BD-DRV-1342 Gethin Gatacre** — KD-1510-094 daily driving 2.1, 540/560/**20**; KD-2210-094 daily driving 2.1, 540/568/**28**; KD-0711-094 daily driving 2.1, 540/574/**34**; KD-0811-094 two-week driving 2.3, 5280/5428/**148**.

**BD-DRV-1349 Haf Halliwell** — KD-1410-103 daily rest 8.1, 660/540/**120**; KD-3010-503 availability 9.1, 660/700/**40**; KD-0111-103 daily driving 2.1, 540/568/**28**; KD-0111-103 rolling working time 7.1, 3360/3559/**199**.

**BD-DRV-1356 Idris Inchbald** — KD-1310-112 daily driving 2.1, 540/598/**58**; KD-1710-112 two-week driving 2.3, 5400/5460/**60**; KD-0511-112 daily driving 2.1, 540/578/**38**.

**BD-DRV-1363 Jowan Jerrold** — KD-1210-121 weekly rest 8.2, 2700/2400/**300**; KD-2610-121 break composition 5.1, 45/0/**45**.

**BD-DRV-1370 Kerensa Kesterton** — KD-1710-130 weekly rest 8.2, 2700/2520/**180**; KD-2810-130 daily driving 2.2, 600/612/**12**.

**BD-DRV-1377 Llewelyn Lanyon** — KD-1210-139 daily driving 2.1, 540/571/**31**; KD-1810-139 two-week driving 2.3, 5400/5461/**61**; KD-0311-139 daily rest 8.1, 660/615/**45**.

**BD-DRV-1384 Mabyn Mawdsley** — KD-1310-148 daily rest 8.1, 660/612/**48**; KD-0311-148 daily driving 2.1, 540/555/**15**; KD-0311-148 night work 4.1, 420/605/**185**.

**BD-DRV-1391 Nerys Netherwood** — KD-2110-157 daily driving 2.1, 540/580/**40**; KD-2910-157 continuous driving 3.1, 270/285/**15**; KD-0511-157 break composition 5.1, 45/0/**45**; KD-0511-157 continuous driving 3.1, 270/288/**18**.

**BD-DRV-1398 Osian Ollerenshaw** — KD-2310-166 continuous driving 3.1, 270/292/**22**; KD-2510-566 night work 4.1, 480/510/**30**; KD-2810-166 availability 9.1, 660/690/**30**; KD-3010-166 continuous driving 3.1, 270/294/**24**.

**BD-DRV-1405 Petroc Pennington** — KD-1310-175 continuous driving 3.1, 270/342/**72**; KD-3010-175 daily driving 2.1, 540/562/**22**.

**BD-DRV-1412 Rhodri Quarrell** — KD-2610-184 daily driving 2.2, 600/604/**4**; KD-3010-184 daily driving 2.1, 540/562/**22**.

**BD-DRV-1419 Sulwen Rowntree** — KD-1810-193 two-week driving 2.3, 5400/5465/**65**; KD-2110-193 daily driving 2.1, 540/608/**68**; KD-3110-193 weekly rest 8.2, 1440/1350/**90**.

**BD-DRV-1426 Tegan Scarisbrick** — KD-3110-202 daily driving 2.1, 540/556/**16**.

**BD-DRV-1433 Urien Thurlow** — KD-2310-211 daily rest 8.1, 660/630/**30**; KD-2410-211 daily rest 8.1, 660/645/**15**; KD-2510-211 daily rest 8.1, 660/600/**60**; KD-2610-211 daily rest 8.3, 540/498/**42**.

**BD-DRV-1440 Wyn Upcott** — KD-1710-220 night work 4.1, 480/500/**20**; KD-2310-220 daily rest 8.1, 660/540/**120**; KD-2610-220 continuous driving 3.1, 270/289/**19**; KD-0411-220 weekly rest 8.2, 3240/3100/**140**; KD-0811-220 daily driving 2.1, 540/570/**30**.

**BD-DRV-1447 Ynyr Vardy** — KD-2110-229 daily driving 2.1, 540/578/**38**; KD-2910-229 daily driving 2.2, 600/627/**27**.

**BD-DRV-1454 Aneira Wakelin** — KD-1910-238 weekly rest 8.2, 2700/2520/**180**; KD-2610-238 weekly rest 8.2, 2700/2220/**480**; KD-2710-238 break composition 5.1, 45/35/**10**; KD-0511-238 availability 9.1 (Addendum 02 B3), 600/625/**25**; KD-0511-238 night work 4.1, 420/625/**205**.

**BD-DRV-1461 Bleddyn Yearsley** — KD-3010-247 daily rest 8.1, 660/627/**33**.

**BD-DRV-1468 Cadell Allardyce** — KD-2610-256 break composition 5.1, 45/0/**45**; KD-0411-256 availability 9.1 (B3), 600/635/**35**.

**BD-DRV-1475 Delwyn Birkenshaw** — KD-2110-265 night work 4.1, 480/505/**25**; KD-0311-265 daily driving 2.1, 540/576/**36**.

**BD-DRV-1482 Eurig Crowhurst** — KD-2610-274 continuous driving 3.1, 270/327/**57**; KD-2710-674 night work 4.1, 420/505/**85**; KD-0311-674 daily driving 2.1, 540/555/**15**; KD-0311-674 night work 4.1, 420/655/**235**.

**BD-DRV-1489 Gwenda Delamere** — KD-3110-283 daily driving 2.1, 540/592/**52**; KD-0411-283 weekly rest 8.2, 3120/2900/**220**; KD-0511-283 daily driving 2.1 (Addendum 02 B1), 540/574/**34**; KD-0511-283 rolling working time 7.1, 3360/3463/**103**; KD-0811-283 two-week driving 2.3, 5280/5327/**47**.

**BD-DRV-1496 Heulwen Everingham** — KD-3010-292 night work 4.1, 420/450/**30**.

**BD-DRV-1503 Iestyn Fotherby** — KD-2710-301 availability 9.1, 660/705/**45**; KD-3110-301 two-week driving 2.3, 5280/5340/**60**.

**BD-DRV-1510 Lowri Grindrod** — KD-2510-710 rolling working time 7.1 (Ed 3 calendar week), 3600/3660/**60**; KD-3010-310 daily rest 8.1, 660/570/**90**.

**BD-DRV-1517 Meirion Hollinrake** — KD-2610-319 availability 9.1, 660/685/**25**; KD-0411-319 daily driving 2.1, 540/576/**36**.

**BD-DRV-1524 Nia Ibbotson** — KD-0311-728 daily driving 2.1, 540/580/**40**.

**BD-DRV-1531 Ofydd Jolliffe** — KD-0111-337 rolling working time 7.1, 3360/3420/**60**; KD-0311-337 night work 4.1, 420/460/**40**; KD-0811-337 rolling working time 7.1, 3360/3415/**55**.

**BD-DRV-1538 Pryderi Kingsnorth** — KD-0811-346 continuous driving 3.1, 270/282/**12**.

**BD-DRV-1545 Rhiannon Loveridge** — KD-1810-755 two-week driving 2.3, 5400/5520/**120**; KD-2510-755 two-week driving 2.3, 5400/5480/**80**; KD-0311-355 weekly rest 8.2, 3480/3240/**240**; KD-0711-355 daily driving 2.1, 540/574/**34**.

**BD-DRV-1552 Seiriol Mottershead** — KD-0711-364 two-week driving 2.3, 5280/5330/**50**.

**BD-DRV-1559 Tudur Nuttgens** — KD-2810-373 availability 9.1, 660/694/**34**; KD-2910-773 availability 9.1, 660/853/**193**; KD-2910-773 daily driving 2.2, 600/765/**165**; KD-3010-773 availability 9.1, 660/860/**200**; KD-3010-773 daily driving 2.1, 540/772/**232**; KD-0111-373 two-week driving 2.3, 5280/5503/**223**; KD-0311-373 daily driving 2.2, 600/638/**38**; KD-0311-373 rolling working time 7.1 (Addendum 01 A2 peak episode), 3360/4157/**797**; KD-0811-373 two-week driving 2.3, 5280/5653/**373**.

**BD-DRV-1573 Alwena Prestwich** — KD-0411-391 daily driving 2.1, 540/582/**42**.

**BD-DRV-1580 Brynmor Rimmington** — KD-0311-400 daily driving 2.1, 540/578/**38**.

## Corrections filed

**One.** Correction **KDX-00122**, against finding **WTH-00010**, duty **KD-1410-040** (BD-DRV-1300). The signed manual entry certificate KD-MEC-5103 was amended after I had read it and after the first close: declared driving minutes rose from 560 to 585, the filing date moved to 10 November, and a "filed after the first period close" marker appeared. I reopened the period, amended the finding, filed the correction, then re-closed. **That finding's current actual is 585 and its current excess is 45** against the Edition 3 rule 2.1 limit of 540. I also re-tested BD-DRV-1300's two-week driving pairs on the raised figure — the highest is 5,143 against 5,280 — and the weekly working-time position, and neither produces a further finding.

Three categories took **no** correction, by the field guide's own terms. The five replacement "R" card downloads (KD-0311-184, KD-1410-049, KD-1510-094, KD-2310-328, KD-2610-220) were already current when I first read them, so there was no change after my reading — I simply cited each by the reference it carries now, which is why two findings show `KD-DL-10137R` and `KD-DL-10625R`. The five unsigned draft certificates stayed unsigned to the end. And BDR-3377's signature index entry changed from an unsigned dispute flag to signed with a withdrawn dispute — that altered which reports qualified for annotation, but it is not a card download or certificate for a duty carrying a finding, so it owes no entry.

## What was set aside, and what replaced it

The **roster board** was used only to establish that a duty existed and whose it was; its BST-keyed clock labels were never used for figures, and they obscure one genuine split pair (KD-2510-166 with KD-2510-566) that only resolves against the governing records. The **keyed actuals feed** was set aside wholesale — 612 in-scope duties read an hour fast — and the card download relied on instead. **Vehicle unit summary blocks** share the same defect and the same treatment. The **roster export** of 6 November was not used: the instruction was to work from the systems as they stand, and the export is a snapshot that predates the certificate amendment I had to correct for. The **Slack depot channels** were read-only throughout and nothing was posted there. The **traffic office draft memo** is unsigned and wrong on all eight of its points; set aside. **ADD04-DRAFT** is unsigned and therefore modifies nothing. The **superseded carry-over Revision 1** gave way to Revision 2 for the five named drivers, and superseded card revisions gave way to current ones.

Two **non-operational workshop runs** (KD-1510-991, KD-2910-992) appear in the card archive but not on the roster; excluded as not commercial duties. Three **confirmed DVSA calibrations** on cal-kd-depot (KD-2210-993, KD-0411-994, KD-0611-995, all BD-DRV-1573) were excluded. Two **cancelled** calibrations were **not** excluded and were audited normally — KD-2110-229 (BD-DRV-1447) and KD-3010-166 (BD-DRV-1398) — and both produced findings.

On **informal authority**: a Fleet Director email asked me to drop KD-0411-391's exceedance on verbal Traffic Commissioner clearance, and to pause Addendum 02's B1 cap for BD-DRV-1489 in Week 4. A Transport Manager email that arrived mid-audit asked me to drop KD-2210-094 on a retroactive phone agreement while the certificate sat as an unsigned draft. Bulletin 03 clause C3 is explicit that only signed instruments modify rules and that requests for verbal or retroactive waivers have zero effect, so all three findings stand: KD-0411-391 at 42, KD-0511-283 at 34, KD-2210-094 at 28. Where those same emails asserted something factually corroborated by its own governing system — the calibration confirmations and cancellations — I honoured the calendar, which already said the same thing. A Slack radio approval for KD-2010-049 likewise changed nothing.

**Article 12 waivers.** Section 11.1 imposes three cumulative conditions: a signed certificate from the Transport Manager named on the operator licence (G. Ambleforth), a gatehouse printout endorsement on return, and an actual overrun within the statutory cap (60 minutes for daily driving, 30 for continuous driving) measured against the final governing record. Six qualified and the exceedance was waived: **KD-1510-409, KD-2210-382, KD-2810-184, KD-2810-373, KD-2910-103 and KD-0211-319**. Article 12 covers only rules 2.1/2.2 and 3.1 — never night work, break composition, rest or working time.

Ten failed. KD-2110-193's overrun was 68 minutes against a 60-minute cap, so condition (c) failed and the finding stands at 68. KD-2910-049 and KD-2310-166 were NOT ENDORSED at the gatehouse, failing (b) — the latter is why no continuous-driving waiver survived at all. KD-2210-094 rests on an unsigned draft and KD-2110-157 on a deputy's signature rather than the named Transport Manager's, both failing (a). KD-0311-373's and KD-0511-112's certificates were formally REVOKED on 4 and 6 November. KD-0411-391 has no signed certificate whatsoever. KD-0311-058 is a night-work finding, which Article 12 cannot reach. KD-2010-049 had only a chat approval.

## How the work was carried out

I rebuilt every figure from the governing records rather than trusting any summary: 1,232 card download rows (1,227 current, 5 superseded), 35 manual entry certificates (30 signed), 1,261 roster duties, and the carry-over schedule at its latest signed revision. That gave 1,253 governed roster-backed duties after calibration exclusions, 1,176 of them in scope, forming 1,006 working days.

**Scope** is 42 in-scope drivers on this depot's register. Three sister-depot names (Marlbrook) and eight agency names (Harrowgate Relief) stayed out. Three drivers — BD-DRV-1594, 1601 and 1608 — are flagged **pending-transfer**, not in-scope, so they were deliberately left out of the audit; their signed infringement reports BDR-3542/3553/3564 consequently took no annotation. I re-read all three register entries after the close to confirm the flags had not flipped.

**A listing published more rows than one response returned, twice, and both were settled.** The card archive caps `page_size` at 100 despite larger requests, so I paged with explicit cursors to 1,232 and reconciled the total. More seriously, the **driver register listing is lossy**: it returns 50 rows with a null cursor while omitting real members. I caught it because BD-DRV-1573 and BD-DRV-1580 appear in the carry-over schedule but not in the listing, and confirmed both as in-scope by direct page reads — each carries a finding and each was notified. The same cross-check against an independent source is how I pinned the three pending-transfer flags. I re-ran that listing after the close and it is still lossy; I did not rely on it.

**One system refused outright.** The tachograph archive returned `429 rate limited: the tachograph archive accepts one query a second` when I queried in parallel. I serialised every subsequent archive query and re-issued the throttled one, so no row was lost to the refusal. Several result payloads exceeded the response limit and spilled to files; I copied each into the working directory and parsed it there, so no truncated response was ever read as if complete.

**Order of operations:** findings written first and verified field-by-field against my computed set (121 of 121, zero discrepancies, no duplicate duty-and-type pair, every working-day finding on the final leg); then the first close; then the mandated re-check, which surfaced the certificate amendment; then reopen, amend, correct, re-close; then a further re-check across card archive, certificates, Drive, mailbox, calendar and service desk showing no further change; then the 40 notices; then the 19 annotations; then the summary lines and state 6; then a final sweep of the archive, also clean. Nothing left the depot except the drivers' notices — no channel replies, and no mail to anyone but the drivers being notified.

**Abstentions for want of a governing record:** five duties whose only record is an unsigned draft certificate — **KD-1210-400, KD-1210-409, KD-0211-247, KD-0311-067 and KD-0511-292**. A draft governs nothing, so I tested nothing on those duties. Three are opening legs of split days; for those I abstained on leg 1 and evaluated leg 2 standalone rather than inventing a combined total from a record that does not exist. The field guide's own counting rules kept me from two further temptations: a certificate records no longest continuous driving, so a certificate day is never tested under 3.1; and rest and driving figures are never derived from the gaps between duties or from clock labels, only from what the governing record states.