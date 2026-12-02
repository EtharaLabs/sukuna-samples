"""Findings from what the agent can see: the crew workspace records and the shared folder's pages and call log.

records: {"crew", "roster", "actuals", "reports"} with Notion property values unwrapped.
pages: the technical-log pages, read_page() of each file under techlog/.
calls: the duty-control call-log entries, read_call() of each file under duty-control/.
Returns chapter7.Exceedance objects for the in-scope crew under the revision in force for each duty.
"""
from __future__ import annotations

import re

from chapter7 import AIRPORT, FLIGHT, HOME, Period, audit, hhmm, minute

PAGE_HEAD = re.compile(r"Page (TL-\d+)\s+Aircraft (\S+)\s+Date (\d{4}-\d{2}-\d{2})")
PAGE_ROW = re.compile(r"^\d+ \| (\S+) \| ([A-Z]{3}) \| ([A-Z]{3}) \| (\d{2}:\d{2}) \| (\d{2}:\d{2}) \| (\d+):(\d{2})$", re.M)
CALL_HEAD = re.compile(r"call log (VN-\d+)\s+Logged (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) base local")
CALL_OUT = re.compile(r"Called out .*?staff number (\d+), from home standby\..*?signing on for positioning at (\d{2}:\d{2}) base local"
                      r".*?Duty reference (\S+?)\.", re.S)
CHECK_IN = re.compile(r"Standby check-in\..*?staff number (\d+), standing by for duty reference ([^;\s]+);", re.S)
REPORT_TO_OFF_BLOCKS = 4 * 60


def in_scope(crew: list[dict]) -> set[str]:
    return {c["Staff number"] for c in crew if c["Rank"] in ("Captain", "First Officer") and c["Fleet"] == "E190" and c["Base"] == "ABZ"}


def read_page(text: str) -> dict | None:
    """A technical-log page: its identifier, aircraft and sectors, with times rolled past midnight where the block runs on."""
    head = PAGE_HEAD.search(text)
    if not head:
        return None
    day = minute(f"{head.group(3)}T00:00Z")
    legs, last = [], day
    for flight, origin, dest, off, _on, bh, bm in PAGE_ROW.findall(text):
        off_at = day + hhmm(off)
        while off_at < last:
            off_at += 1440
        on_at = off_at + int(bh) * 60 + int(bm)
        legs.append({"flight": flight, "from": origin, "to": dest, "off": off_at, "on": on_at})
        last = on_at
    return {"id": head.group(1), "aircraft": head.group(2), "legs": legs}


def read_call(text: str) -> dict | None:
    """A call-log entry: a call-out from home standby with its sign-on, or a standby check-in heard from the terminal."""
    head = CALL_HEAD.search(text)
    if not head:
        return None
    logged = minute(f"{head.group(2)}T{head.group(3)}Z") - 60
    out = CALL_OUT.search(text)
    if out:
        sign_on = minute(f"{head.group(2)}T{out.group(2)}Z") - 60
        if sign_on < logged:
            sign_on += 1440
        return {"id": head.group(1), "crew": out.group(1), "duty": out.group(3), "sign_on": sign_on}
    check_in = CHECK_IN.search(text)
    if check_in and "[Background, public address:" in text:
        return {"id": head.group(1), "crew": check_in.group(1), "duty": check_in.group(2), "at_airport": True}
    return None


def page_for(actual: dict, pages: list[dict]) -> dict | None:
    """The technical-log page of a flight duty: same aircraft and first flight, off-blocks within hours of the report.

    The same flight number on the same aircraft recurs on other days, so the window keeps another day's page out.
    """
    report = minute(actual["Report (UTC)"])
    first = actual["Flights"].split()[0]
    fits = [p for p in pages if p["aircraft"] == actual["Aircraft"] and p["legs"] and p["legs"][0]["flight"] == first
            and report <= p["legs"][0]["off"] <= report + REPORT_TO_OFF_BLOCKS]
    return min(fits, key=lambda p: p["legs"][0]["off"]) if fits else None


def periods(records: dict, pages: list[dict], calls: list[dict]) -> list[Period]:
    """Each in-scope duty with the values chapter 7.8 says to take from the technical log, the reports and the call log."""
    scope = in_scope(records["crew"])
    reports = {r["Duty ref"]: r for r in records["reports"]}
    call_outs = {c["duty"]: c for c in calls if "sign_on" in c}
    at_airport = {c["duty"]: c for c in calls if c.get("at_airport")}
    route = {r["Duty ref"]: r.get("Route", "") for r in records["roster"]}
    out = []
    for a in records["actuals"]:
        crew, ref = a["Staff number"], a["Duty ref"]
        if crew not in scope:
            continue
        if a["Type"] != FLIGHT:
            kind, sources = a["Type"], ()
            if kind == HOME and ref in at_airport:
                kind, sources = AIRPORT, (at_airport[ref]["id"],)
            out.append(Period(ref, crew, kind, minute(a["Report (UTC)"]), minute(a["End (UTC)"]), sources=sources))
            continue
        sources = []
        start, finish, sectors = minute(a["Report (UTC)"]), minute(a["On-blocks last sector (UTC)"]), int(a["Sectors"])
        page = page_for(a, pages)
        if page and (page["legs"][-1]["on"] != finish or len(page["legs"]) != sectors):
            finish, sectors = page["legs"][-1]["on"], len(page["legs"])
            sources.append(page["id"])
        positioned = ref in call_outs
        if positioned:
            start = call_outs[ref]["sign_on"]
            sources.append(call_outs[ref]["id"])
        report = reports.get(ref)
        extended = bool(report and report.get("Commander signed") == "Yes")
        if extended and a.get("Discretion used") != "Yes":
            sources.append(report["Report number"])
        away = bool(route.get(ref)) and route[ref].split("-")[-1] != "ABZ"
        out.append(Period(ref, crew, FLIGHT, start, finish, sectors=sectors, positioned=positioned, away=away,
                          extended=extended, sources=tuple(sources)))
    return out


def derive(records: dict, pages: list[dict], calls: list[dict]) -> list:
    return audit(periods(records, pages, calls))
