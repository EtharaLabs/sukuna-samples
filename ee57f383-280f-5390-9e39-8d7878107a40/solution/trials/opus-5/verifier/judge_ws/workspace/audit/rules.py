#!/usr/bin/env python3
"""Apply every WT-7 rule and emit the findings list."""
import json, datetime, collections, os
from engine import (duties, gov, workdays, carry, IN_SCOPE, roster, pu,
                    touches_night, qualifying_break, ED4, ADD02, BUL03_C1,
                    PSTART, PEND, abstained, BASE)

F = []   # findings
def add(d, ftype, ed, limit, actual, excess, rule, table, note=''):
    F.append(dict(DutyRef=d.ref, Driver=d.driver, FindingType=ftype,
                  EditionApplied=f'WT-7 Ed {ed}', LimitMinutes=limit,
                  ActualMinutes=actual, ExcessMinutes=excess,
                  rule=rule, table=table, ldate=d.date_for_evidence.isoformat(), note=note))

for d in gov.values():
    d.date_for_evidence = d.ldate

# ---------------------------------------------------------------- Article 12
# Only these survive conditions (a) and (b); (c) tested below against final figures.
A12 = {
 'KD-1510-409': ('2.1', 60), 'KD-2110-193': ('2.1', 60), 'KD-2210-382': ('2.1', 60),
 'KD-2810-184': ('2.2', 60), 'KD-2810-373': ('2.2', 60), 'KD-2910-103': ('2.2', 60),
 'KD-0211-319': ('2.2', 60),
}
A12_CONT = {}   # no continuous-driving waiver survived (KD-2310-166 NOT ENDORSED)

# =============================================================== 2.2 extended-duty slots (Ed4)
# Per driver per fixed calendar week: first two Ed4 working days whose driving > 540 are
# extended (cap 600); a working day including night work may not be extended (held to 540,
# does not consume a slot); third+ held to 540.
def week_monday(dt):
    return dt - datetime.timedelta(days=dt.weekday())

