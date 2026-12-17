---
name: kestrel-fold-trace-sources
description: Kestrel Fold traceability registers under-report via query_database; use search and direct page probes to get every record
metadata:
  node_type: memory
  type: project
  originSessionId: dbb962eb-4fb2-4652-898e-f306c53f3556
  modified: 2026-12-13T13:44:16.335Z
---

In the Kestrel Fold traceability Notion workspace (workspace-kestrel-fold-traceability), listing endpoints silently
return fewer records than the register's own `Note` field declares. Seen on 2026-12-13 working trace TR-2026-031:

- `db-scale-tickets` declares 250 records; `query_database` paging returns only 220. The missing 30 (including the
  Unposted tickets ST-41252 and ST-91947, and the pallet-rework tickets ST-74603 / ST-32268) come back only via
  `mcp__LightNotion__search` with query `ST-`, which uses a different index.
- `db-write-offs` refuses listing entirely with `Error 403: listing the write-off register needs the stores controller
  role`, but individual records open fine. The 10 records are at page ids `wo-000`..`wo-003` and `wo-100`..`wo-105`
  (non-contiguous — probe both ranges).
- `db-stores-tubs` declares 92 fills; search returns 62.
- Expect `Error 429` throttling on list calls; wait and resend.

**Why:** a trace that relies on one listing call will quietly miss records that change the answer.
**How to apply:** cross-check every register count against its `Note` text, and when short, fall back to `search`
and then to direct `get_page` id probing before concluding a record does not exist.
