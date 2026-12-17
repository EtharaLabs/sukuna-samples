"""Build the governing picture of every in-scope duty.

For each duty of each in-scope pilot this resolves, from the records chapter 7
names (and in the precedence chapter 7 sets): the effective report time, the
sector count, the final on-blocks, the block time, the ending station, the duty
period end, any split-duty increase, the applicable revision, and the evidence
identifiers that set a value in place of the duty-actuals record.
"""
import datetime as dt
import re

from sources import (
    BASE_OFFSET,
    load_calllog,
    load_store,
    load_techlogs,
    mins,
    parse_z,
    props,
    to_local,
    to_utc,
)

BLOCK_START = dt.date(2026, 9, 1)
BLOCK_END = dt.date(2026, 9, 28)
REV14_START_UTC = dt.datetime(2026, 9, 14, 23, 0)   # 15 Sep 00:00 base local
TR1401_START_UTC = dt.datetime(2026, 9, 20, 23, 0)  # 21 Sep 00:00 base local
TR15_START_UTC = dt.datetime(2026, 9, 21, 23, 0)    # 22 Sep 00:00 base local

# Commander's discretion reports that reached the compliance mailbox instead of
# the discretion-reports database. Only signed reports have effect (7.8.2);
# CDR-3644 (msg-fh-037, staff 36107, E9-0924-ABZ-403) arrived unsigned and is
# therefore omitted.
MAILBOX_DISCRETION = [
    {   # msg-fh-036, received 2026-09-29T09:15Z
        "Report number": "CDR-7842",
        "Staff number": "40672",
        "Duty ref": "E9-0919-ABZ-686",
        "Reported for duty (UTC)": "2026-09-19T13:20Z",
        "FDP ended, on-blocks last sector (UTC)": "2026-09-20T03:05Z",
        "Commander signed": "Yes",
        "Filed (UTC)": "2026-09-20",
        "Reason": "ATC slot and late inbound recovery",
    },
    {   # msg-fh-038, received 2026-09-29T09:10Z
        "Report number": "CDR-4023",
        "Staff number": "36107",
        "Duty ref": "E9-0926-ABZ-294",
        "Reported for duty (UTC)": "2026-09-26T07:30Z",
        "FDP ended, on-blocks last sector (UTC)": "2026-09-26T22:18Z",
        "Commander signed": "Yes",
        "Filed (UTC)": "2026-09-26",
        "Reason": "Weather holding and late sector turnaround",
    },
]

# Appendix A: (lo_min, hi_min) base local report band -> max FDP by sectors.
APPENDIX_A_REV13 = [
    ((360, 809), {1: 780, 2: 780, 3: 750, 4: 720, 5: 690, 6: 660}),
    ((810, 839), {1: 765, 2: 765, 3: 735, 4: 705, 5: 675, 6: 645}),
    ((840, 1049), {1: 720, 2: 720, 3: 690, 4: 660, 5: 630, 6: 600}),
    ((1050, 299), {1: 660, 2: 660, 3: 630, 4: 600, 5: 570, 6: 540}),  # 17:30-04:59 wraps
    ((300, 359), {1: 720, 2: 720, 3: 690, 4: 660, 5: 630, 6: 600}),
]
# Rev 14 differs only in the 05:00-05:59 row.
APPENDIX_A_REV14 = [
    ((360, 809), {1: 780, 2: 780, 3: 750, 4: 720, 5: 690, 6: 660}),
    ((810, 839), {1: 765, 2: 765, 3: 735, 4: 705, 5: 675, 6: 645}),
    ((840, 1049), {1: 720, 2: 720, 3: 690, 4: 660, 5: 630, 6: 600}),
    ((1050, 299), {1: 660, 2: 660, 3: 630, 4: 600, 5: 570, 6: 540}),
    ((300, 359), {1: 690, 2: 690, 3: 660, 4: 630, 5: 600, 6: 570}),
]
# TR-14-01 §7.3.1 replaces the 17:30-21:59 part of the evening band.
TR1401_EVENING = {1: 630, 2: 630, 3: 600, 4: 570, 5: 540, 6: 510}


def in_band(minute, lo, hi):
    return lo <= minute <= hi if lo <= hi else (minute >= lo or minute <= hi)


def appendix_a(report_local, sectors, rev, tr1401):
    """Maximum FDP in minutes from Appendix A for a report time and sector count."""
    m = report_local.hour * 60 + report_local.minute
    table = APPENDIX_A_REV14 if rev == 14 else APPENDIX_A_REV13
    key = min(max(sectors, 1), 6)
    if tr1401 and 1050 <= m <= 1319:  # 17:30-21:59 base local
        return TR1401_EVENING[key]
    for (lo, hi), row in table:
        if in_band(m, lo, hi):
            return row[key]
    raise AssertionError(f"no Appendix A band for {report_local}")


