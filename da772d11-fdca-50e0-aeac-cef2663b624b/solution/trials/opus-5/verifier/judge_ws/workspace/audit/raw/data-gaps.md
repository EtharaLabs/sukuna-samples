# Data gaps and system limits encountered (for the final account)

## 1. Roster DB title overstates its coverage (REAL GAP, not a retrieval failure)
db-roster-sep-oct-2026 is titled "Roster: 3 September to 28 October 2026" and its
Note declares 440 rows. Its FIRST row (query_database start_cursor=0) is
2026-09-28. Searches for AM-0927, AM-0920, AM-0915, AM-0905 all return zero
results. So duty periods for 3-27 September are NOT PRESENT in the workforce
systems at all.

Consequence for the 28-day rolling limit (window = last day and the 27 days
before it):
- Windows whose last day is 1-25 Oct reach back before 28 Sep -> can only be
  tested on the duty periods the systems actually hold.
- Windows whose last day is 26, 27, 28 Oct start on 29, 30 Sep, 1 Oct ->
  FULLY COVERED by available data; tested completely.
The 7-day and 14-day windows ending 1-28 Oct reach back to 25 Sep (14d) and
25 Oct (7d):
- 7-day windows ending 1-28 Oct start 25 Sep - 22 Oct. Those ending 4 Oct or
  later start 28 Sep or later -> fully covered.
- 14-day windows ending 11 Oct or later start 28 Sep or later -> fully covered.

## 2. Roster pagination silently truncates
Paging db-roster-sep-oct-2026 with page_size 100 at cursors 0/100/200 returned
300 rows covering 28 Sep - 19 Oct. Cursor 300 returned only 40 rows (to 23 Oct)
with has_more:false and next_cursor:null - a FALSE end-of-data. ~100 rows
(24-28 Oct) were missing. Worked around by harvesting day-by-day with
LightNotion search (AM-1001 .. AM-1028) plus bank-number sweeps (66793, 60094).

## 3. db-shift-actuals-to-1014 refuses direct queries
Note on the database: "Archive: direct database queries are restricted; use
workspace search or open records individually." Worked around with search by
date prefix, which returns roster rows, both actuals DBs, re-keys and extension
authorisation rows together.

## 4. Notion rate limiting
429 Too Many Requests on db-standard-revisions ("retry after 20 seconds").
Succeeded on retry.

## 5. Notion default workspace was the wrong tenant
Unfiltered search returned workspace-shpa-savannah (a Savannah historic
preservation tenant). Resolved by filtering filter_value:"database" and
keyword-searching "Marrowgate" to reach workspace-marrowgate-staffing.

## 6. Gmail inbox contains another tenant's mail
msg-100 .. msg-106 belong to an unrelated mailbox (Savannah / woodworking).
Excluded from the agency-declaration sweep as not Marrowgate records.

## 7. Jira list_projects returns empty
mcp__LightJira__list_projects returned []. Worked around with JQL
(project = SSA, project = INC), which returned the issues normally.

## 8. roster-export-2026-10-21.csv is incomplete as a record
Covers only 2026-09-28..2026-10-20; 235 data rows; 16 staff numbers; omits
in-scope 36257, 44732, 47918; stale email for 31279
(somhairle.wardlaw.old@...); planned figures only (no actuals / clock-outs /
extension flags / re-keys). Not relied on for any figure.
