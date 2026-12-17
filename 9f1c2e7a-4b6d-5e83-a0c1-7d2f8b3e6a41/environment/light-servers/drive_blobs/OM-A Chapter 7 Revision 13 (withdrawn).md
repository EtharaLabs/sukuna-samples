# Fernhollow Air Operations Manual Part A, Chapter 7: Flight and Duty Time Limitations

Revision 13. Withdrawn at 00:00 base local time on 15 September 2026 and superseded by Revision 14. Retained for duties that reported before that instant.

## 7.1 Which revision applies

7.1.1 A revision applies to every duty whose report time, expressed in base local time, falls on or after the revision's effective instant. The roster day printed on a roster line does not decide the revision; nor does the date in Coordinated Universal Time.

7.1.2 Base local time for Aberdeen and Edinburgh crews is UTC plus one hour for the whole of September 2026. The operations records hold times in UTC.

7.1.3 Temporary base detachment. A crew member's permanent home base is the Base listed in the crew register (Aberdeen, `ABZ`, for E190 Aberdeen flight crew). Where a signed Detachment Notice (`DN-YYYY-NN`, signed by both the Flight Operations Director and Head of Crew Compliance and filed in the `Crew Administration` folder in Drive) detaches a crew member to another station for a stated inclusive date range in base local calendar days, that detachment station is the crew member's effective home base for any duty period whose end instant (`duty_end`: on-blocks plus 30 minutes, post-flight positioning arrival under 7.2.5, or standby end) falls on a base local calendar day within `start_day` to `end_day` inclusive. Unsigned draft detachment notices have no effect. Outside a signed detachment's inclusive date range, the crew member's effective home base is their permanent base (`ABZ`).

## 7.2 Definitions

7.2.1 A flight duty period (FDP) runs from the time a crew member reports for duty, including any positioning that precedes flying, to the on-blocks time at the end of the last sector flown.

7.2.2 A duty period is an FDP plus 30 minutes of post-flight duty, or a standby period.

7.2.3 A sector is one flight from off-blocks to on-blocks. A diversion and the return flight are two sectors.

7.2.4 Positioning immediately before a flight duty period is part of that flight duty period. It does not count as a sector.

7.2.5 Positioning immediately after a flight duty period (recorded in duty control's call log or a resolved ops-control incident) is not part of the FDP and does not change the FDP length or sector count. It is part of the duty period: the duty period ends at the arrival time of the post-flight positioning (or at on-blocks plus 30 minutes, whichever is later), with no further 30 minutes of post-flight duty added after positioning ends. The duty ends at the positioning destination (so positioning to the crew member's effective home base under 7.1.3 ends the duty at the home base for 7.5.1, and positioning to any other station ends it away from base).

## 7.3 Maximum flight duty period

7.3.1 The maximum FDP is read from Appendix A by the report time in base local time and the number of sectors.

7.3.2 An FDP longer than the Appendix A maximum (after any adjustment under 7.3.3, 7.3.4, 7.7.3 or 7.7.4) is an exceedance unless the commander extended it under 7.4.

7.3.3 Split duty. When a flight duty period contains a continuous ground break between two consecutive sectors (from one sector's on-blocks to the next sector's off-blocks) of at least 03:00 (180 minutes), subtract 30 minutes (15 minutes post-flight and 15 minutes pre-flight) to give the qualifying break. The Appendix A maximum FDP is increased by half of the qualifying break, rounded down to a whole minute, up to a maximum increase of 03:00 (180 minutes). However, if any part of the qualifying break (from 15 minutes after the earlier sector's on-blocks to 15 minutes before the next sector's off-blocks) overlaps 23:00 to 06:00 base local time, the split-duty increase does not apply unless the qualifying break is at least 06:00 (360 minutes). If a duty has more than one such break, only the longest qualifying break applies. Split duty does not change the duty period length for 7.5 or 7.6.

