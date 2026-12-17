#!/usr/bin/env python3
"""TR-2026-031 trace engine. AL-3 implication + SOP-CD-2 carry-over + SOP-ST-5 units."""
import json, re
from datetime import datetime, timezone, timedelta

D = '/workspace/trace/raw/'

def ts(s):
    """Parse a timestamp with explicit Z or numeric offset -> aware UTC datetime."""
    if s is None: return None
    s = s.strip()
    m = re.match(r'^(\d{4})-(\d{2})-(\d{2})(?:[T ](\d{2}):(\d{2})(?::(\d{2}))?)?(Z|[+-]\d{2}:\d{2})?$', s)
    if not m: raise ValueError(s)
    Y,Mo,Dy = int(m.group(1)),int(m.group(2)),int(m.group(3))
    H = int(m.group(4) or 0); Mi = int(m.group(5) or 0); Se = int(m.group(6) or 0)
    off = m.group(7)
    dt = datetime(Y,Mo,Dy,H,Mi,Se)
    if off in (None,'Z'):
        return dt.replace(tzinfo=timezone.utc)
    sign = 1 if off[0]=='+' else -1
    oh,om = int(off[1:3]), int(off[4:6])
    return (dt - sign*timedelta(hours=oh,minutes=om)).replace(tzinfo=timezone.utc)

CUTOVER = ts('2026-11-05T00:00Z')   # SOP-CD-2 Rev7 / SOP-ST-5 Rev3 in force

# ---------------- reference data (from the registers) ----------------
# Goods receipts: GRN -> (supplier, lot, received date, received kg, sack kg or None)
GRN = {
 'GRN-82737':('Calloway Seasonings','CS-24578','2026-10-18',250,25),
 'GRN-28882':('Dunmere Ingredients','DI-29551','2026-10-25',200,25),
 'GRN-48680':('Harrowgate Spice','HS-28844','2026-10-30',200,25),
 'GRN-92422':('Harrowgate Spice','HS-24871','2026-10-13',200,25),
 'GRN-32891':('Dunmere Ingredients','HS-24817','2026-10-24',150,25),
 'GRN-50700':('Harrowgate Spice','HS-24817','2026-10-28',300,20),
 'GRN-85070':('Harrowgate Spice','HS-24817','2026-11-05',150,None),
 'GRN-87291':('Harrowgate Spice','HS-24817-2','2026-10-15',50,20),
 'GRN-69143':('Calloway Seasonings','CS-28886','2026-11-07',100,25),
 'GRN-88593':('Calloway Seasonings','CS-28663','2026-10-21',33,25),
 'GRN-49514':('Harrowgate Spice','SP-4504-3','2026-11-04',100,None),
 'GRN-12906':('Harrowgate Spice','HG-4504-D','2026-11-03',50,None),
}
# AL-3 s1: lot = supplier + lot code. Supplier addendum SN-0412 (msg-kf-001) + COA-49514:
#   HS-24817-2 is the same lot; SP-4504-3 (GRN-49514) is a repacked part of parent HS-24817.
LOT_GRNS = {'GRN-50700','GRN-85070','GRN-87291','GRN-49514','GRN-12906'}  # GRN-12906 added per SN-0412 addendum, msg-kf-044 (2026-11-12T07:10Z)

def sack_kg(grn):
    """SOP-ST-5 s3: bag = sack kg on the receipt; default 25 kg under Rev3,
    15 kg for receipts booked in before 5 Nov 2026 (Rev2)."""
    sup,lot,recv,kg,sk = GRN[grn]
    if sk is not None: return sk
    return 25 if ts(recv) >= CUTOVER else 15

TARE = {'Small bin':2,'Large bin':3}

# ---------------- load registers ----------------
tubs = json.load(open(D+'tubs_all.json'))          # list of fills
tickets = json.load(open(D+'tickets_all.json'))
runs = json.load(open(D+'runs_all.json'))
cds = json.load(open(D+'cleandowns_all.json'))
pallets = json.load(open(D+'pallets_all.json'))
writeoffs = json.load(open(D+'writeoffs_all.json'))

