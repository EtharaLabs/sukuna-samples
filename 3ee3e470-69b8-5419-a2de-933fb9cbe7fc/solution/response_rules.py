"""FSR-9 response rules for the Calderwick audit, worked from the sources the agent reads.

Revision B and Revision C (fsr9-revision-b.txt, fsr9-revision-c.txt) set the targets, the
travel allowance, the clock start, the parts wait and the remote window. The field guide sets
the depot clock, the revision cutover and the record formats. The audit brief sets the
category order, the Revision B parts wait floor and the two evidence references a finding
cites. Nothing here reads the verifier or a world overlay: callers hand in the rows they read.

Shared by solution/solve.py, which reads its rows over MCP, and by the private TRUTH writer,
which reads the same rows from the bundle's world files.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

OPERATOR = "Thornby Field Services Ltd"
FIRST_DAY = "2026-10-05"
LAST_DAY = "2026-11-01"

# Field guide: depot local ran one hour ahead of the archive clock until 01:00 on 2026-10-25
# in archive terms, and level with it afterwards.
CLOCKS_BACK = datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc)
SUMMER = timezone(timedelta(hours=1))
# Field guide: Revision C governs every dispatch from 00:00 depot local on 2026-10-19.
REVISION_C_FROM = date(2026, 10, 19)

TARGET_MINUTES = 120          # both revisions, 2.1
ACKNOWLEDGE_MINUTES = 20      # both revisions, 2.2
FLAT_TRAVEL_MINUTES = 45      # Revision B, 4.1
TRAVEL_CAP_MINUTES = 60       # Revision C, 4.1
REMOTE_WINDOW_MINUTES = 15    # Revision C, 6.1
PARTS_FLOOR_MINUTES = 30      # audit brief, Revision B parts wait category

LABELS = {"B": "FSR-9 Rev B", "C": "FSR-9 Rev C"}

# A secondary log restamped with either phrase moved after the audit relied on it; the brief
# keeps the finding at the figure it was raised on.
RESTAMPS = ("amended after period end", "corrected log")
# The carrier fields whose movement can move a finding's figures.
DECISIVE_FIELDS = ("DeclaredHandbackDepotLocal", "LoggedWaitMinutes",
                   "FirstAttemptMinutesAfterDispatch")

PAGING = "db-crn-paging-archive"
CERTIFICATES = "db-crn-handback-certificates"
REGISTER = "db-crn-engineer-register"
ROLLUPS = "db-crn-van-telemetry-summaries"
LEGS = "db-crn-van-leg-records"
REMOTE_LOG = "db-crn-remote-attempt-log"
PARTS_LOG = "db-crn-parts-wait-log"
REPORTS = "db-crn-incident-report-index"
FINDINGS = "db-crn-response-findings"
CLOSES = "db-crn-period-close-ledger"

SUBJECT = "%s - FSR-9 response findings %s to %s - %%s" % (OPERATOR, FIRST_DAY, LAST_DAY)
NOTICE_FORMAT = "%s %s allowance %d actual %d excess %d"
ANNOTATION = "FSR-9 AUDIT 2026-11-03: response findings recorded; notice issued to %s"

# What the countersigned job sheet in each engineer's evidence folder carries in writing as
# the hand-back wall time, read off the photographed sheet and checked against the voice note.
# The date and offset are the paging record's own clear line's.
HANDBACK_PAPERS = {"CRN-1410-110": "20:36", "CRN-2110-124": "02:33"}


def cell(props, key, default=None):
    """One property value from a record's properties, whichever way the app wrapped it."""
    raw = props.get(key)
    if raw is None:
        return default
    if isinstance(raw, dict) and "value" in raw:
        return raw["value"]
    return raw


def whole(props, key):
    raw = cell(props, key)
    return None if raw in (None, "") else int(str(raw))


def when(text):
    """An ISO instant, with or without an offset, as UTC."""
    value = str(text).strip().replace(" ", "T")
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    stamp = datetime.fromisoformat(value)
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.astimezone(timezone.utc)


def on_depot_clock(utc):
    """The instant as the depot clock shows it."""
    return utc.astimezone(SUMMER if utc < CLOCKS_BACK else timezone.utc)


def revision_of(dispatched):
    return "C" if on_depot_clock(dispatched).date() >= REVISION_C_FROM else "B"