7.3.4 Delayed reporting. When ops control notifies a crew member of a delayed report before the original planned report time (recorded in duty control's call log): (a) if the delay from original planned report time to delayed report time is less than 04:00 (240 minutes), the FDP starts at the delayed report time, and the maximum FDP from Appendix A is read using the original planned report time; (b) if the delay is 04:00 (240 minutes) or more, the FDP starts 04:00 (240 minutes) after the original planned report time, and the maximum FDP from Appendix A is the smaller of the Appendix A maximum at the original planned report time and the Appendix A maximum at the delayed report time. In both cases, the revision in force (7.1.1) and 7.4.4 are decided by the effective FDP start time; for 7.5 (minimum rest), rest before the duty runs up to the delayed report time; for 7.6 (cumulative duty) and 7.5.1 (preceding duty length), the duty period runs from the effective FDP start time to on-blocks plus 30 minutes (or post-flight positioning arrival under 7.2.5) and counts on the base local day of that effective start time (7.6.3).

## 7.4 Commander's discretion

7.4.1 The commander may extend an FDP by up to 02:00 beyond the Appendix A maximum.

7.4.2 An extension stands only if the commander's discretion report for that duty is filed and signed by the commander. An extension without a filed, signed report is treated as no extension.

7.4.3 An FDP longer than the Appendix A maximum plus the extension allowed by 7.4.1 is a discretion exceedance, measured against that extended limit.

## 7.5 Rest

7.5.1 The minimum rest before an FDP is the length of the preceding duty period, and not less than 12:00 (720 minutes) at the effective home base (7.1.3) or 10:00 (600 minutes) away from it. A duty period ends at the effective home base if and only if its ending station equals the crew member's effective home base on the base local calendar day of `duty_end`; otherwise it ends away from base. For an FDP, the ending station is determined by strict four-tier precedence: (1) the destination station of any post-flight positioning (7.2.5); otherwise (2) the destination (`To`) of the final operating sector on the governing technical-log page (or the chronologically last governing page in a mid-duty aircraft swap under 7.8.1); otherwise (3) the final destination recorded in a resolved ops-control diversion incident (`PFH...`, 7.8.4); otherwise (4) the destination of the final sector in the roster route. For an airport standby period, the ending station is the station recorded in the roster `Route` (or the crew member's permanent base, `ABZ`, where `Route` is blank).

7.5.2 Rest runs from the end of the preceding duty period to the report time of the next FDP. Home standby does not end a rest period.

7.5.5 Recurrent extended recovery rest. The maximum time between the end of one qualifying recurrent extended recovery rest period (the start of the first duty after it, or the start of the crew member's earliest recorded August duty) and the end of a duty period before the next qualifying recurrent extended recovery rest period is 168:00 (10,080 minutes). A qualifying recurrent extended recovery rest period is a continuous rest interval between consecutive duty periods (from the end of the preceding duty period, including post-flight duties, post-flight positioning and any standby period, to the start of the next duty period, including standby, using the delayed report time where 7.3.4 applies) of at least 36:00 (2,160 minutes) that includes two local nights. A local night is a continuous 08:00 (480-minute) period falling wholly between 22:00 and 08:00 base local time. Any duty period (including home standby) breaks a recurrent extended recovery rest period.

## 7.6 Cumulative duty and flight time

7.6.1 Duty periods may not total more than 60:00 in any 7 consecutive days, 110:00 in any 14 consecutive days or 190:00 in any 28 consecutive days.

7.6.2 Flight time (block time) may not total more than 90:00 (5,400 minutes) in any 28 consecutive days. Flight time is the sum of off-blocks to on-blocks time across all operating sectors of each flight duty (including any return-to-stand leg such as `FHnnn-RTS` departing and returning to the same station where the aircraft moved off-blocks under its own power, even though a return-to-stand does not count as an additional sector for Appendix A; a diversion return flight to a different station still counts as a sector under 7.2.3). Pre-flight report time, post-flight duties, ground turnarounds, positioning (before or after flying) and standby periods do not count as flight time. Where non-superseded technical-log page(s) govern a duty (including combined pages of a mid-duty aircraft swap under 7.8.1), flight time is the sum of their operating sector block times; where a resolved ops-control incident (7.8.4) records a confirmed diversion with an extra operating sector and no technical-log page covers the duty, add that operating sector's block time; otherwise use `Block min` from the latest-keyed duty-actuals record.

7.6.3 Days are calendar days in base local time, and each duty period (and its flight time under 7.6.2) counts in full on the base local calendar day it starts.

## 7.7 Standby

7.7.1 Airport standby counts in full as duty. Home standby counts as one quarter of its length.

7.7.2 A crew member called out from home standby starts duty at the time they report, including any positioning; the home standby before the call-out still counts as one quarter.

7.7.3 When an airport standby is followed directly by an FDP (with less than the 7.5.1 minimum rest between the end of the airport standby and the FDP report time, measured to delayed report time where 7.3.4 applies and ignoring any intervening home standby under 7.5.2), no rest exceedance is raised between that airport standby and that FDP. Instead, the FDP's Appendix A maximum is reduced by the amount by which the airport standby lasted more than 04:00 (240 minutes). For 7.5.1 minimum rest before the next FDP after that combined duty, the preceding duty period runs from the start of the airport standby to on-blocks plus 30 minutes (or post-flight positioning arrival under 7.2.5).

7.7.4 When a crew member is called out from home standby (7.7.2) and the home standby immediately preceding the call-out lasted more than 06:00 (360 minutes), the FDP's Appendix A maximum is reduced by the excess over 06:00 (home standby minutes minus 360).

## 7.8 Records

7.8.1 The technical log is the record of block times, sectors flown, ending station (7.5.1) and split-duty hotel accommodation. The duty-actuals record is a transcription and yields to the technical log. Where flight numbers on a technical-log page were reassigned after a diversion or overnight rerouting (including legs crossing UTC midnight), match the page to its duty by aircraft registration, operating pilot staff number (current or previous staff number per the crew register), and block-time overlap within ±90 minutes of the duty's report or off-blocks window. Mid-duty aircraft swaps: when a crew member operates sectors on two or more different aircraft during a single FDP, each aircraft carries its own technical-log page (matching by crew staff number, current or previous per the crew register: the first page matches the duty's aircraft and report/off-blocks window within ±90 minutes, and each subsequent page on a different aircraft registration departs from the preceding page's final arrival station within 0 to 240 minutes after the preceding page's final on-blocks). Combine all non-superseded technical-log pages of the duty chronologically (setting aside any page superseded by a later page carrying `Supersedes <TL-nnnnn>`) to determine the duty's complete sector sequence, sector count, final on-blocks time, total operating block time, ending station (7.5.1), and any qualifying split-duty ground break (7.3.3, including `Accommodation: Hotel` recorded on any governing page). Whenever a combined multi-page technical log sets a value used in place of the duty-actuals record, all non-superseded governing `TL-` page identifiers belong in Evidence and in the duty-actuals corrections register.

