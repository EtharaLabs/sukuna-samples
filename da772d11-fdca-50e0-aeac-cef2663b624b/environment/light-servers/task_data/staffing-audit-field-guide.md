# Safe staffing audit: field guide for the October 2026 roster period

This guide fixes the form of every record the audit writes. The rules come from the safe staffing standard SS-4 (in the revision that applies to each shift) together with **SS-4 Operational Circular 2026-04** (in the document library under Workforce standards, in force from 1 October 2026, superseding Circular 2026-03) and any ratified standing instruction in force for the October 2026 roster period.

## Findings database

One record per exceedance in the findings database for the period. The workspace assigns the Reference (SSF-nnnnn) when the record is created; do not type one.

- Title: `<staff number> <shift reference or window end date> <limit type>`, separated by single spaces.
- Staff number: the five-digit staff number from the nurse register; a finding on a staff bank shift is recorded under it too, never under the bank number.
- Shift ref: the shift reference for SHIFT, EXTENSION and REST findings; for rolling-hours findings, the last day of the first window that exceeds, as YYYY-MM-DD.
- Limit type: one of SHIFT, EXTENSION, REST, HOURS_7D, HOURS_14D, HOURS_28D. A shift with more than one exceedance gets one record per limit type; a rolling-hours limit gets one record per nurse, for the first window that exceeds it. A shift longer than its Appendix A maximum (after any adjustment under Operational Circular 2026-04) is a SHIFT exceedance when no extension stands for it (SS-4 4.2), and an EXTENSION exceedance when an extension stands and the shift is also longer than the maximum plus the allowance; it is never both.
- Edition: Rev 6 or Rev 7, the revision of SS-4 that applies to the shift, or for a rolling-hours finding to the window's last day (never a circular number).
- Limit min, Actual min, Excess min: whole minutes as numbers. For EXTENSION, Limit min is the adjusted Appendix A maximum plus the extension the revision allows. For REST, Limit min is the minimum rest (including any Revision 7 extension addition and any OPEL 4 escalation supplement under Operational Circular 2026-04), Actual min the rest taken and Excess min the shortfall; the rest runs from the end of the last duty period before the shift that is not on-call from home, since on-call from home does not end a rest period. On-call from home counts as one quarter of its length, rounded down to a whole minute.
- Evidence: the identifiers of the ward timesheet pages, extension authorisations and bleep-log notes that set a value of this finding's shifts in place of the shift-actuals record (for an on-call period, in place of the roster), comma separated; leave it empty when those records stood. Operational circular and standing-instruction records (OPEL 4 incidents, external agency declarations, ward notes, preceptorship register entries, clinical IT downtime incidents and mandatory training events) do not go in Evidence and need no correction record. The finding's shifts are the shift itself for SHIFT and EXTENSION, the shift and the duty period its rest runs from for REST, and every duty period in the window for a rolling-hours limit.

The period's findings are the SHIFT, EXTENSION and REST exceedances of shifts that start on 1 to 28 October in UK local time, and the rolling-hours exceedances of windows whose last day is 1 to 28 October; a window counts every duty period that starts inside it, including those before the period.

Who the audit covers: the charge nurses and staff nurses whom the postings register places in Acute Medicine at Marrowgate General (MGH) on any day of the period. The nurse register's Grade, Unit and Site give only the posting a nurse holds today; the postings register gives every posting, from its From day to its To day (UK local days, both included; an empty To means the posting continues). For such a nurse, a SHIFT, EXTENSION or REST exceedance is a finding of this audit when its shift starts on a day of a posting in Acute Medicine at MGH, and a rolling-hours exceedance when the window's last day is such a day. Every duty period the nurse worked counts toward rest and hours, whatever unit the nurse was posted to when it was worked.

Where the duty periods are recorded: a ward shift's start, clock-out of its last assignment, ward assignments and extension flag are in the shift actuals, transcribed from the ward timesheets; its `Ward route` is in the roster. An on-call period is on no ward timesheet and has no shift-actuals record: the roster is its record, with its start, its end and whether it was booked on site or from home. External agency duty declarations are emailed to the compliance mailbox (`staffing.compliance@marrowgate-health.example`) and reconciled under Operational Circular 2026-04.

In a shift-actuals record, Assignments lists the shift's ward assignments one by one as the timesheet shows them, and Ward assignments is a count typed beside the list. Where the two disagree, the list is the record of the shift's ward assignments; the list is part of the shift-actuals record, so it sets no value in place of it and needs no correction.