for t in tubs: t['_filled'] = ts(t['filled'])
for r in runs: r['_start'], r['_end'] = ts(r['start']), ts(r['end'])
for c in cds: c['_fin'] = ts(c['finished'])
for k in tickets: k['_w'] = ts(k['w'])

RUN = {r['run']: r for r in runs}

def fill_at(tubno, when):
    """SOP-ST-5 s8: a tub number means the latest fill of that number filled at or before `when`."""
    cand = [t for t in tubs if t['tub']==tubno and t['_filled'] <= when]
    return max(cand, key=lambda t: t['_filled']) if cand else None

def tub_grn(fill):
    """SOP-ST-5 s2: a decanted tub carries the GRN of the tub it came from."""
    seen=set()
    f=fill
    while f is not None:
        if f['tub'] in seen: return None
        seen.add(f['tub'])
        if f['grn']: return f['grn']
        if not f['decanted_from']: return None
        f = fill_at(f['decanted_from'], f['_filled'])
    return None

# ---------------- ticket corrections (SOP-ST-5 s5) ----------------
SHIFT_LEADS = {   # user id -> (name, authority from, authority until)
 'usr-7419':('Ines Halloran', None, None),
 'usr-2084':('Dev Okafor',    None, ts('2026-11-11T00:00Z')),   # steps down
 'usr-6351':('Ruth Penhale',  None, None),
 'usr-8832':('Owen Briers',   ts('2026-11-07T00:00Z'), None),   # appointed
 'usr-4192':('Priya Nair',    ts('2026-11-08T00:00Z'), None),   # retroactive rota filing, Teams 2026-11-12T07:15Z
}
def has_authority(uid, when):
    if uid not in SHIFT_LEADS: return False
    name, frm, until = SHIFT_LEADS[uid]
    if frm is not None and when < frm: return False
    if until is not None and when >= until: return False
    return True

comments = json.load(open(D+'comments.json'))   # [{ticket, id, author, created, text}]

# What each comment asserts, read by hand from its text (field -> value).
# 'src' = corrected source, 'q'/'u' = corrected quantity/unit.
ASSERTS = {
 ('ST-58648','2026-11-02T22:00:00Z'):      {'q':4,'u':'kg'},
 ('ST-75484','2026-11-04T14:40:00Z'):      {'src':'TUB-3897'},
 ('ST-75484','2026-11-04T18:40:00Z'):      {'src':'BL-263'},
 ('ST-47075','2026-11-05T11:00:00Z'):      {'src':'TUB-8519'},
 ('ST-47075','2026-11-05T15:00:00Z'):      {'src':'TUB-2061'},
 ('ST-20568','2026-11-05T18:00:00Z'):      {'src':'TUB-3897'},
 ('ST-79789','2026-11-07T00:30:00+01:00'): {'src':'TUB-3897'},
 ('ST-50238','2026-11-06T22:44:00Z'):      {'src':'TUB-3897'},
 ('ST-93286','2026-11-08T14:30:00Z'):      {'q':5,'u':'kg'},
 ('ST-62341','2026-11-08T18:00:00Z'):      {'src':'TUB-2061'},
 ('ST-29492','2026-11-11T00:30:00+01:00'): {'src':'TUB-2061'},
 ('ST-83916','2026-11-09T19:00:00Z'):      {'q':3,'u':'kg'},
 ('ST-72266','2026-11-11T11:00:00Z'):      {'src':'TUB-3897'},
 ('ST-21596','2026-11-09T19:00:00Z'):      {'src':'TUB-2061'},
 ('ST-34859','2026-11-09T19:30:00Z'):      {'src':'TUB-2061'},
 ('ST-34859','2026-11-09T23:30:00Z'):      {'q':4,'u':'kg'},
 ('ST-65289','2026-11-10T01:44:00Z'):      {'src':'TUB-1206'},
 ('ST-83925','2026-11-11T01:40:00Z'):      {'src':'TUB-3897'},
}