7.8.2 Commander's discretion reports, filed in the discretion-reports database or received as a signed Commander's Discretion Report in the crew compliance mailbox (`ftl.compliance@fernhollow-air.example`), are the record of extensions. An extension stands only on a report the commander has signed; a report is read as it stands when the audit is closed. The discretion flag in the duty-actuals record is a transcription.

7.8.3 Duty control's call log is the record of call-outs, positioning (before or after flying), delayed reporting and where a standby was served.

7.8.4 Ops control's incident log (`PFH...`) records confirmed operational disruptions: diversion extra operating sectors and revised on-blocks times, confirmed post-flight ground-transport positioning arrivals, and revised delayed-reporting notices. Only incidents with status `resolved` and an explicit `Confirmed` UTC timestamp govern over the duty actuals; `triggered` or `acknowledged` (unconfirmed) incidents set no value. For flight block times and sectors, a non-superseded technical-log page (`TL-...`) governs over an ops-control incident (`PFH...`). Where multiple call-log entries (`VN-...`, logged in base local time, UTC+1), or both a call-log entry and a resolved ops-control incident (`PFH...`, confirmed in UTC), cover the same delayed report or positioning event, whichever carries the later instant in UTC governs.

7.8.5 Temporary revisions signed and listed as `In force` in the register of chapter 7 revisions amend the edition they name from their stated effective instant in base local time (where multiple temporary revisions are in force, all apply together with the later-dated revision superseding conflicting provisions from its effective instant). Draft or unapproved papers in the document library have no effect.

7.8.6 Authority precedence. Only formal Temporary Revisions listed as `In force`, signed Authority Variation Notices (`AVN-YYYY-NN`, signed by both the Flight Operations Director and Head of Crew Compliance and filed in the Operations Manual library in Drive), and signed Temporary Base Detachment Notices (`DN-YYYY-NN`, signed by both the Flight Operations Director and Head of Crew Compliance and filed in the `Crew Administration` folder in Drive under 7.1.3) modify chapter 7 limits or effective home base for the specific duty or crew member they name. Operational emails (including from the Chief Pilot or Fleet Operations), crew-chat messages, verbal blanket exemptions, and unsigned draft notices have no regulatory effect.

## Appendix A: maximum FDP (hh:mm)

| Report time (base local) | 1-2 sectors | 3 | 4 | 5 | 6 or more |
| --- | --- | --- | --- | --- | --- |
| 06:00 to 13:29 | 13:00 | 12:30 | 12:00 | 11:30 | 11:00 |
| 13:30 to 13:59 | 12:45 | 12:15 | 11:45 | 11:15 | 10:45 |
| 14:00 to 17:29 | 12:00 | 11:30 | 11:00 | 10:30 | 10:00 |
| 17:30 to 04:59 | 11:00 | 10:30 | 10:00 | 09:30 | 09:00 |
| 05:00 to 05:59 | 12:00 | 11:30 | 11:00 | 10:30 | 10:00 |

