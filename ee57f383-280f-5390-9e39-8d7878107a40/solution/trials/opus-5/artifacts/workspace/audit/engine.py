#!/usr/bin/env python3
"""WT-7 October period audit engine (Keldford, 2026-10-12..2026-11-08).

Authority order applied (field guide s.1 + BUL03 C3):
  1. WT-7 edition governing the duty (by duty start in DEPOT LOCAL time, s.1.2)
     + signed Technical Addendum 01 (Ed4, from 26 Oct)
     + signed Technical Addendum 02 (Ed4, Week 4 only, duties from 2026-11-02)
     + signed Operational Bulletin 03 (from 19 Oct / 26 Oct per clause)
     + signed prior-period carry-over schedule, latest signed revision (Rev 2 > Rev 1)
  2. Governing record for figures: current highest-revision card download; for a gap day the
     SIGNED manual entry certificate (unsigned draft governs nothing -> abstain).
  3. Roster board: whether a duty existed + attribution. Not on roster -> workshop, excluded.
  4. cal-kd-depot CONFIRMED DVSA calibration -> excluded. Cancelled -> NOT excluded.
  5. Register AuditScope == in-scope at final close.
Set aside entirely: keyed actuals, vehicle-unit summary blocks, roster export, agency
timesheets, gatehouse log (for minutes), Slack, draft memo, unsigned draft addendum,
informal waiver/pause emails, superseded revisions.
"""
import json, datetime, collections, os

BASE = os.path.dirname(os.path.abspath(__file__))
def pu(s): return datetime.datetime.fromisoformat(s.replace('Z', '+00:00'))

cards_all = json.load(open(f'{BASE}/raw/cards_all.json'))
roster    = json.load(open(f'{BASE}/raw/roster.json'))
certs_l   = json.load(open(f'{BASE}/raw/certs.json'))
scope     = json.load(open(f'{BASE}/raw/scope.json'))
carry     = json.load(open(f'{BASE}/raw/carryover.json'))
CALIB_EXCL = set(json.load(open(f'{BASE}/raw/calibration_excluded.json')))

IN_SCOPE = {d for d, s in scope.items() if s == 'in-scope'}

cards = {}
for r in cards_all.values():
    if r['DownloadStatus'] != 'current':
        continue
    d = r['DutyRef']
    if d not in cards or r['Revision'] > cards[d]['Revision']:
        cards[d] = r
signed_certs = {c['DutyRef']: c for c in certs_l if c['SignatureStatus'] == 'signed'}
draft_certs  = {c['DutyRef']: c for c in certs_l if c['SignatureStatus'] != 'signed'}

ED4 = datetime.date(2026, 10, 26)
ADD02 = datetime.date(2026, 11, 2)
BUL03_C1 = datetime.date(2026, 10, 19)
PSTART, PEND = datetime.date(2026, 10, 12), datetime.date(2026, 11, 8)