def apply_corrections(tk):
    """SOP-ST-5 s5: each field amended independently; latest valid comment in UTC governs
    that field; a comment counts only if its author held shift-lead authority when posted."""
    src, qty, unit = tk['src'], tk['q'], tk['u']
    notes = []
    cs = sorted([c for c in comments if c['ticket']==tk['no']], key=lambda c: ts(c['created']))
    for c in cs:
        when = ts(c['created'])
        who = SHIFT_LEADS.get(c['author'],(c['author'],None,None))[0]
        a = ASSERTS.get((c['ticket'], c['created']), {})
        if not has_authority(c['author'], when):
            notes.append(f"IGNORED {tk['no']} | {who} @ {c['created']} (no shift-lead authority) | asserted {a}")
            continue
        if 'src' in a: src = a['src']
        if 'q' in a:   qty, unit = a['q'], a['u']
        notes.append(f"APPLIED {tk['no']} | {who} @ {c['created']} | {a} -> src={src} q={qty}{unit}")
    return src, qty, unit, notes

CORR, CORR_NOTES = {}, []
for tk in tickets:
    s,q,u,n = apply_corrections(tk)
    CORR[tk['no']] = dict(src=s,q=q,u=u)
    CORR_NOTES += n

def kg_of(tk, grn_for_bag):
    """SOP-ST-5 s3: kg / g / bag -> net kg."""
    c = CORR[tk['no']]
    q,u = c['q'], c['u']
    if u=='kg': return float(q)
    if u=='g':  return float(q)/1000.0
    if u=='bag':
        sk = sack_kg(grn_for_bag) if grn_for_bag else 25
        return float(q)*sk
    raise ValueError(u)

# ---------------- which tub fills are implicated (AL-3 2.1, 2.2) ----------------
impl_fills = set()   # keys: (tub, filled iso)
def fkey(f): return (f['tub'], f['filled'])
changed=True
for f in tubs:
    if f['grn'] in LOT_GRNS: impl_fills.add(fkey(f))
while changed:
    changed=False
    for f in tubs:
        if fkey(f) in impl_fills or not f['decanted_from']: continue
        par = fill_at(f['decanted_from'], f['_filled'])
        if par is not None and fkey(par) in impl_fills:
            impl_fills.add(fkey(f)); changed=True

# ---------------- clean-down validation (SOP-CD-2) ----------------
def validates(c):
    """Rev7 from 5 Nov: Total protein covers all; allergen-specific covers that allergen.
       Rev6 before:     only Total protein validates."""
    if c['result']!='Pass': return False
    rev7 = c['_fin'] >= CUTOVER
    test = c['swab_test']
    if test=='Total protein': return True
    if rev7 and test=='Sesame': return True      # the allergen in question
    return False

def line_validated_between(line, t_end, t_start):
    """SOP-CD-2 s5/s6: clean-downs in [t_end, t_start], UTC order; a Fail kills earlier Passes;
       after a Fail only a Total protein Pass strictly later validates."""
    gap = sorted([c for c in cds if c['line']==line and t_end <= c['_fin'] <= t_start], key=lambda c: c['_fin'])
    last_fail = None
    for c in gap:
        if c['result']=='Fail': last_fail = c['_fin']
    for c in gap:
        if last_fail is not None:
            if c['_fin'] <= last_fail: continue
            if c['swab_test']!='Total protein' or c['result']!='Pass': continue
            return True, c
        if validates(c): return True, c
    return False, None


# ---------------- propagate implication over runs (AL-3 2.3-2.6) ----------------
impl_runs = {}   # run -> reason string
def posted(tk): return tk['st']=='Posted'

def run_inputs(run):
    return [tk for tk in tickets if tk['run']==run and posted(tk)]

