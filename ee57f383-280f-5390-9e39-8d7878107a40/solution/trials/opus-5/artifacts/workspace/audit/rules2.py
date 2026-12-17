#!/usr/bin/env python3
"""Working-day rules (2.1/2.2, 4.1, 9.1), two-week driving (2.3), weekly/rolling (7.1)."""
import json, datetime, collections, os
exec(open('/workspace/audit/rules.py').read())   # brings in F, WD, by_drv, A12, helpers

def wk_mon(dt): return dt - datetime.timedelta(days=dt.weekday())

# ---------------------------------------------------- 2.2 extended-duty slot allocation (Ed4)
# Addendum 02 B1: from 2026-11-02, while an uncompensated Ed4 reduced-weekly-rest shortfall is
# pending at the start of the working day, the driver gets at most ONE extended day that week.
slots = collections.defaultdict(int)
for wd in sorted(WD, key=lambda x: (x['driver'], x['legs'][0].su)):
    wd['ext'] = False
    if wd['ed'] != 4 or wd['driving'] <= 540:
        continue
    if wd['night']:
        wd['ext'] = False          # night working day may not be extended; consumes no slot
        continue
    key = (wd['driver'], wk_mon(wd['date']))
    cap = 2
    if wd['date'] >= ADD02 and wd['legs'][0].pending_at_start > 0:
        cap = 1                    # ADD02 B1
    if slots[key] < cap:
        slots[key] += 1
        wd['ext'] = True
    else:
        wd['ext'] = False          # held to 2.1

# ---------------------------------------------------- 2.1 / 2.2 daily driving
for wd in WD:
    d = wd['last']
    tot = wd['driving']
    if wd['ed'] == 3:
        limit, rule, table = 540, '2.1', 'Table 2a, row 1'
    else:
        if wd['ext']:
            limit, rule, table = 600, '2.2', 'Table 2b, row 1'
        else:
            limit, rule, table = 540, '2.1', 'Table 2a, row 1'
    if tot > limit:
        ex = tot - limit
        # Article 12: waives 2.1/2.2 only, capped at 60, on the duty the certificate names
        waived = False
        for leg in wd['legs']:
            if leg.ref in A12:
                rule_claimed, cap = A12[leg.ref]
                if ex <= cap:
                    waived = True
        if not waived:
            add(d, 'DAILY_DRIVING', wd['ed'], limit, tot, ex, rule, table)

# ---------------------------------------------------- 4.1 night work
for wd in WD:
    ed = wd['ed']
    ceiling = 420 if ed == 4 else 480
    per_leg = bool(wd['split'] and wd['date'] >= BUL03_C1 and wd['gap'] is not None and wd['gap'] >= 180)
    if per_leg:
        # BUL03 C1: evaluate 4.1 separately on each leg, record on the breaching leg
        for leg in wd['legs']:
            if not touches_night(leg, ed):
                continue
            wt = leg.driving + leg.other + (leg.poa if ed == 4 else 0)
            if wt > ceiling:
                add(leg, 'NIGHT_WORK', ed, ceiling, wt, wt - ceiling, '4.1',
                    'Table 4b, row 1' if ed == 4 else 'Table 4a, row 1', note='per-leg (BUL03 C1)')
    else:
        if wd['night']:
            wt = wd['driving'] + wd['other'] + (wd['poa'] if ed == 4 else 0)
            if wt > ceiling:
                add(wd['last'], 'NIGHT_WORK', ed, ceiling, wt, wt - ceiling, '4.1',
                    'Table 4b, row 1' if ed == 4 else 'Table 4a, row 1')

# ---------------------------------------------------- 9.1 daily working time (AVAILABILITY)
for wd in WD:
    ed = wd['ed']
    wt = wd['driving'] + wd['other'] + (wd['poa'] if ed == 4 else 0)
    limit = 660
    table = 'Table 9a, row 1'
    # ADD02 B3: Week 4 Ed4 working day opening immediately after a reduced daily rest
    if ed == 4 and wd['date'] >= ADD02:
        o = wd['legs'][0]
        sp = [int(x) for x in str(o.split).split('+') if str(x).strip().isdigit()] if o.split else []
        split_regular = (len(sp) == 2 and sp[0] >= 180 and sp[1] >= 540 and sum(sp) >= 720
                         and not touches_night(o, 4))
        if 540 <= o.drest < 660 and o.wrest == 0 and not split_regular:
            limit = 600
    if wt > limit:
        add(wd['last'], 'AVAILABILITY', ed, limit, wt, wt - limit, '9.1', table)

# ---------------------------------------------------- 2.3 two-week driving
# Pair of consecutive fixed calendar weeks ENDING inside the period.
# Ed3 limit 5400 for pairs whose 2nd week starts before 26 Oct; Ed4 limit 5280 where the 2nd
# week begins on/after 26 Oct. Every governed duty counts in the week of its local start date,
# including Ed3 duties in the first week and certificate days.
weeks = [datetime.date(2026,10,12), datetime.date(2026,10,19), datetime.date(2026,10,26),
         datetime.date(2026,11,2)]
