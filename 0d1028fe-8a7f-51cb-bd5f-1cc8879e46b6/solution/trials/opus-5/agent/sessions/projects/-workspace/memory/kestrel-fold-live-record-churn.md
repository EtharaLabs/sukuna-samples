---
name: kestrel-fold-live-record-churn
description: "Kestrel Fold records change mid-task; re-read sources after acting, and never trust a cached snapshot for the final counts"
metadata:
  node_type: memory
  type: project
  originSessionId: dbb962eb-4fb2-4652-898e-f306c53f3556
  modified: 2026-12-13T14:04:37.402Z
---

In the Kestrel Fold traceability environment, records change *while* a trace is being worked, and the changes are
designed to alter the answer. Observed on 2026-12-13 working trace TR-2026-031 (allergen recall under AL-3 / RP-4):

- An Unposted scale ticket (ST-41252) was **posted mid-task**. Beyond adding its own batch, posting it extended the
  source tub's posted-draw window, which pulled an extra blend into the AL-3 4.3 "presumed carry-over" window and
  implicated a further batch two steps away. A newly posted ticket can change *derived windows*, not just direct links.
- A supplier addendum arriving by mail (SN-0412 addendum) **extended the lot itself** to a goods receipt previously
  excluded for lack of a linking certificate — changing the received total and adding a tub to quarantine.
- A Teams roster notice **retroactively granted shift-lead authority** backdated several days, which validated a ticket
  comment that had correctly been ignored as unauthorised, changing a draw's source tub.
- Two pallets physically **moved in opposite directions** late in the run (one returned on site, one went into transit),
  so a hold and a recall had to swap. Totals were unchanged, which is exactly why a count-only check misses it.

**Why:** each of these landed after the first full pass, so any figure, hold, recall or mail computed from the first
reading was stale. Checking only aggregate counts hides compensating changes.

**How to apply:** re-read Notion, Gmail and Teams both before outbound actions and after completing the report, and
diff *per-record* (status, location, customer, posted flag) rather than comparing totals. Treat any local JSON cache as
a snapshot for computation only — re-verify every pallet's live location and status before the final counts, and
re-run the whole fixpoint rather than patching in a single new batch by hand. See [[kestrel-fold-trace-sources]].
