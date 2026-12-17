import json, datetime, os
BASE = os.path.dirname(os.path.abspath(__file__))
cards_all = json.load(open(f'{BASE}/raw/cards_all.json'))
certs_l   = json.load(open(f'{BASE}/raw/certs.json'))
roster    = json.load(open(f'{BASE}/raw/roster.json'))
findings  = json.load(open(f'{BASE}/raw/_findings_all.json'))

cards = {}
for r in cards_all.values():
    if r['DownloadStatus'] != 'current': continue
    d = r['DutyRef']
    if d not in cards or r['Revision'] > cards[d]['Revision']: cards[d] = r
signed = {c['DutyRef']: c for c in certs_l if c['SignatureStatus']=='signed'}

out=[]
for f in findings:
    ref=f['DutyRef']
    if ref in cards:
        gov=cards[ref]['DownloadRef']
        ld=cards[ref]['StartDepotLocal'][:10]
    elif ref in signed:
        gov=signed[ref]['CertificateRef']
        ld=roster[ref]['planned_start'][:10]
    else:
        raise SystemExit('no governing record for '+ref)
    assert ld==f['ldate'], (ref,ld,f['ldate'])
    gate='KD-GATE-'+ld.replace('-','')
    f['EvidenceRefs']=f'{gov}; {gate}'
    f['govref']=gov
    out.append(f)
json.dump(out, open(f'{BASE}/raw/_findings_final.json','w'), indent=1)
print('built', len(out))
print('replacement-R govrefs used:', sorted({f['govref'] for f in out if f['govref'].endswith('R')}))
print('cert govrefs used:', sorted({f['govref'] for f in out if f['govref'].startswith('KD-MEC')}))
tot=sum(f['ExcessMinutes'] for f in out); drv=sorted({f['Driver'] for f in out})
print('findings',len(out),'excess',tot,'drivers',len(drv))
