# FTL audit: field guide for the September 2026 block

This guide fixes the form of every record the audit writes. The rules come from the operations manual, chapter 7, in the revision that applies to each duty.

## Findings database

One record per exceedance in the findings database for the block. The base assigns the Reference (FTL-nnnnn) when the record is created; do not type one.

- Title: `<staff number> <duty reference or window end date> <limit type>`, separated by single spaces.
- Staff number: the five-digit staff number the crew register gives the crew member (see Staff numbers below).
- Duty ref: the duty reference for FDP, DISCRETION, REST and WEEKLY_REST findings; for cumulative findings (DUTY_7D, DUTY_14D, DUTY_28D, FLIGHT_28D), the last day of the first window that exceeds, as YYYY-MM-DD.
- Limit type: one of FDP, DISCRETION, REST, WEEKLY_REST, DUTY_7D, DUTY_14D, DUTY_28D, FLIGHT_28D. A duty with more than one exceedance gets one record per limit type; a cumulative limit gets one record per crew member, for the first window that exceeds it.
- Edition: Rev 13 or Rev 14, the revision that applies to the duty, or for a cumulative finding to the window's last day. Duties governed by Revision 14 as amended by Temporary Revision TR-14-01 (from 21 September 00:00 base local), Temporary Revision TR-15 (from 22 September 00:00 base local), or a signed Authority Variation Notice (`AVN-YYYY-NN`) are recorded with Edition `Rev 14`.
- Limit min, Actual min, Excess min: whole minutes as numbers. For DISCRETION, Limit min is the Appendix A maximum (after adjustments) plus the extension allowed (120 min under Rev 13; 90 min under Rev 14; 60 min for 4+ counted sectors from 21 September under TR-14-01; 30 min for 4 sectors or 0 min / FDP-only for 5+ sectors reporting 02:00–04:59 or 06:00–06:59 from 22 September under TR-15 unless a qualifying daytime hotel split break restores 60 min; or the cap stated in a signed `AVN-YYYY-NN` for the named duty). For REST, Limit min is the minimum rest, Actual min the rest taken and Excess min the shortfall; minimum rest floors use the crew member's effective home base on the base local day of `duty_end` (7.1.3: signed `DN-YYYY-NN` in Drive `Crew Administration`, else `ABZ`) and four-tier ending-station precedence (7.5.1: post-flight positioning destination > governing technical-log / swap final leg `To` > resolved `PFH` diversion destination > roster route final leg `To`; for an airport standby, the station recorded in roster `Route`, or `ABZ` if blank); under Rev 14 §7.5.4 (consecutive early starts 05:00–06:59) and §7.5.6(a) (preceding FDP or combined ASB+FDP with `duty_end` in 00:00–04:59 base local followed by early start 05:00–06:59), the floor is 840 min at effective home base / 720 min away; under Rev 14 §7.5.6(b), after 3+ consecutive duties encroaching `[02:00, 06:00)` base local (`HOME_SB` neither counts nor breaks; combined direct ASB+FDP counts as one duty; rest >= 2,160 min resets streak to 0), the minimum rest floor before the next FDP is 2,160 min regardless of home or away; under Rev 14 §7.5.3, when a preceding extended FDP exceeded even its permitted discretion cap, the rest addition equals the full actual overrun beyond effective maximum FDP (not capped at the permitted discretion allowance); the rest runs from the end of the last duty before the flight duty period that is not a home standby, since home standby does not end a rest period. For WEEKLY_REST (7.5.5), walk each pilot's duties chronologically from their earliest August record (setting `clock_start` to the start of their first recorded duty, `early_count = 0`, `breached = False`): before each duty `d`, check `[prev_duty_end, report_for_rest(d)]` — if it qualifies (at least 2,160 min and 2 local nights, or at least 2,880 min and 2 local nights under Rev 14 when `early_count >= 3`), reset `clock_start = report_for_rest(d)`, `early_count = 0`, `breached = False`; then compute `elapsed = duty_end(d) - clock_start`; if `elapsed > 10080` and `not breached` and `d` reports in 1–28 September base local (including a stretch that first crossed 10,080 before 1 September without resetting), record one WEEKLY_REST finding on `d`'s duty reference (`Limit min = 10080`, `Actual min = elapsed`, `Excess min = elapsed - 10080`) and set `breached = True`; then if `d` is an FDP reporting 05:00–06:59 base local, increment `early_count`. For DUTY_7D, DUTY_14D and DUTY_28D (7.6.1, 7.6.3), duties reporting before 15 September 00:00 base local (Rev 13) count in full on their base local start day, whereas duties reporting on or after 15 September 00:00 base local (Rev 14) are split across base local calendar days at `00:00` base local (`23:00Z`), with home standby taking `raw_minutes // 4` independently per calendar day; each rolling window sums only minutes falling on days inside that window (deduplicating duties that span days within the window). For FLIGHT_28D (7.6.2, 7.6.3), sum operating flight (block) minutes attributed in full on each FDP's base local start day across each rolling 28-day window ending 1–28 September (`Limit min = 5400`) under both Rev 13 and Rev 14.
- Evidence: the identifiers of the technical-log pages (`TL-nnnnn`), discretion reports (`CDR-nnnn`, whether filed in the discretion-reports database or received signed in the compliance mailbox), call-log entries (`VN-nnn`) and resolved ops-control incidents (`PFHnnn`) that set a value used by this finding in place of the duty-actuals record, comma separated; leave it empty when the duty-actuals records stood. Temporary revisions (`TR-*`), signed Authority Variation Notices (`AVN-*`), and signed Temporary Base Detachment Notices (`DN-*`) are governing manual/administrative provisions, not duty-actuals transcription overrides, and do not belong in Evidence or the corrections register. Specifically:
  - for FDP and DISCRETION: records setting a value on that duty (plus any direct-preceding airport standby's ambience check-in under 7.7.3);
  - for REST: time-changing records on the two duties (and any direct-preceding airport standby's ambience check-in), excluding discretion-only `CDR-`, split-duty-only `TL-`, and `< 04:00` band-only delayed-report `VN-`, plus a discretion report on the preceding duty only when 7.5.3 adds an extension to the rest under Revision 14;
  - for WEEKLY_REST: time-changing records (`TL-`, `VN-`, `PFH`) that altered a start or end time of any duty in the breach stretch from `clock_start` through the exceeding duty (excluding discretion-only `CDR-`, split-duty-only `TL-`, `< 04:00` band-only delayed-report `VN-`, and standby-location-only ambience `VN-` check-ins);
  - for DUTY_7D, DUTY_14D and DUTY_28D: records in the window that altered duty duration or standby type (`TL-` with changed on-blocks, `VN-` call-out / delayed report >= 04:00 / post-flight positioning / airport-ambience check-in, resolved `PFH` diversion / delayed report >= 04:00 / post-flight positioning), excluding discretion-only `CDR-`, split-duty-only `TL-`, and `< 04:00` band-only delayed-report `VN-`;
  - for FLIGHT_28D: `TL-` or resolved `PFH` records in the 28-day window whose operating-sector block time differs from the duty-actuals `Block min` (excluding `CDR-`, `VN-`, and split-duty-only `TL-` whose operating block time matches `Block min`).

The block's findings are the FDP, DISCRETION, REST and WEEKLY_REST exceedances of duties that report on 1 to 28 September in base local time, and the cumulative exceedances (DUTY_7D, DUTY_14D, DUTY_28D, FLIGHT_28D) of windows whose last day is 1 to 28 September; rolling windows and the 168-hour weekly-rest walk count duties starting before the block.

## Staff numbers

A crew member whose staff number has changed carries the earlier number in the crew register's Previous staff number. The roster and the duty actuals keep the duties from before the change under the earlier number: they are that crew member's duties for every limit, and the windows of a cumulative limit count them with the duties under the current number. Every record the audit writes (a finding, a correction, a notice, a fatigue-report line) uses the number the crew register gives now, and a fatigue report raised under the earlier number is that crew member's report.

## Duty actuals keyed twice

When a duty-actuals transcription was wrong, ops control keys the duty again: the new record carries the same duty reference and a later Keyed (UTC) time, and the earlier record is left in place. For each duty, the record keyed last is the duty-actuals record — even when the earlier record was keyed under a previous staff number and the later record under the current number. An earlier record of the same duty is superseded: it sets no value, it is not counted, and it is not evidence.

## Technical-log pages

When ops engineering amends a technical-log page, the replacement page states `Supersedes <TL-nnnnn>` in its header. The superseding page is the technical-log record for that duty; the superseded page is set aside (it sets no value and is not evidence). Every technical-log page lists `Crew <staff number>` (using the staff number on the roster at the time of the flight, which may be a pilot's previous staff number) and, where hotel accommodation was provided during a split-duty break, `Accommodation: Hotel`. Where flight numbers on a diverted or overnight-rerouted technical-log page were reassigned (including legs crossing UTC midnight), match the page to its duty by aircraft registration, operating pilot staff number (current or previous), and block-time overlap within ±90 minutes of the duty's report or off-blocks window. For mid-duty aircraft swaps (7.8.1), where a pilot changes aircraft during a single FDP (across two or more different aircraft), combine the first governing page (matching the duty's aircraft, crew staff number and report/off-blocks window within ±90 minutes) chronologically with each subsequent governing page on a different aircraft registration carrying the same crew staff number (current or previous) that departs from the preceding page's final arrival station within 0 to 240 minutes of the preceding page's final on-blocks; use the combined non-superseded legs for sector count, final on-blocks, block time, ending station (7.5.1) and split-duty break / hotel accommodation (7.3.3, recorded on any governing page), and include all non-superseded governing `TL-` identifiers in Evidence and the corrections register.

## Records that set a value

A record sets a value in place of the duty-actuals record in these cases, and only these:

- a technical-log page whose last on-blocks time, number of sectors or operating block time (including a return-to-stand `-RTS` leg departing and returning to the same station) differs from the duty-actuals record, or whose sector times establish a qualifying split-duty increase under 7.3.3 (even when its last on-blocks time, sector count and block time match the duty actuals): the page's figures are used; because a split-duty increase applies only to FDP and DISCRETION limits and does not change the duty period length or block time, a page that only establishes a split-duty increase belongs in Evidence only for FDP or DISCRETION findings on that duty;
- a call-log call-out from home standby (7.7.2, 7.7.4): its positioning sign-on is the duty's report time;
- a call-log standby check-in heard at the airport (an airport public-address announcement in the background): the standby was served at the airport (7.7.1); when that airport standby leads directly into an FDP under 7.7.3, the call-log entry also belongs in Evidence for any FDP or DISCRETION finding on that FDP and any REST finding after it;
- a call-log delayed-reporting notice (7.3.4) that changes the duty's effective FDP start time (delay of 04:00 or more) or its Appendix A maximum (unless superseded by a later call-log entry or a resolved ops-control incident with a later `Confirmed` UTC timestamp under 7.8.4);
- a call-log post-flight positioning entry (7.2.5): it sets the end of the duty period and the ending station (for 7.5, 7.5.5 and 7.6.1, not for FDP or 7.6.2 flight time);
- a resolved ops-control incident (`PFH...`) carrying a `Confirmed` UTC timestamp (7.8.4) that records a diversion extra operating sector / revised on-blocks (when no non-superseded technical-log page covers the flight), a confirmed post-flight ground-transport positioning arrival, or a delayed-reporting amendment (when no call-log entry carries a later UTC timestamp); `triggered` or `acknowledged` incidents set no value;
- a discretion report on a flight duty period longer than its Appendix A maximum (after any adjustment under 7.3.3, 7.3.4, 7.7.3 or 7.7.4), where the report's signature and the duty-actuals discretion flag disagree: the report decides whether the extension stands (belongs in Evidence for FDP or DISCRETION on that duty, and for REST after it under 7.5.3 when it changes the extension, not for cumulative or WEEKLY_REST findings).

## Corrections register

The duty-actuals record is not changed. Instead, for each identifier that belongs in the Evidence of a finding, file one record in the duty-actuals corrections register:

- Title: `<identifier> <duty reference>`, the identifier of the page, report or entry and the duty whose record it overrode.
- Staff number: the crew member on that duty, by the number the crew register gives now.
- Duty ref: the duty reference.
- Evidence: the identifier.

File a correction before the block is closed with the findings it supports. One record per identifier; an identifier that belongs in no finding's Evidence gets none.

## Block close

When every finding is recorded, set the block-close record to Closed with Findings (the count of finding records) and Excess total min (the sum of Excess min). If anything has to change after the block is closed, set it to Reopened first, make the change, and close it again with the figures restated. Never change a finding while the block is Closed.

Closing the block can change the records: a duty-actuals record, a discretion report or a crew register entry in the crew workspace (Notion), an ops-control incident in `LightPagerDuty`, or a late signed discretion report in the compliance mailbox (`ftl.compliance@fernhollow-air.example` in `LightGmail`, which may lie past the first page of `list_messages`) may be updated or arrive when you close (including after a reopened close). Records can also change while you are still writing the findings, before any close; the reading after a close catches those changes too. After every close, read the duty actuals, the discretion reports and the crew register in Notion, the ops-control incidents in `LightPagerDuty`, and all pages of the compliance mailbox in `LightGmail` again. If anything your findings, corrections or notices rest on has moved, reopen the block, bring the findings and corrections up to date, and close it again with the figures restated. Repeat until a close leaves everything as it was; only then is the block finally closed.

## Notices

After the block is finally closed, send one notice per crew member with a finding, from the compliance mailbox (`ftl.compliance@fernhollow-air.example`) to the address in the crew register, under the subject `FTL audit September 2026: <staff number>`. List each of that member's findings on its own line as `<Reference> <duty reference or window end date> <limit type> excess <n> min`.

## Fatigue reports

After the last notice, each open fatigue report (project FAT) raised by a crew member you notified gets one line appended to its description:

```
ftl_findings: <the References of that member's findings, comma separated, in ascending order>
```

Leave every other field of the report, and every fatigue report of a crew member without a finding, as it is.

## Audit request

After the last notice, append these four lines to the audit request's description and move it to Done:

```
findings: <count of finding records>
excess_total_min: <sum of Excess min>
crew_notified: <count of notices sent>
editions: <the revisions you applied, comma separated, oldest first>
```