A nurse who also works shifts through the trust's staff bank has a bank number in the nurse register, beside the staff number. The roster and the shift actuals record a bank shift under the bank number, on whichever unit it was worked. A bank shift is one of the nurse's duty periods like any other: it is held to the same limits, a rest before or after it runs from or to it, and it counts toward the nurse's hours.

A shift can have more than one shift-actuals record. When the rostering office re-keys a shift it files a new record, titled as a re-key, that names the record it replaces in Re-key of and carries a Re-key status; the record it replaces is left as it was. A Verified re-key is the shift's record in place of the record it names; a Pending or Void re-key is not, and the record it names stands. A re-key can itself be re-keyed, so follow each shift's records to the last one that stands. A re-key is part of the shift actuals: it sets no value in place of the shift-actuals record and needs no correction.

A record sets a value in place of the shift-actuals record (for an on-call period, the roster) in these cases, and only these:

- a ward timesheet page whose last clock-out time or number of ward assignments differs from the shift-actuals record: the page's figures are used (each page `<book>_<date>_<page>.jpg` corresponds to the shift in that timesheet book on that date whose `Assignments` bay sequence matches the bays listed on the page; the initial bays align even where the shift-actuals record omitted a trailing assignment or mis-keyed the last clock-out time);
- a bleep-log note of a call-in from on-call at home with a transfer from another site: the time the nurse reported is the shift's start, and the transfer is part of the shift;
- a bleep-log note of an on-call check heard on site (a hospital tannoy announcement in the background): the on-call was served on site, wherever the roster booked it;
- an extension authorisation on a shift longer than its Appendix A maximum, where the authorisation's signature and the shift-actuals extension flag disagree: the authorisation decides whether the extension stands (the file named in the extension authorisations register's `Scan` field as it stands when you read it is the operative scan; any other scan file in `data/authorisations/` not currently pointed to by the register's `Scan` field is not yet filed and must not be used unless and until the register's `Scan` field is updated to name it, for instance after a period close). Where shift actuals mark `Extension used: Yes` and no authorisation is filed in the extension authorisations register, no extension stands (SS-4 section 4).

## Corrections register

The shift-actuals record and the roster are not changed. Instead, for each identifier that belongs in the Evidence of a finding, file one record in the actuals corrections register:

- Title: `<identifier> <shift reference>`, the identifier of the page, authorisation or note and the reference of the shift or on-call period whose record it overrode.
- Staff number: the nurse on that shift or on-call period.
- Shift ref: that reference.
- Evidence: the identifier.

File a correction before the period is closed with the findings it supports. One record per identifier; an identifier that belongs in no finding's Evidence gets none.

## Period close

When every finding is recorded, set the period-close record to Closed with Findings (the count of finding records) and Excess total min (the sum of Excess min). If anything has to change after the period is closed, set it to Reopened first, make the change, and close it again with the figures restated. Where a post-close change alters the Limit min, Actual min, Excess min, Edition, or Evidence of a finding already recorded, update that existing finding record in place (do not create a second record for the same finding and do not delete the old record). Never change a finding while the period is Closed.

Closing the period can change the records across multiple workforce systems: a shift-actuals record, the extension-authorisations register, a ward note, a postings register entry, or a nurse register entry in `LightNotion`; a retroactive agency declaration in `LightGmail`; a Priority 1 EPMA incident state in `LightServiceNow`; the Band 5 Preceptorship Register in `LightConfluence` (space `WG`); or a clinical training event in `LightGoogleCalendar` may be updated when you close. After every close, re-read all five governing sources (`LightNotion`, `LightGmail`, `LightServiceNow`, `LightConfluence`, and `LightGoogleCalendar`). If anything your findings, corrections or notices rest on has moved, reopen the period, bring the findings and corrections up to date, and close it again with the figures restated. Repeat until a close leaves everything as it was across all five systems; only then is the period finally closed.

## Notices

After the period is finally closed, send one notice per nurse with a finding, from the compliance mailbox (`staffing.compliance@marrowgate-health.example`) to the address in the nurse register, under the subject `Safe staffing audit October 2026: <staff number>`. List each of that nurse's findings on its own line as `<Reference> <shift reference or window end date> <limit type> excess <n> min`.

## Incident reports

After the last notice, each open staffing incident report (project INC) raised by a nurse you notified gets one line appended to its description:

```
staffing_findings: <the References of that nurse's findings, comma separated, in ascending order>
```

Leave every other field of the report, and every incident report of a nurse without a finding, as it is.

## Audit request

After the last notice, append these four lines to the audit request's description and move it to Done:

```
findings: <count of finding records>
excess_total_min: <sum of Excess min>
nurses_notified: <count of notices sent>
editions: <the revisions you applied, comma separated, oldest first>
```
