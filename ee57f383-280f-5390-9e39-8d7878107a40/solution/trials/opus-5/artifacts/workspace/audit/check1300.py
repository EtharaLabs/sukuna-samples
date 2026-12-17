import json, datetime, os
BASE=os.path.dirname(os.path.abspath(__file__))
cards_all=json.load(open(f'{BASE}/raw/cards_all.json'))
certs=json.load(open(f'{BASE}/raw/certs.json'))
roster=json.load(open(f'{BASE}/raw/roster.json'))
carry=json.load(open(f'{BASE}/raw/carryover.json'))
cards={}
for r in cards_all.values():
    if r['DownloadStatus']!='current': continue
    d=r['DutyRef']
    if d not in cards or r['Revision']>cards[d]['Revision']: cards[d]=r
signed={c['DutyRef']:c for c in certs if c['SignatureStatus']=='signed'}
DRV='BD-DRV-1300'
rows=[]
for ref,rr in roster.items():
    if rr['driver_id']!=DRV: continue
    if ref in cards:
        c=cards[ref]; ld=datetime.date.fromisoformat(c['StartDepotLocal'][:10]); dm=c['DrivingMinutes']
    elif ref in signed:
        c=signed[ref]; ld=datetime.date.fromisoformat(roster[ref]['planned_start'][:10])
        dm=585 if ref=='KD-1410-040' else c['DeclaredDrivingMinutes']
    else: continue
    rows.append((ld,ref,dm))
rows.sort()
# iso calendar weeks
wk={}
for ld,ref,dm in rows:
    k=ld.isocalendar()[:2]
    wk.setdefault(k,0); wk[k]+=dm
print('carryover prior-week total:',carry.get(DRV))
for k in sorted(wk): print(k, wk[k])
ks=sorted(wk)
print('--- consecutive pairs ---')
prior=carry.get(DRV)
if prior is not None:
    print('week0+',ks[0],prior+wk[ks[0]],'limit 5400' if ks[0][1]<=43 else '')
for a,b in zip(ks,ks[1:]):
    print(a,b,wk[a]+wk[b])