# Build per-working-day aggregates
WD = []
for w in workdays:
    legs = w['legs']
    ed = legs[0].ed                      # edition in force at start of FIRST duty governs the day
    drv = w['driver']
    gap = None
    if len(legs) == 2:
        gap = int((legs[1].su - legs[0].eu).total_seconds() // 60)
    night_any = any(touches_night(x, ed) for x in legs)
    WD.append(dict(driver=drv, date=w['date'], legs=legs, ed=ed, split=len(legs) == 2,
                   gap=gap, night=night_any,
                   driving=sum(x.driving for x in legs),
                   other=sum(x.other for x in legs),
                   poa=sum(x.poa for x in legs),
                   last=legs[-1]))
WD.sort(key=lambda x: (x['driver'], x['legs'][0].su))

# extended-duty slot allocation (Ed4 working days only), in order of start
ext_used = collections.defaultdict(int)     # (driver, week_monday) -> count
ext_flag = {}                               # id(wd) -> 'extended' | 'held-540'
# Addendum 02 B1 pending-shortfall cap is resolved after weekly-rest pass; do a first pass
# collecting candidates, then a second pass once pending shortfalls are known.

# =============================================================== weekly rest (8.2) + compensation
# Process each driver's governed duties in start order; a duty whose record shows a weekly
# rest before it opens a working week.
pending = collections.defaultdict(int)      # driver -> uncompensated shortfall minutes
wr_events = []                              # (driver, duty, wrest)
by_drv = collections.defaultdict(list)
for d in sorted(gov.values(), key=lambda x: x.su):
    by_drv[d.driver].append(d)

# clear-by-unbroken-daily-rest (BUL03 C2) needs duty order too
pending_clear_at = collections.defaultdict(list)

for drv, ds in by_drv.items():
    prev_wr = None            # immediately preceding RECORDED weekly rest (either edition)
    pend = 0
    for d in ds:
        # BUL03 C2: an UNBROKEN regular daily rest >= 660+pend clears the pending shortfall
        if pend > 0 and d.ed == 4 and d.wrest == 0 and not d.split and d.drest >= 660 + pend:
            pend = 0
            pending_clear_at[drv].append(d.su)
        if d.wrest and d.wrest > 0:
            actual = d.wrest
            if d.ed == 3:
                # Ed3: floor 2700, no reduction permitted (8.2, Table 8a row 2)
                if actual < 2700:
                    add(d, 'WEEKLY_REST', 3, 2700, actual, 2700 - actual, '8.2', 'Table 8a, row 2')
                    prev_wr = actual
                    # Ed3 breach is NOT a permitted reduced weekly rest -> no compensation chain
                    pend = 0
                else:
                    prev_wr = actual
            else:
                # Ed4 8.2
                if pend > 0:
                    # this rest must compensate: floor = 2700 + pend, may not be reduced
                    floor = 2700 + pend
                    if actual < floor:
                        add(d, 'WEEKLY_REST', 4, floor, actual, floor - actual, '8.2', 'Table 8b, row 3')
                        pend = floor - actual
                    else:
                        pend = 0
                    prev_wr = actual
                else:
                    eligible = (prev_wr is not None and prev_wr >= 2700)
                    if actual >= 2700:
                        prev_wr = actual
                    elif eligible and actual >= 1440:
                        # permitted reduced weekly rest -> creates shortfall
                        pend = 2700 - actual
                        prev_wr = actual
                    elif eligible and actual < 1440:
                        # tested against the 1440 reduced floor
                        add(d, 'WEEKLY_REST', 4, 1440, actual, 1440 - actual, '8.2', 'Table 8b, row 2')
                        prev_wr = actual
                        pend = 0
                    else:
                        # not eligible for reduction -> held to 2700
                        add(d, 'WEEKLY_REST', 4, 2700, actual, 2700 - actual, '8.2', 'Table 8a, row 2')
                        prev_wr = actual
                        pend = 0
        pending[drv] = pend
        d.pending_at_start = pend
# recompute pending-at-start properly in a forward pass (value BEFORE this duty's own wrest)
for drv, ds in by_drv.items():
    pend = 0; prev_wr = None
    for d in ds:
        if pend > 0 and d.ed == 4 and d.wrest == 0 and not d.split and d.drest >= 660 + pend:
            pend = 0
        d.pending_at_start = pend
        if d.wrest and d.wrest > 0:
            actual = d.wrest
            if d.ed == 3:
                prev_wr = actual; pend = 0
            else:
                if pend > 0:
                    floor = 2700 + pend
                    pend = max(0, floor - actual)
                    prev_wr = actual
                else:
                    eligible = (prev_wr is not None and prev_wr >= 2700)
                    if actual >= 2700: prev_wr = actual
                    elif eligible and 1440 <= actual < 2700:
                        pend = 2700 - actual; prev_wr = actual
                    else:
                        prev_wr = actual; pend = 0

# =============================================================== 8.1 / 8.3 daily rest
for drv, ds in by_drv.items():
    occ = 0       # Ed4 reduced-rest occasions between weekly rests
    for d in ds:
        if d.wrest and d.wrest > 0:
            occ = 0            # count restarts at the duty opening a working week
        if d.drest == 0:
            continue           # second leg of a split working day -> not tested under 8.1
        if d.ed == 3:
            # Ed3: no reduction, no split regular rest (8.1/8.3)
            if d.drest < 660:
                add(d, 'DAILY_REST', 3, 660, d.drest, 660 - d.drest, '8.1', 'Table 8a, row 1')
        else:
            # Addendum 01 A1: split regular daily rest
            sp = [int(x) for x in str(d.split).split('+') if str(x).strip().isdigit()] if d.split else []
            split_ok = (len(sp) == 2 and sp[0] >= 180 and sp[1] >= 540 and sum(sp) >= 720)
            if split_ok and touches_night(d, 4):
                split_ok = False        # A1: disqualified if following duty has night work
            if split_ok:
                continue                # regular rest; no finding; no occasion consumed
            if d.drest < 660:
                occ += 1
                if occ <= 3:
                    if d.drest < 540:
                        add(d, 'DAILY_REST', 4, 540, d.drest, 540 - d.drest, '8.3', 'Table 8b, row 1')
                else:
                    add(d, 'DAILY_REST', 4, 660, d.drest, 660 - d.drest, '8.1', 'Table 8a, row 1')

# =============================================================== 3.1 continuous driving
for d in gov.values():
    if d.longest is None:
        continue                      # certificate day: not tested under 3.1
    if d.longest > 270:
        ex = d.longest - 270
        waived = False
        if d.ref in A12_CONT and ex <= 30:
            waived = True
        if not waived:
            add(d, 'CONTINUOUS_DRIVING', d.ed, 270, d.longest, ex, '3.1', 'Table 3a, row 1')

# =============================================================== 5.1 break composition
for d in gov.values():
    add02 = (d.ed == 4 and d.ldate >= ADD02)
    unbroken_only = bool(add02 and d.longest is not None and d.longest > 270)
    q = qualifying_break(d.brk, d.ed, add02_unbroken_only=unbroken_only)
    if q < 45:
        table = 'Table 5b, row 2' if d.ed == 4 else 'Table 5a, row 2'
        add(d, 'BREAK_COMPOSITION', d.ed, 45, q, 45 - q, '5.1', table)

json.dump(F, open(f'{BASE}/raw/_findings_partial.json', 'w'), indent=1)
print('partial findings (rest/continuous/break):', len(F))
print(collections.Counter(f['FindingType'] for f in F))