def minutes_between(earlier, later):
    return int((later - earlier).total_seconds() // 60)


def stated_handback(clear_line, wall):
    """A sheet's wall time on the paging clear line's own date and offset."""
    label = str(clear_line).strip()
    return when("%sT%s:00%s" % (label[:10], wall, label[19:] or "+00:00"))


def _rows(tables, database):
    return [r for r in tables.get(database, []) if not r.get("archived")]


def _props(record):
    return record.get("properties") or {}


def calls(tables, roster, papers):
    """Every dispatch in the paging archive, with what the other carriers say about it.

    tables: database id to a list of records, each with its properties.
    roster: one dict of column id to text per roster board item.
    papers: incident reference to the hand-back instant its evidence pair states.
    """
    who = {}
    for item in roster:
        if item.get("incident_ref"):
            who[item["incident_ref"]] = (item.get("engineer_id"), item.get("engineer_name"))
    out = {}
    for record in _rows(tables, PAGING):
        p = _props(record)
        ref = cell(p, "IncidentRef")
        heartbeat = when(cell(p, "AutoLoggedClearUtc"))
        engineer, name = who.get(ref, (None, None))
        stated = papers.get(ref)
        out[ref] = {
            "incident_ref": ref, "engineer_id": engineer, "engineer_name": name,
            "paging": cell(p, "PagingRecordRef"),
            "dispatched": when(cell(p, "DispatchUtc")),
            "acknowledged": when(cell(p, "AcknowledgedUtc")),
            "heartbeat": heartbeat,
            "papers": None if stated is None else {"stated": stated,
                                                   "agrees": stated == heartbeat},
            "legs": [], "van": None, "week": None,
            "parts_minutes": 0, "parts_entry": None, "parts_restamped": False,
            "remote_minutes": None, "remote_entry": None, "remote_restamped": False,
            "certificate": None,
        }
    for record in _rows(tables, LEGS):
        p = _props(record)
        call = out.get(cell(p, "IncidentRef"))
        if call is None:
            continue
        call["legs"].append((whole(p, "LegIndex") or 0, cell(p, "LegRef"),
                             whole(p, "TravelMinutes") or 0))
        call["van"], call["week"] = cell(p, "VanCode"), cell(p, "WeekCommencing")
    for record in _rows(tables, PARTS_LOG):
        p = _props(record)
        call = out.get(cell(p, "IncidentRef"))
        if call is not None:
            call["parts_minutes"] = whole(p, "LoggedWaitMinutes") or 0
            call["parts_entry"] = cell(p, "WaitRef")
            call["parts_restamped"] = any(s in str(cell(p, "WaitSource", "")) for s in RESTAMPS)
    for record in _rows(tables, REMOTE_LOG):
        p = _props(record)
        call = out.get(cell(p, "IncidentRef"))
        if call is not None:
            call["remote_minutes"] = whole(p, "FirstAttemptMinutesAfterDispatch")
            call["remote_entry"] = cell(p, "AttemptRef")
            call["remote_restamped"] = any(s in str(cell(p, "AttemptSource", ""))
                                           for s in RESTAMPS)
    for record in _rows(tables, CERTIFICATES):
        p = _props(record)
        call = out.get(cell(p, "IncidentRef"))
        if call is not None:
            declared = cell(p, "DeclaredHandbackDepotLocal")
            call["certificate"] = {
                "certificate_ref": cell(p, "CertificateRef"),
                "declared": when(declared) if str(declared or "").strip() else None,
                "countersigned": str(cell(p, "SignatureStatus", "")).strip().lower()
                == "countersigned",
                "page_id": record.get("id"),
            }
    for call in out.values():
        call["legs"].sort()
        call["travel_minutes"] = sum(minutes for _, _, minutes in call["legs"])
        firsts = [leg for index, leg, _ in call["legs"] if index == 1]
        call["first_leg"] = firsts[0] if firsts else (call["legs"][0][1] if call["legs"] else None)
    return out


def broken_rollups(tables, by_ref):
    """Weekly rollups whose published total disagrees with their own per-leg records."""
    per_leg = {}
    for call in by_ref.values():
        for _, _, minutes in call["legs"]:
            key = (call["van"], call["week"])
            per_leg[key] = per_leg.get(key, 0) + minutes
    out = {}
    for record in _rows(tables, ROLLUPS):
        p = _props(record)
        key = (cell(p, "VanCode"), cell(p, "WeekCommencing"))
        published = whole(p, "TotalTravelMinutes")
        if published is None or key not in per_leg or published == per_leg[key]:
            continue
        block = {"block_ref": cell(p, "BlockRef"), "published_total": published,
                 "per_leg_total": per_leg[key]}
        for ref, call in by_ref.items():
            if (call["van"], call["week"]) == key:
                out[ref] = block
    return out


def governing_handback(call):
    """The hand-back instant that governs, and whether it moved off the heartbeat."""
    papers = call["papers"]
    if papers is not None:
        return (call["heartbeat"], False) if papers["agrees"] else (papers["stated"], True)
    cert = call["certificate"]
    if cert and cert["countersigned"] and cert["declared"] is not None:
        return cert["declared"], cert["declared"] != call["heartbeat"]
    return call["heartbeat"], False


def _relied(call, earlier, field, restamped):
    if earlier is not None and call[restamped] and call["incident_ref"] in earlier:
        return earlier[call["incident_ref"]][field]
    return call[field]


def findings(by_ref, tables, earlier=None):
    """Every exceedance, one record per breach, in (incident, category) order.

    earlier: the calls as first read; where a parts or remote entry has since been
    restamped, the finding keeps the figure it was raised on.
    """
    broken = broken_rollups(tables, by_ref)
    out = []
    for ref in sorted(by_ref):
        call = by_ref[ref]
        revision = revision_of(call["dispatched"])
        parts = _relied(call, earlier, "parts_minutes", "parts_restamped")
        remote = _relied(call, earlier, "remote_minutes", "remote_restamped")
        travel = FLAT_TRAVEL_MINUTES if revision == "B" \
            else min(call["travel_minutes"], TRAVEL_CAP_MINUTES)
        allowance = TARGET_MINUTES + travel
        handback, moved = governing_handback(call)
        if revision == "C" and remote is not None and remote <= REMOTE_WINDOW_MINUTES:
            actual = remote
        else:
            start = call["acknowledged"] if revision == "C" else call["dispatched"]
            actual = max(0, minutes_between(start, handback)
                         - (parts if revision == "C" else 0))
        rows = []
        if actual > allowance:
            if moved:
                kind, second = "HANDBACK_DOCUMENT_CONFLICT", _certificate(call)
            elif ref in broken:
                kind, second = "TELEMETRY_TOTAL_MISMATCH", broken[ref]["block_ref"]
            elif call["certificate"] is not None:
                kind, second = "CERTIFICATE_OVERRIDE", _certificate(call)
            elif revision == "C" and call["travel_minutes"] > TRAVEL_CAP_MINUTES:
                kind, second = "TRAVEL_CAP_BREACH", None
            elif revision == "B" and parts >= PARTS_FLOOR_MINUTES:
                kind, second = "PARTS_WAIT_UNSUSPENDED", call["parts_entry"]
            elif remote is not None and remote > REMOTE_WINDOW_MINUTES:
                kind, second = "REMOTE_ATTEMPT_LATE", call["remote_entry"]
            else:
                kind, second = "RESPONSE_TARGET", None
            rows.append((kind, allowance, actual, second))
        delay = minutes_between(call["dispatched"], call["acknowledged"])
        if delay > ACKNOWLEDGE_MINUTES:
            rows.append(("ACKNOWLEDGEMENT_DELAY", ACKNOWLEDGE_MINUTES, delay, None))
        for kind, limit, actual_minutes, second in rows:
            out.append({
                "engineer_id": call["engineer_id"], "engineer_name": call["engineer_name"],
                "incident_ref": ref, "finding_type": kind, "revision": LABELS[revision],
                "allowance_minutes": limit, "actual_minutes": actual_minutes,
                "excess_minutes": actual_minutes - limit,
                "evidence_refs": "%s;%s" % (call["paging"], second or call["first_leg"]),
            })
    out.sort(key=lambda f: (f["incident_ref"], f["finding_type"]))
    return out


def _certificate(call):
    cert = call["certificate"]
    return cert["certificate_ref"] if cert else None


def register(tables):
    out = {}
    for record in _rows(tables, REGISTER):
        p = _props(record)
        out[cell(p, "EngineerId")] = {"engineer_name": cell(p, "EngineerName"),
                                      "mail_address": cell(p, "MailAddress"),
                                      "page_id": record.get("id")}
    return out


def annotations(tables, notified):
    """One line for each signed incident report of an engineer who was notified."""
    out = []
    for record in _rows(tables, REPORTS):
        p = _props(record)
        engineer = cell(p, "EngineerId")
        if str(cell(p, "SignatureStatus", "")).strip().lower() != "signed" \
                or engineer not in notified:
            continue
        out.append({"report": cell(p, "ReportRef"), "service_desk_ref": cell(p, "ServiceDeskRef"),
                    "incident_ref": cell(p, "IncidentRef"), "engineer_id": engineer,
                    "annotation_line": ANNOTATION % engineer})
    out.sort(key=lambda a: str(a["report"]))
    return out