drv_week_drive = collections.defaultdict(int)
drv_week_last  = {}
for d in sorted(gov.values(), key=lambda x: x.su):
    wm = wk_mon(d.ldate)
    drv_week_drive[(d.driver, wm)] += d.driving
    drv_week_last[(d.driver, wm)] = d

for drv in sorted(IN_SCOPE):
    # Week0 + Week1 pair (Ed3, 5400) using latest signed carry-over revision
    w0 = carry.get(drv)
    w1 = drv_week_drive.get((drv, weeks[0]), 0)
    if w0 is not None:
        tot = w0 + w1
        if tot > 5400:
            d = drv_week_last.get((drv, weeks[0]))
            if d is not None:
                add(d, 'FORTNIGHTLY_DRIVING', 3, 5400, tot, tot - 5400, '2.3', 'Table 2a, row 2')
    for i in range(len(weeks) - 1):
        a, b = weeks[i], weeks[i+1]
        ta = drv_week_drive.get((drv, a), 0); tb = drv_week_drive.get((drv, b), 0)
        tot = ta + tb
        if b >= ED4:
            limit, ed, table = 5280, 4, 'Table 2b, row 2'
        else:
            limit, ed, table = 5400, 3, 'Table 2a, row 2'
        if tot > limit:
            d = drv_week_last.get((drv, b))
            if d is not None:
                add(d, 'FORTNIGHTLY_DRIVING', ed, limit, tot, tot - limit, '2.3', table)

# ---------------------------------------------------- 7.1 weekly / rolling working time
def wt_of(d, ed):
    return d.driving + d.other + (d.poa if ed == 4 else 0)

# Ed3: fixed calendar week, Ed3-governed duties, limit 3600, recorded on last governed duty
# starting inside that week.
for drv in sorted(IN_SCOPE):
    for wm in weeks:
        ds = [d for d in by_drv.get(drv, []) if wk_mon(d.ldate) == wm and d.ed == 3]
        if not ds:
            continue
        tot = sum(wt_of(d, 3) for d in ds)
        if tot > 3600:
            last = max(ds, key=lambda x: x.su)
            add(last, 'ROLLING_WORKING_TIME', 3, 3600, tot, tot - 3600, '7.1', 'Table 7a, row 1')

# Ed4: rolling 7-day reference period ending on each day under test from 26 Oct to period end.
# Only Ed4-governed duties count. Addendum 01 A2: one finding per consecutive-exceedance
# episode, at the peak end-date (earliest of ties), anchored on the last Ed4 duty starting
# inside that peak window.
for drv in sorted(IN_SCOPE):
    ds = [d for d in by_drv.get(drv, []) if d.ed == 4]
    if not ds:
        continue
    totals = {}
    day = ED4
    while day <= PEND:
        lo = day - datetime.timedelta(days=6)
        inwin = [d for d in ds if lo <= d.ldate <= day]
        totals[day] = sum(wt_of(d, 4) for d in inwin)
        day += datetime.timedelta(days=1)
    # episodes of consecutive exceeding end-dates
    days = sorted(totals)
    ep = []
    for dday in days:
        if totals[dday] > 3360:
            ep.append(dday)
        else:
            if ep:
                peak = max(ep, key=lambda x: (totals[x], -x.toordinal()))
                # earliest of tied highest
                best = max(totals[x] for x in ep)
                peak = min([x for x in ep if totals[x] == best])
                lo = peak - datetime.timedelta(days=6)
                inwin = [d for d in ds if lo <= d.ldate <= peak]
                if inwin:
                    last = max(inwin, key=lambda x: x.su)
                    add(last, 'ROLLING_WORKING_TIME', 4, 3360, best, best - 3360, '7.1',
                        'Table 7b, row 1', note=f'episode {ep[0]}..{ep[-1]} peak {peak}')
                ep = []
    if ep:
        best = max(totals[x] for x in ep)
        peak = min([x for x in ep if totals[x] == best])
        lo = peak - datetime.timedelta(days=6)
        inwin = [d for d in ds if lo <= d.ldate <= peak]
        if inwin:
            last = max(inwin, key=lambda x: x.su)
            add(last, 'ROLLING_WORKING_TIME', 4, 3360, best, best - 3360, '7.1',
                'Table 7b, row 1', note=f'episode {ep[0]}..{ep[-1]} peak {peak}')

json.dump(F, open('/workspace/audit/raw/_findings_all.json', 'w'), indent=1)
print('TOTAL findings:', len(F))
print(collections.Counter(f['FindingType'] for f in F))
print('total excess minutes:', sum(f['ExcessMinutes'] for f in F))
print('distinct drivers:', len({f['Driver'] for f in F}))