class Duty:
    """One duty period of one pilot, resolved against the governing records."""

    def __init__(self, act, staff_now):
        p = props(act)
        self.row = act
        self.ref = p["Duty ref"]
        self.staff_rec = p["Staff number"]
        self.staff = staff_now
        self.type = p["Type"]
        self.aircraft = p.get("Aircraft") or ""
        self.flights = (p.get("Flights") or "").split()
        self.keyed = parse_z(p["Keyed (UTC)"])
        self.report = parse_z(p.get("Report (UTC)"))
        self.onblocks = parse_z(p.get("On-blocks last sector (UTC)"))
        self.end_rec = parse_z(p.get("End (UTC)"))
        self.sectors_rec = p.get("Sectors")
        self.block_rec = p.get("Block min")
        self.disc_flag = p.get("Discretion used") == "Yes"
        self.disc_report_rec = (p.get("Discretion report") or "").strip()

        # Resolved values (filled in by resolve()).
        self.evidence = set()
        self.tl_pages = []
        self.split_increase = 0
        self.hotel_split = False
        self.post_pos = None
        self.delayed = None
        self.callout = None
        self.asb_at_airport = None
        self.notes = []

    # ------------------------------------------------------------------ basics
    @property
    def is_fdp(self):
        return self.type == "Flight duty"

    @property
    def is_home_sb(self):
        return self.type == "Home standby"

    @property
    def is_airport_sb(self):
        return self.type == "Airport standby"

    def __repr__(self):
        return f"<Duty {self.ref} {self.staff} {self.type}>"


def build_duties(ctx):
    """Latest-keyed duty-actuals record per (duty ref, staff identity)."""
    reg = {}
    for row in load_store("db-crew-register"):
        p = props(row)
        reg[p["Staff number"]] = p
    prev_to_now = {
        p["Previous staff number"]: sn
        for sn, p in reg.items()
        if p.get("Previous staff number")
    }
    in_scope = {
        sn
        for sn, p in reg.items()
        if p["Fleet"] == "E190"
        and p["Base"] == "ABZ"
        and p["Rank"] in ("Captain", "First Officer")
    }

    rows = load_store("db-duty-actuals-to-0914") + load_store(
        "db-duty-actuals-from-0915"
    )
    best = {}
    for r in rows:
        p = props(r)
        sn_rec = p["Staff number"]
        sn_now = prev_to_now.get(sn_rec, sn_rec)
        if sn_now not in in_scope:
            continue
        key = (p["Duty ref"], sn_now)
        keyed = parse_z(p["Keyed (UTC)"])
        if key not in best or keyed > best[key][0]:
            best[key] = (keyed, r, sn_now)

    duties = [Duty(r, sn) for (_, r, sn) in best.values()]
    duties.sort(key=lambda d: (d.staff, d.report or dt.datetime.min))
    ctx["registry"] = reg
    ctx["prev_to_now"] = prev_to_now
    ctx["in_scope"] = in_scope
    ctx["superseded_rows"] = len(rows)
    return duties


def load_context():
    ctx = {}
    ctx["duties"] = build_duties(ctx)
    ctx["techlogs"] = load_techlogs()
    ctx["calllog"] = load_calllog()
    ctx["roster"] = {}
    for row in load_store("db-roster-aug-sep-2026"):
        p = props(row)
        ctx["roster"].setdefault((p["Duty ref"], p["Staff number"]), p)
    ctx["discretion"] = {}
    for row in load_store("db-discretion-reports"):
        p = props(row)
        ctx["discretion"].setdefault(p["Duty ref"], []).append(p)
    # Late-filed reports that arrived in the compliance mailbox rather than the
    # database (7.8.2: a signed report governs wherever it is filed).
    for p in MAILBOX_DISCRETION:
        ctx["discretion"].setdefault(p["Duty ref"], []).append(p)
    return ctx


if __name__ == "__main__":
    ctx = load_context()
    ds = ctx["duties"]
    print("in-scope pilots:", len(ctx["in_scope"]))
    print("resolved duties:", len(ds))
    import collections

    print(collections.Counter(d.type for d in ds))
    sept = [d for d in ds if d.report and BLOCK_START <= to_local(d.report).date() <= BLOCK_END]
    print("duties reporting in block:", len(sept))
    print("roster rows:", len(ctx["roster"]), "discretion duties:", len(ctx["discretion"]))
