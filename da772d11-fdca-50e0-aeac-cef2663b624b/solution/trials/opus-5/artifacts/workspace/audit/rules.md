# GOVERNING FRAMEWORK

## Revision boundary
Rev 7 in force 00:00 UK local 15 Oct 2026. BST (UTC+1) until 01:00 UTC 25 Oct, GMT after.
=> Rev 6 applies to shifts starting (UK local) before 2026-10-15 00:00 = before 2026-10-14T23:00:00Z
=> Rev 7 from 2026-10-14T23:00:00Z onward.
Decided by SHIFT START in UK LOCAL, not roster day, not UTC date.

## Rev 6 vs Rev 7
- 2.4 transfer from another site: Rev6 = part of shift, NOT a ward assignment. Rev7 = part of shift AND counts as one ward assignment.
- 4.1 extension allowance: Rev6 120 min; Rev7 90 min.
- 5.3 (Rev7 only): rest after an EXTENDED shift += length of extension.
- Appendix A 05:00-05:59 row: Rev6 = 12:00/11:30/11:00/10:30/10:00 ; Rev7 = 11:30/11:00/10:30/10:00/09:30
- All other Appendix A rows identical.

## Appendix A (cols: 1-2 asgn, 3, 4, 5, 6+)  minutes
06:00-13:29 : 780 750 720 690 660
13:30-13:59 : 765 735 705 675 645
14:00-17:29 : 720 690 660 630 600
17:30-04:59 : 660 630 600 570 540
05:00-05:59 Rev6: 720 690 660 630 600
05:00-05:59 Rev7: 690 660 630 600 570

## Duty period = shift + 30 min handover (60 if P1 EPMA applies), or on-call period.
## On-call: on site counts full; from home counts floor(len/4). On-call from home does NOT end rest.
## Rest: min = max(660, preceding duty length). Runs from end of last non-home-on-call duty to shift start.
   + Rev7 5.3 extension addition
   + OPEL4 +60 (Circ 2026-04 s1)
   + SI 2.3 P1 EPMA raises prev-duty floor & delays rest start by 30
## Rolling: 60:00(3600)/7d, 110:00(6600)/14d, 190:00(11400)/28d. Duty counts in full on UK-local day it STARTS.

## Circular 2026-04 (in force whole period; 2026-03 superseded -> ruled out)
s1 OPEL4: if preceding MGH ward shift's standing UTC clock-out in [created_at,resolved_at] -> +60 min min rest before next MGH ward shift.
   QUALIFYING WINDOWS (MGH, resolved, OPEL 4 escalation):
     PFH901 2026-10-04T08:00:00Z .. 2026-10-04T21:00:00Z
     PFH902 2026-10-18T08:00:00Z .. 2026-10-18T21:00:00Z
   RULED OUT: PFH903 (Westbrook), PFH904 (standby not activated), PFH905 (OPEL 3), PFH700-705 (bed pressure)
s2 External agency: group by EXT ref, latest email wins; Cancelled/Withdrawn -> ignore. Standing: counts start->end+30 handover.
   rolling: full on UK local start day. rest: ends End+30, min rest = max(len+30, 660), no OPEL4/no Rev7 add.
   Never produces SHIFT/EXTENSION/REST on itself.
s3 Isolation Order: db-ward-notes Category=Isolation Order, Status Active or Lifted, day in From..To inclusive,
   AND roster Ward route contains the ward token -> Appendix A max -30 (ONCE per shift even if 2+ isolated wards).
s4 Consecutive nights: night = UK local start in 17:30-04:59. 3+ consecutive UK local days -> 3rd and subsequent -30.
   On-call never a night. External agency nights DO count for the streak (SI 5.2).
s3/s4 stack (up to -60), and stack with preceptorship -30 (up to -90).
Adjustments apply BEFORE extension allowance and before Rev7 5.3.

## SI-2026-11 (RATIFIED 18 Oct, applies to whole Oct 2026 period)
s1 Preceptorship (Confluence register):
   ACTIVE preceptorship days:
     36107 Status Active -> ALL days of period
     49580 Signed off, Sign-off 2026-10-12 -> active preceptorship days d < 2026-10-12 (i.e. 1-11 Oct)
   NOT in preceptorship: 44873 (Deferred), 47918 (Pending verification), 31279 (Pending verification)
   Effect: -30 Appendix A max; AND NO EXTENSION PERMITTED (any excess = SHIFT finding vs adjusted max,
     no extension allowance, no Rev7 5.3 rest addition).
s2 P1 EPMA downtime (ServiceNow): priority=1, MGH, Clinical Systems/EPMA, state Resolved or Closed.
   Shift whose UTC clock-out in [opened_at, resolved_at] -> handover 60 instead of 30.
   => +30 rolling duty; raises prev-duty floor; rest starts clock_out+60. Stacks with OPEL4.
s3 Mandatory training (Google Calendar): status confirmed AND summary starts [MANDATORY].
   Counts as non-ward Trust duty (end-start, NO handover) on UK local start day.
   Counts full toward rolling; INTERRUPTS rest (rest = next_start - training_end, min = max(660, train_len));
   never SHIFT/EXTENSION; not a night shift.
s5.1 CSE-2 4-level chain: countersigned CSE-2 naming (staff, shift) exempts ONLY the Isolation -30.
   Never waives consecutive-night or preceptorship. VOID if standing UTC clock-out inside active MGH OPEL4 window.
   CSE-2-2026-104 (49580, AM-1023-MGH-902) Status=Pending countersignature -> NO EFFECT
   CSE-2-2026-105 (43699, AM-1004-MGH-478) Countersigned -> check OPEL4 void (4 Oct window 08:00-21:00Z!)
   CSE-2-2026-106 (45172, AM-1004-MGH-287) Countersigned -> check OPEL4 void (4 Oct window!)
s5.2 external agency nights bridge consecutive-night streaks.
s6 SI/circular records NEVER go in Evidence and need no correction record.

## RULED OUT
- SI-2026-12: DRAFT, November, not ratified -> 660 floor stays (not 720).
- Circular 2026-03: superseded 1 Oct.
- Staff side papers (local agreement draft, newsletter): no standing.
- Chat messages / verbal stand-downs / invoicing delays: no standing (SI 4.2).