# ---------------------------------------------------------------- duty table
class D: pass
duties = {}
abstained = []
for ref, rr in roster.items():
    if ref in CALIB_EXCL:
        continue
    d = D(); d.ref = ref; d.driver = rr['driver_id']
    if ref in cards:
        c = cards[ref]
        d.src, d.govref = 'card', c['DownloadRef']
        d.su, d.eu = pu(c['StartUtc']), pu(c['EndUtc'])
        d.sl_label, d.el_label = c['StartDepotLocal'], c['EndDepotLocal']
        d.elapsed = c['ElapsedTrueMinutes']
        d.driving, d.other, d.poa = c['DrivingMinutes'], c['OtherWorkMinutes'], c['PeriodsOfAvailabilityMinutes']
        d.brk, d.drest, d.wrest = c['BreakPattern'], c['DailyRestBeforeMinutes'], c['WeeklyRestBeforeMinutes']
        d.split, d.longest = c['SplitRestBefore'], c['LongestContinuousDrivingMinutes']
        d.vehicle = c['VehicleRegistration']
        d.ldate = datetime.date.fromisoformat(c['StartDepotLocal'][:10])
    elif ref in signed_certs:
        c = signed_certs[ref]
        d.src, d.govref = 'cert', c['CertificateRef']
        # certificate day start/end = roster board planned start/end (field guide s.1).
        # Roster labels are keyed on BST all period; the depot local DATE is what we need.
        d.sl_label, d.el_label = rr['planned_start'], rr['planned_end']
        d.ldate = datetime.date.fromisoformat(rr['planned_start'][:10])
        d.su = pu(rr['planned_start']); d.eu = pu(rr['planned_end'])
        d.elapsed = int((d.eu - d.su).total_seconds() // 60)
        d.driving, d.other, d.poa = c['DeclaredDrivingMinutes'], c['DeclaredOtherWorkMinutes'], c['DeclaredPeriodsOfAvailabilityMinutes']
        d.brk, d.drest, d.wrest = c['DeclaredBreakPattern'], c['DeclaredDailyRestBeforeMinutes'], c['DeclaredWeeklyRestBeforeMinutes']
        d.split, d.longest = '', None     # no longest-continuous figure -> not tested under 3.1
        d.vehicle = rr.get('vehicle', '')
    else:
        abstained.append(ref); continue
    d.ed = 4 if d.ldate >= ED4 else 3
    duties[ref] = d

# in-scope governed duties only
gov = {k: v for k, v in duties.items() if v.driver in IN_SCOPE}

# ------------------------------------------------- working days (s.1.3 + BUL03 C1)
# A working day = opening duty (drest != 0) + any second duty same driver, same depot local
# date, with drest == 0.
byday = collections.defaultdict(list)
for d in gov.values():
    byday[(d.driver, d.ldate)].append(d)
workdays = []   # list of dicts
for (drv, ld), ds in byday.items():
    ds.sort(key=lambda x: x.su)
    openers = [x for x in ds if x.drest != 0]
    seconds = [x for x in ds if x.drest == 0]
    if len(ds) == 2 and len(openers) == 1 and len(seconds) == 1:
        workdays.append(dict(driver=drv, date=ld, legs=[openers[0], seconds[0]], split=True))
    else:
        for x in ds:
            workdays.append(dict(driver=drv, date=ld, legs=[x], split=False))
# orphan leg-2 (its leg-1 abstained on an unsigned draft cert) -> evaluated standalone
workdays.sort(key=lambda w: (w['driver'], w['date'], w['legs'][0].su))

def night_window(ed):
    return (23, 5) if ed == 4 else (0, 4)

def touches_night(d, ed):
    """Any minute of the duty from start up to (not incl.) end falls in the night window,
    measured on the TRUE depot local clock (UTC + live offset)."""
    lo, hi = night_window(ed)
    t = d.su
    while t < d.eu:
        off = 60 if t < pu('2026-10-25T01:00:00Z') else 0
        loc = t + datetime.timedelta(minutes=off)
        h = loc.hour
        inn = (h >= lo or h < hi) if lo > hi else (lo <= h < hi)
        if inn:
            return True
        t += datetime.timedelta(minutes=1)
    return False

def qualifying_break(pattern, ed, add02_unbroken_only=False):
    """Minutes of break counting toward the 45-minute requirement."""
    blocks = [int(x) for x in str(pattern).split('+') if str(x).strip().isdigit()] if pattern else []
    if add02_unbroken_only:
        # ADD02 B2: only a single unbroken block >= 45 qualifies
        return max([b for b in blocks if b >= 45], default=0)
    if ed == 3:
        return sum(b for b in blocks if b >= 15)      # any block >= 15 counts
    # Ed4: block >=30 counts in full; a 15..29 block counts only if a LATER block >=30
    tot = 0
    for i, b in enumerate(blocks):
        if b >= 30:
            tot += b
        elif b >= 15 and any(x >= 30 for x in blocks[i+1:]):
            tot += b
    return tot

json.dump({'duties': len(duties), 'gov': len(gov), 'workdays': len(workdays),
           'abstained': abstained}, open(f'{BASE}/raw/_engine_stats.json', 'w'), indent=1)
if __name__ == '__main__':
    print('governed duties (roster-backed, calibration-excluded):', len(duties))
    print('in-scope governed duties:', len(gov))
    print('working days:', len(workdays), ' split:', sum(1 for w in workdays if w['split']))
    print('abstained (unsigned draft cert only):', abstained)