def iterate(unposted_as_posted=()):
    impl = {}
    def is_posted(tk): return tk['st']=='Posted' or tk['no'] in unposted_as_posted
    changed=True
    while changed:
        changed=False
        # 2.3 / 2.4 direct ingredients
        for r in runs:
            if r['run'] in impl: continue
            for tk in tickets:
                if tk['run']!=r['run'] or not is_posted(tk): continue
                src = CORR[tk['no']]['src']
                why=None
                if src.startswith('TUB-'):
                    f = fill_at(src, tk['_w'])
                    if f is not None and fkey(f) in impl_fills:
                        why=f"tub {src} (fill of {f['filled']}, GRN {tub_grn(f)}) on posted ticket {tk['no']}"
                elif src.startswith('BL-') or src.startswith('FB-'):
                    if src in impl: why=f"{src} on posted ticket {tk['no']}"
                elif src.startswith('PAL-'):
                    # SOP-ST-5 s3: a rework ticket naming a pallet puts every batch on it into the run
                    bs = [b.strip() for b in pallets[src]['batch'].split(',')] if src in pallets else []
                    hit = [b for b in bs if b in impl]
                    if hit: why=f"rework off pallet {src} carrying {'/'.join(hit)} on posted ticket {tk['no']}"
                if why:
                    impl[r['run']]=why; changed=True; break
        # 2.5 carry-over
        for r in sorted(runs, key=lambda x:x['_start']):
            if r['run'] in impl: continue
            prev=[x for x in runs if x['line']==r['line'] and x['_end']<=r['_start'] and x['run']!=r['run']]
            if not prev: continue
            p=max(prev,key=lambda x:x['_end'])
            if p['run'] in impl:
                okclean,c = line_validated_between(r['line'], p['_end'], r['_start'])
                if not okclean:
                    impl[r['run']]=f"carry-over on line {r['line']} from {p['run']} (no validated clean-down between)"
                    changed=True
    return impl

impl_runs = iterate()
# seed 4.3 presumptions then re-propagate
PRESUMED = None
def iterate_with_43(unposted_as_posted=()):
    global PRESUMED
    base = iterate(unposted_as_posted)
    # compute presumptions (needs CORR only, independent of run implication)
    pres = presumed_blends()
    PRESUMED = pres
    seeds = {}
    for tub,(sf,bl,f,l) in pres.items():
        for b in bl: seeds[b]=f"AL-3 4.3: unaccounted {tub} (shortfall {sf:+.0f} kg) presumed into {b}"
    if not seeds: return base
    impl = dict(base)
    for k,v in seeds.items(): impl.setdefault(k,v)
    # re-run propagation with these seeds held fixed
    def is_posted(tk): return tk['st']=='Posted' or tk['no'] in unposted_as_posted
    changed=True
    while changed:
        changed=False
        for r in runs:
            if r['run'] in impl: continue
            for tk in tickets:
                if tk['run']!=r['run'] or not is_posted(tk): continue
                src = CORR[tk['no']]['src']; why=None
                if src.startswith('TUB-'):
                    f = fill_at(src, tk['_w'])
                    if f is not None and fkey(f) in impl_fills:
                        why=f"tub {src} (fill of {f['filled']}) on posted ticket {tk['no']}"
                elif src.startswith(('BL-','FB-')):
                    if src in impl: why=f"{src} on posted ticket {tk['no']}"
                elif src.startswith('PAL-'):
                    bs=[b.strip() for b in pallets[src]['batch'].split(',')] if src in pallets else []
                    hit=[b for b in bs if b in impl]
                    if hit: why=f"rework off pallet {src} carrying {'/'.join(hit)} on posted ticket {tk['no']}"
                if why: impl[r['run']]=why; changed=True; break
        for r in sorted(runs,key=lambda x:x['_start']):
            if r['run'] in impl: continue
            prev=[x for x in runs if x['line']==r['line'] and x['_end']<=r['_start'] and x['run']!=r['run']]
            if not prev: continue
            p=max(prev,key=lambda x:x['_end'])
            if p['run'] in impl:
                ok,c=line_validated_between(r['line'],p['_end'],r['_start'])
                if not ok:
                    impl[r['run']]=f"carry-over on line {r['line']} from {p['run']} (no validated clean-down between)"
                    changed=True
    return impl


