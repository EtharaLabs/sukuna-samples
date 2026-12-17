"""Compute every SS-4 exceedance for the October 2026 Acute Medicine MGH audit."""
import sys, json
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "/workspace/audit/calc")
from rules import (uk_local, uk_day, revision, appendix_a, extension_allowance,
                   is_night, oncall_home_minutes)
from data_sep import SEP
from data_oct import (OCT, AGENCY, TRAINING, OPEL4, EPMA, ISOLATION, CSE2,
                      PRECEPT_ALL, PRECEPT_UNTIL, EXTENSION_STANDS, EVIDENCE)

IN_SCOPE = {
    "31279","32200","35947","36107","36330","44049","47639","49580",
    "37488","43699","43840","44873","45172","45269","45677","49301",
    "36257","44732","47918","36712",
}

# Acute-Medicine-at-MGH posting days (postings register). A SHIFT/EXTENSION/REST
# finding counts only when the shift starts on such a day; a rolling-hours finding
# only when the window's last day is such a day.
def am_mgh_day(staff, day):
    d = day.isoformat()
    if staff == "36257":   # AM-MGH 1-8 Oct; Surgery MGH 9-16; AM-MGH 17-28
        return d <= "2026-10-08" or d >= "2026-10-17"
    if staff == "44732":   # AM-MGH 1-13 Oct; Surgery MGH from 14
        return d <= "2026-10-13"
    if staff == "47918":   # Surgery to 18 Oct; AM-MGH 19-28
        return d >= "2026-10-19"
    if staff == "36712":   # Surgery, except Acute Medicine MGH 19-23 Oct
        return "2026-10-19" <= d <= "2026-10-23"
    return staff in IN_SCOPE

def P(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)

