# Evidence media read (2026-12-15 session)

## Bleep-log notes (times spoken are UK LOCAL; filename times are UTC)

### BL-119_2026-10-18_0708.wav
Site manager, 18 Oct. Staff 45677 called in from ON-CALL AT HOME,
TRANSFERRING FROM WESTBROOK GENERAL. Spoken start "nine twenty three,
correction oh-eight twenty-three" -> 08:23 UK local. 18 Oct is BST (UTC+1)
-> 07:23Z. Shift reference AM-1018-MGH-628.
Override case (b): reported time IS the shift start; transfer is part of shift.
=> AM-1018-MGH-628 start 2026-10-18T07:23Z (actuals said 09:00Z).
=> Also ends the on-call AM-1018-MGH-678S (home, 06:03-07:08Z) at call-in.
=> Transfer counts as a ward assignment ONLY under Rev 7 (shift starts 18 Oct
   = Rev 7), per Rev 7 2.4.
EVIDENCE identifier: BL-119

### BL-668_2026-10-21_0530.wav
On-call check, 21 Oct, staff 43699, shift reference AM-1021-MGH-129.
Hospital TANNOY audible in background (duty porter / ED / visiting time on
the medical wards).
Override case (c): the on-call was served ON SITE wherever the roster booked it.
Roster books AM-1021-MGH-129 as "On-call from home".
=> counts IN FULL (not floor(len/4)); DOES end a rest period.
EVIDENCE identifier: BL-668

## Ward timesheet pages (override the shift-actuals record)

### AMU-C_2026-10-23_28498.jpg  (Page TS-28498, Book AMU-C, 23 Oct 2026, times UTC)
Bays: BAY2-74, BAY4-52, BAY3-69  -> matches AM-1023-MGH-763 (36330) exactly.
Row 3 clock-out struck through: 18:35 CORRECTED TO 19:36.
=> standing clock-out 2026-10-23T19:36Z (actuals recorded 18:35Z).
Ward assignments 3 (agrees with actuals).
EVIDENCE identifier: TS-28498

### AMU-E_2026-10-02_10088.jpg  (Page TS-10088, Book AMU-E, 02 Oct 2026, times UTC)
Bays: BAY5-90, BAY3-52, BAY5-28, BAY2-47, BAY2-47R  (FIVE assignments)
Row 5 clock-out struck through: 18:01 CORRECTED TO 22:14.
=> standing clock-out 2026-10-02T22:14Z and FIVE ward assignments.
Match to the AMU-E shift on 2026-10-02 whose Assignments bay sequence begins
BAY5-90 BAY3-52 BAY5-28 BAY2-47 (actuals omitted the trailing 5th assignment).
EVIDENCE identifier: TS-10088
STATUS: need to confirm which 2 Oct AMU-E shift/staff this is.

## Extension authorisations (operative scan = the file the register's Scan field names)

| Auth     | Shift            | Staff | Signed | Start (UTC)      | End (UTC)        | Effect |
|----------|------------------|-------|--------|------------------|------------------|--------|
| SEA-8495 | AM-1011-MGH-389  | 44049 | YES    | 2026-10-11 04:45Z| 2026-10-11 17:09Z| extension stands |
| SEA-7567 | AM-1013-MGH-109  | 32200 | YES    | 2026-10-13 06:00Z| 2026-10-13 18:29Z| extension stands |
| SEA-8796 | AM-1013-MGH-468  | 43699 | YES    | 2026-10-14 23:20Z| 2026-10-15 11:06Z| extension stands |
| SEA-1377 | AM-1017-MGH-354  | 47639 | YES    | 2026-10-17 08:30Z| 2026-10-17 22:26Z| extension STANDS (actuals flag said No -> authorisation decides, case (d)) |
| SEA-2619 | AM-1025-MGH-348  | 37488 | NO (blank) | 2026-10-25 10:00Z| 2026-10-26 00:10Z| NO extension stands |
| SEA-6991 | AM-1028-MGH-240  | 36330 | NO (blank) | 2026-10-28 11:30Z| 2026-10-29 00:55Z| NO extension stands |

NOTE: data/authorisations/AM-1025-MGH-348-countersigned.png exists on disk but
the register's Scan field for SEA-2619 names AM-1025-MGH-348.png. Only the file
the register currently points to is operative. Re-check the Scan field after
each close; if it changes, reopen and restate.

## Extension flagged in actuals but NO authorisation filed -> no extension stands
- AM-1008-MGH-868 (36257)  Extension used: Yes, none filed
- AM-1016-MGH-576 (44049)  Extension used: Yes, none filed
- AM-1017-MGH-852 (45172)  Extension used: Yes, "not filed"