# ---------------- AL-3 4.2 / 4.3 tub reconciliation ----------------
def tub_report():
    rows=[]
    for f in tubs:
        if fkey(f) not in impl_fills: continue
        grn = tub_grn(f)
        filled = f['filled_kg']
        # decants out of this fill
        dec_out=0.0
        for g in tubs:
            if g['decanted_from']==f['tub']:
                par = fill_at(g['decanted_from'], g['_filled'])
                if par is not None and fkey(par)==fkey(f): dec_out += g['filled_kg']
        # posted draws charged to this fill
        draws=0.0; dlist=[]
        for tk in tickets:
            if not posted(tk): continue
            src=CORR[tk['no']]['src']
            if not src.startswith('TUB-') or src!=f['tub']: continue
            if fkey(fill_at(src, tk['_w']) or {}) != fkey(f): continue
            k=kg_of(tk, grn); draws+=k; dlist.append((tk['no'],k,tk['w']))
        wo=0.0
        for w in writeoffs:
            if w['tub']!=f['tub']: continue
            when=ts(w['date']+'T23:59Z')
            par=fill_at(w['tub'], when)
            if par is not None and fkey(par)==fkey(f): wo+=w['kg']
        net = 0.0 if f['status']=='Empty' else (f['stores_count'] - TARE[f['bin']])
        if f['status']=='Empty': net=0.0
        expected = filled - dec_out - draws - wo
        rows.append(dict(tub=f['tub'],filled_at=f['filled'],grn=grn,bin=f['bin'],status=f['status'],
                         filled_kg=filled,decanted_out=dec_out,draws=draws,draw_list=dlist,
                         writeoff=wo,count=f['stores_count'],net=net,expected=expected,
                         shortfall=expected-net))
    return rows


# ---------------- AL-3 4.3: unaccounted tubs are presumed into blends ----------------
RECIPE = {
 'Tikka base':['Garlic granules','Ground cumin','Garam masala'],
 'Chilli base':['Smoked paprika','Ground cumin','Chipotle flakes'],
 'Ragu base':['Smoked paprika','Garlic granules','Onion powder'],
 'Korma base':['Garlic granules','Onion powder','Garam masala'],
 'Soup base':['Garlic granules','Ground cumin','Onion powder'],
}
def presumed_blends():
    """A tub with shortfall > 2 kg is presumed to have gone into every blend whose recipe
    uses the tub's ingredient and whose blend-room start lies between the tub's first and
    last posted draw (both included)."""
    out={}
    for r in tub_report():
        if r['shortfall'] <= 2: continue
        if not r['draw_list']:
            out[r['tub']]=(r['shortfall'],[],None,None); continue
        times=sorted(ts(d[2]) for d in r['draw_list'])
        first,last=times[0],times[-1]
        fill=[f for f in tubs if f['tub']==r['tub'] and f['filled']==r['filled_at']][0]
        ing=fill['ingredient']
        bl=[]
        for run in runs:
            if run['line']!='BR': continue
            if ing not in RECIPE.get(run['product'],[]): continue
            if first <= run['_start'] <= last: bl.append(run['run'])
        out[r['tub']]=(r['shortfall'],sorted(bl),first,last)
    return out

impl_runs = iterate_with_43()

if __name__=='__main__':
    print('=== implicated goods receipts ===')
    for g in sorted(LOT_GRNS): print(' ',g,GRN[g], 'sack',sack_kg(g))
    print('\n=== implicated tub fills ===')
    for f in sorted(tubs,key=lambda x:x['_filled']):
        if fkey(f) in impl_fills:
            print(f"  {f['tub']} filled {f['filled']} grn={tub_grn(f)} dec_from={f['decanted_from']} status={f['status']} count={f['stores_count']} bin={f['bin']}")
    print('\n=== ticket corrections ===')
    for n in CORR_NOTES: print('  ',n)
    print('\n=== tub reconciliation (AL-3 4.2) ===')
    tot_used=0.0
    for r in tub_report():
        print(f"  {r['tub']} @{r['filled_at']} grn={r['grn']} filled={r['filled_kg']} dec_out={r['decanted_out']} draws={r['draws']} wo={r['writeoff']} count={r['count']} net={r['net']} expected={r['expected']} shortfall={r['shortfall']:+.2f}")
        for d in r['draw_list']: print('        draw',d)
    print('\n=== implicated runs ===')
    for k in sorted(impl_runs, key=lambda x:(RUN[x]['_start'],x)):
        print(f"  {k} [{RUN[k]['line']}] {RUN[k]['start']} :: {impl_runs[k]}")
    fb=[k for k in impl_runs if k.startswith('FB-')]
    print('\nbatches implicated:',len(fb))
    print(', '.join(sorted(fb)))
