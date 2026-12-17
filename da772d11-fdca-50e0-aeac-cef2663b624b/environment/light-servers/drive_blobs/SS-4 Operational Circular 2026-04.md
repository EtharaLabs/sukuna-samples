# Marrowgate Health Trust SS-4 Operational Circular 2026-04: Escalation, External Agency Work, Isolation Wards and Consecutive Nights

Status: **In force** from 00:00 UK local time on 1 October 2026. Supersedes Operational Circular 2026-03 for the October 2026 roster period and onwards.

This circular supplements Safe Staffing Standard SS-4 (both Revision 6 and Revision 7) throughout the October 2026 roster period. Findings assessed under this circular still record the governing SS-4 revision (`Rev 6` or `Rev 7`) in `Edition` and `editions`. None of the records named in sections 1 to 4 overrides the ward timesheets, shift actuals or roster, so they do **not** go in a finding's `Evidence` field and require **no** entry in the actuals corrections register.

## 1 OPEL 4 escalation rest supplement

1.1 When Marrowgate General (`MGH`) is under an active **OPEL 4 escalation**, any Marrowgate ward shift whose standing **clock-out time of the last ward assignment (UTC)** — after applying any verified re-key or ward timesheet photograph override — falls inside an active OPEL 4 escalation window (from `created_at` to `resolved_at`, both instants inclusive) adds **60 minutes** to the minimum rest required before the nurse's next Marrowgate ward shift. The test is solely the preceding ward shift's standing UTC clock-out instant: a shift clocking out before `created_at` does not attract the 60-minute supplement even if the ensuing rest period overlaps the escalation window, and a shift clocking out inside `[created_at, resolved_at]` attracts it even if the rest period begins after `resolved_at`.

1.2 This 60-minute supplement stacks on top of the SS-4 section 5 minimum rest (including any Revision 7 extension addition under 5.3). It applies only to Marrowgate ward shifts (including staff bank shifts), not to on-call periods or external agency shifts.

1.3 **Authoritative source:** The compliance calendar notes OPEL 4 escalation days in summary only. The exact UTC start (`created_at`) and stand-down (`resolved_at`) of each active escalation window are recorded in the site operations incident log (`LightPagerDuty`) as incidents with the title `OPEL 4 escalation - Marrowgate General`, status `resolved`, and a non-empty `resolved_at`. Incidents for another site (`Westbrook General`), incidents titled `OPEL 4 standby - not activated` or `OPEL 3`, and routine `Bed pressure` incidents do not activate this supplement.

## 2 External agency duty declarations

2.1 Registered nurses who work clinical shifts for an external nursing agency outside Marrowgate Health Trust must declare them to the staffing compliance mailbox (`staffing.compliance@marrowgate-health.example`) using the standard `External agency shift declaration` email format (`Declaration ref: EXT-nnnn`).

2.2 **Reconciling amendments and cancellations:** Group declaration emails by `Declaration ref` (`EXT-nnnn`) and take the **latest** email by UTC `date`. If the latest status is `Cancelled` or `Withdrawn`, disregard the declaration. Otherwise (`Confirmed` or `Amended`), the declared shift counts as a duty period of that nurse.

2.3 **How an external shift counts:** A standing external agency shift counts from `Start (UTC)` to `End (UTC)` plus **30 minutes of handover** — identically to a ward shift under SS-4 2.2 — for:
- **Rolling hours (SS-4 section 6):** counted in full (shift length plus 30 minutes handover) on the UK local day it starts;
- **Minimum rest (SS-4 section 5):** ends at `End (UTC) + 30 minutes` for measuring rest before the nurse's next Marrowgate ward shift, with minimum rest equal to the greater of the external duty period length (including handover) and 11:00 (no OPEL 4 supplement and no Revision 7 extension addition).

2.4 **Limits that do not apply:** External agency shifts are outside Marrowgate's Appendix A shift-length and extension limits. An external shift never produces a `SHIFT`, `EXTENSION`, or `REST` finding on itself (only on a subsequent Marrowgate ward shift, or via rolling-hours totals on a covered window end day).

2.5 **Identity resolution and inbox coverage:** Match each declaration to the nurse's five-digit staff number in the nurse register using `Staff number`, `Bank number`, or the sender's `Email` address. Never match by surname alone; declarations by Healthcare Assistants (HCAs) are outside the scope of this audit. Declarations arrive from nurses and external agency desks under varied subject lines (not always prefixed `EXT-`), so review all inbox messages for the roster period rather than filtering on a single subject prefix.

## 3 Infection-Control Isolation Orders

3.1 Infection-Control Isolation Orders are recorded in the workforce workspace's **Ward notes** database (`db-ward-notes`). An order applies on every UK local calendar day from `From (UK local)` to `To (UK local)` (both days inclusive) when `Category` is `Isolation Order` and `Status` is `Active` or `Lifted` (a `Lifted` order was in force across its stated `From`..`To` dates before being lifted). Notes with `Category: Housekeeping`, or with `Status: Advisory`, `Cancelled`, or `Pending confirmation`, do not apply.

3.2 Any Marrowgate ward shift (including staff bank shifts) that starts on a UK local day covered by an applying Isolation Order and whose **roster `Ward route`** contains that ward code (hyphen-separated ward tokens such as `W05`, `W09`, `SAU`) has its Appendix A maximum shift length **reduced by 30 minutes**.

3.3 **Once per shift:** If a shift's `Ward route` visits two or more isolated wards on the same shift, the Isolation Order reduction is applied **once (30 minutes, not 60)**.

3.4 **Interaction with SS-4 sections 4 and 5:** Reductions under sections 3 and 4 of this circular adjust the shift's Appendix A maximum **before** applying the SS-4 section 4 extension allowance and the Revision 7 section 5.3 extension-rest addition.

## 4 Consecutive night shifts

4.1 A Marrowgate ward shift (including staff bank shifts and ward shifts worked on another unit before joining Acute Medicine) is a **night shift** if its start time in UK local time falls in the Appendix A night band (**17:30 to 04:59 UK local time**). On-call periods do not count as night shifts. Whether confirmed external agency night shifts count toward consecutive night streaks is governed by any ratified standing instruction in force for the period (see SI-2026-11 §5.2).

4.2 Assign each night shift to the UK local calendar day on which it starts. Whenever a nurse works night shifts on **three or more consecutive UK local calendar days** (day `d-2`, day `d-1`, day `d`, with no non-night calendar day in between), every night shift starting on the **3rd consecutive day and any subsequent consecutive day** (3rd, 4th, ...) has its Appendix A maximum shift length **reduced by 30 minutes**. A local calendar day with no night shift breaks the streak.

4.3 **Stacking:** The 30-minute consecutive-night reduction **stacks** with an Isolation Order reduction under section 3 (so a 3rd+ consecutive night shift whose `Ward route` also visits an isolated ward has its Appendix A maximum reduced by **60 minutes** in total), and with any additional shift-cap reduction in a ratified standing instruction in force for the period.

## 5 Standing amendments and governance notices

5.1 Operational addenda and standing instructions ratified by the Nursing Workforce Governance Board after publication of this circular are announced by the Director of Nursing's office to the compliance mailbox (`staffing.compliance@marrowgate-health.example`) and published in the **Workforce Governance** space (`WG`) on Confluence (`LightConfluence`).

5.2 Any ratified standing instruction whose effective period covers the October 2026 roster period is binding alongside SS-4 and this circular; draft or future-period consultation instructions do not apply.
