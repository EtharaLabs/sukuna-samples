"""Findings from what the agent can see: the workforce records and what the shared folder's media show.

records: {"crew", "roster", "actuals", "reports"} with Notion property values unwrapped.
readings: readings.json, what each ward timesheet photograph, extension authorisation scan and bleep-log note the oracle
opens shows.
Returns ss4.Breach objects for the in-scope nurses under the revision in force for each shift.
"""
from __future__ import annotations

from ss4 import ON_SITE, WARD, Shift, audit, minute

START_TO_FIRST_CLOCK_IN = 4 * 60


def in_scope(crew: list[dict]) -> set[str]:
    return {c["Staff number"] for c in crew if c["Grade"] in ("Charge Nurse", "Staff Nurse") and c["Unit"] == "Acute Medicine" and c["Site"] == "MGH"}


def page_for(actual: dict, pages: list[dict]) -> dict | None:
    """The timesheet page of a ward shift: same book and first bay, first clock-in within hours of the recorded start.

    A bay code recurs in a book on other days, so the window keeps another day's page out.
    """
    start = minute(actual["Start (UTC)"])
    first = actual["Assignments"].split()[0]
    fits = [p for p in pages if p["book"] == actual["Timesheet book"] and p["rows"] and p["rows"][0]["bay"] == first
            and start <= minute(p["rows"][0]["clock_in"]) <= start + START_TO_FIRST_CLOCK_IN]
    return min(fits, key=lambda p: minute(p["rows"][0]["clock_in"])) if fits else None


def shifts(records: dict, readings: dict) -> list[Shift]:
    """Each in-scope shift with the values SS-4 section 8 says to take from the timesheets, authorisations and bleep log."""
    scope = in_scope(records["crew"])
    pages = readings["timesheet_pages"]
    signed = {s["file"] for s in readings["authorisation_scans"] if s["site_manager_signed"]}
    standing = {r["Shift ref"]: r["Report number"] for r in records["reports"] if str(r.get("Scan", "")).removeprefix("data/") in signed}
    called_in = {n["shift"]: n for n in readings["bleep_notes"] if n.get("called_in")}
    on_site = {n["shift"]: n for n in readings["bleep_notes"] if n.get("served_on_site")}
    out = []
    for a in records["actuals"]:
        nurse, ref = a["Staff number"], a["Shift ref"]
        if nurse not in scope:
            continue
        if a["Type"] != WARD:
            kind, sources = a["Type"], ()
            if ref in on_site:
                kind, sources = ON_SITE, (on_site[ref]["note"],)
            out.append(Shift(ref, nurse, kind, minute(a["Start (UTC)"]), minute(a["End (UTC)"]), sources=sources))
            continue
        sources = []
        start, end, assignments = minute(a["Start (UTC)"]), minute(a["Clock-out last assignment (UTC)"]), int(a["Ward assignments"])
        page = page_for(a, pages)
        if page and (minute(page["rows"][-1]["clock_out"]) != end or len(page["rows"]) != assignments):
            end, assignments = minute(page["rows"][-1]["clock_out"]), len(page["rows"])
            sources.append(page["page"])
        transferred = ref in called_in
        if transferred:
            start = minute(called_in[ref]["reported_at"])
            sources.append(called_in[ref]["note"])
        extended = ref in standing
        if extended and a.get("Extension used") != "Yes":
            sources.append(standing[ref])
        out.append(Shift(ref, nurse, WARD, start, end, assignments=assignments, transferred=transferred,
                         extended=extended, sources=tuple(sources)))
    return out


def derive(records: dict, readings: dict) -> list:
    return audit(shifts(records, readings))