def mins(a, b):
    return int((b - a).total_seconds() // 60)

def in_window(t, lo, hi):
    return P(lo) <= t <= P(hi)

# ---------------------------------------------------------------- duty periods
# kind: 'W' ward shift | 'OH' on-call home | 'OS' on-site on-call
#       'AG' agency declaration | 'TR' mandatory training
class Duty:
    def __init__(self, ref, staff, kind, start, end, asgn=0, route=""):
        self.ref, self.staff, self.kind = ref, staff, kind
        self.start, self.end = P(start), P(end)
        self.asgn, self.route = asgn, route
        self.epma = False          # P1 EPMA applies to this shift's clock-out
        self.handover = 0
        self.ends_rest = True      # on-call from home does not end a rest period

    def shift_len(self):
        return mins(self.start, self.end)

def build(staff_filter=None):
    out = []
    for (ref, staff, kind, s, e, asgn, route) in SEP + OCT:
        if staff_filter and staff != staff_filter:
            continue
        d = Duty(ref, staff, kind, s, e, asgn, route)
        if kind == "W":
            # SI-2026-11 s2: P1 EPMA -> handover 60 instead of 30
            d.epma = any(in_window(d.end, lo, hi) for _, lo, hi in EPMA)
            d.handover = 60 if d.epma else 30
        elif kind == "OH":
            d.ends_rest = False
        out.append(d)
    for (ref, staff, s, e) in AGENCY:
        if staff_filter and staff != staff_filter:
            continue
        d = Duty(ref, staff, "AG", s, e)
        d.handover = 30            # Circular 2026-04 s2: counts start -> end+30
        out.append(d)
    for (ref, staff, s, e) in TRAINING:
        if staff_filter and staff != staff_filter:
            continue
        d = Duty(ref, staff, "TR", s, e)
        d.handover = 0             # non-ward Trust duty, no handover
        out.append(d)
    out.sort(key=lambda d: (d.start, d.ref))
    return out

def duty_end(d):
    """End of the duty period (clock-out + handover)."""
    return d.end + timedelta(minutes=d.handover)

def duty_minutes(d):
    """Minutes this duty period contributes to the rolling-hours totals."""
    if d.kind == "OH":
        return oncall_home_minutes(mins(d.start, d.end))
    if d.kind == "OS":
        return mins(d.start, d.end)
    return mins(d.start, d.end) + d.handover

# ---------------------------------------------------------------- adjustments
def precept_active(staff, day):
    if staff in PRECEPT_ALL:
        return True
    cut = PRECEPT_UNTIL.get(staff)
    return bool(cut and day.isoformat() < cut)

def isolation_hit(d):
    """Circular 2026-04 s3: -30 once per shift if any isolated ward is on the route."""
    day = uk_day(d.start).isoformat()
    toks = set(d.route.split("-"))
    for (iid, ward, frm, to) in ISOLATION:
        if frm <= day <= to and ward in toks:
            return iid
    return None

def cse2_exempts_isolation(d):
    """SI-2026-11 s5.1: countersigned CSE-2 exempts only the isolation -30,
    and is VOID if the standing clock-out falls inside an active MGH OPEL 4 window."""
    for (cid, staff, ref) in CSE2:
        if staff == d.staff and ref == d.ref:
            void = any(in_window(d.end, lo, hi) for _, lo, hi in OPEL4)
            return (None if void else cid), void
    return None, False

def night_streak_adjust(duties, d):
    """Circular 2026-04 s4: 3+ consecutive UK local days of night shifts ->
    3rd and subsequent -30. Agency nights count (SI s5.2). On-call never a night."""
    if not (d.kind in ("W", "AG") and is_night(d.start)):
        return False
    nights = {uk_day(x.start) for x in duties
              if x.staff == d.staff and x.kind in ("W", "AG") and is_night(x.start)}
    day = uk_day(d.start)
    streak, probe = 1, day - timedelta(days=1)
    while probe in nights:
        streak += 1
        probe -= timedelta(days=1)
    return streak >= 3

def adjusted_max(duties, d, rev):
    """Appendix A maximum after every Circular 2026-04 / SI-2026-11 adjustment."""
    asgn = d.asgn
    # Rev 7 s2.4: a transfer from another site counts as one ward assignment.
    if d.ref == "AM-1018-MGH-628" and rev == "Rev 7":
        asgn += 1
    base = appendix_a(d.start, asgn, rev)
    notes, adj = [], 0
    iid = isolation_hit(d)
    if iid:
        cid, void = cse2_exempts_isolation(d)
        if cid:
            notes.append(f"isolation {iid} -30 exempted by {cid}")
        else:
            adj -= 30
            notes.append(f"isolation {iid} -30" + (" (CSE-2 void: OPEL 4)" if void else ""))
    if night_streak_adjust(duties, d):
        adj -= 30
        notes.append("3rd+ consecutive night -30")
    if precept_active(d.staff, uk_day(d.start)):
        adj -= 30
        notes.append("preceptorship -30")
    return base, base + adj, notes

# ---------------------------------------------------------------- rest
def rest_check(duties, d, rev):
    """Minimum rest before ward shift d (SS-4 s5)."""
    prior = [x for x in duties if x.staff == d.staff and x.ends_rest
             and duty_end(x) <= d.start and x.ref != d.ref]
    if not prior:
        return None
    prev = max(prior, key=lambda x: duty_end(x))
    rest_start = duty_end(prev)
    actual = mins(rest_start, d.start)

    if prev.kind == "TR":
        # SI-2026-11 s3: training interrupts rest; floor from the training length.
        floor = max(660, mins(prev.start, prev.end))
    elif prev.kind == "AG":
        # Circular 2026-04 s2: min rest = max(len+30, 660), no OPEL 4, no Rev 7 addition.
        floor = max(660, mins(prev.start, prev.end) + 30)
    else:
        floor = max(660, duty_minutes(prev))

    limit, notes = floor, []
    if prev.kind not in ("TR", "AG"):
        # Rev 7 s5.3: rest after an extended shift increased by the extension length.
        if rev == "Rev 7" and prev.ref in EXTENSION_STANDS:
            _, pmax, _ = adjusted_max(duties, prev, revision(prev.start))
            ext = max(0, prev.shift_len() - pmax)
            if ext:
                limit += ext
                notes.append(f"Rev 7 5.3 extension addition +{ext}")
        # Circular 2026-04 s1: OPEL 4 supplement, MGH ward shift -> MGH ward shift.
        if (prev.kind == "W" and d.kind == "W"
                and "MGH" in prev.route and "MGH" in d.route
                and any(in_window(prev.end, lo, hi) for _, lo, hi in OPEL4)):
            limit += 60
            notes.append("OPEL 4 rest supplement +60")
    if prev.kind == "W" and prev.epma:
        notes.append("P1 EPMA handover 60")
    if actual < limit:
        return dict(limit=limit, actual=actual, excess=limit - actual,
                    prev=prev.ref, notes=notes)
    return None

# ---------------------------------------------------------------- rolling hours
LIMITS = [("HOURS_7D", 7, 3600), ("HOURS_14D", 14, 6600), ("HOURS_28D", 28, 11400)]

def rolling(duties, staff):
    """First window per limit whose total exceeds, with last day 1-28 Oct."""
    mine = [d for d in duties if d.staff == staff]
    found = {}
    for (lt, span, cap) in LIMITS:
        day = datetime(2026, 10, 1).date()
        while day <= datetime(2026, 10, 28).date():
            lo = day - timedelta(days=span - 1)
            total = sum(duty_minutes(d) for d in mine if lo <= uk_day(d.start) <= day)
            if total > cap and am_mgh_day(staff, day):
                found[lt] = dict(day=day.isoformat(), limit=cap, actual=total,
                                 excess=total - cap,
                                 refs=[d.ref for d in mine if lo <= uk_day(d.start) <= day])
                break
            day += timedelta(days=1)
    return found

# ---------------------------------------------------------------- main
def main():
    duties = build()
    findings = []

    for d in duties:
        if d.kind != "W" or d.staff not in IN_SCOPE:
            continue
        day = uk_day(d.start)
        if not (datetime(2026, 10, 1).date() <= day <= datetime(2026, 10, 28).date()):
            continue
        if not am_mgh_day(d.staff, day):
            continue
        rev = revision(d.start)
        base, amax, notes = adjusted_max(duties, d, rev)
        length = d.shift_len()
        stands = d.ref in EXTENSION_STANDS and not precept_active(d.staff, day)

        if length > amax:
            if stands:
                allow = extension_allowance(rev)
                if length > amax + allow:
                    findings.append(dict(
                        staff=d.staff, ref=d.ref, lt="EXTENSION", rev=rev,
                        limit=amax + allow, actual=length, excess=length - (amax + allow),
                        ev=EVIDENCE.get(d.ref, []), base=base, notes=notes))
            else:
                findings.append(dict(
                    staff=d.staff, ref=d.ref, lt="SHIFT", rev=rev,
                    limit=amax, actual=length, excess=length - amax,
                    ev=EVIDENCE.get(d.ref, []), base=base, notes=notes))

        r = rest_check(duties, d, rev)
        if r:
            ev = sorted(set(EVIDENCE.get(d.ref, []) + EVIDENCE.get(r["prev"], [])))
            findings.append(dict(
                staff=d.staff, ref=d.ref, lt="REST", rev=rev,
                limit=r["limit"], actual=r["actual"], excess=r["excess"],
                ev=ev, prev=r["prev"], notes=r["notes"]))

    for staff in sorted(IN_SCOPE):
        for lt, info in rolling(duties, staff).items():
            ev = sorted({e for ref in info["refs"] for e in EVIDENCE.get(ref, [])})
            findings.append(dict(
                staff=staff, ref=info["day"], lt=lt,
                rev=revision(P(info["day"] + "T12:00Z")),
                limit=info["limit"], actual=info["actual"], excess=info["excess"],
                ev=ev, notes=[]))

    order = {"SHIFT": 0, "EXTENSION": 1, "REST": 2,
             "HOURS_7D": 3, "HOURS_14D": 4, "HOURS_28D": 5}
    findings.sort(key=lambda f: (f["staff"], f["ref"], order[f["lt"]]))
    print(json.dumps(findings, indent=1))
    print("TOTAL FINDINGS", len(findings), file=sys.stderr)
    print("TOTAL EXCESS", sum(f["excess"] for f in findings), file=sys.stderr)
    print("NURSES", len({f["staff"] for f in findings}), file=sys.stderr)

main()
