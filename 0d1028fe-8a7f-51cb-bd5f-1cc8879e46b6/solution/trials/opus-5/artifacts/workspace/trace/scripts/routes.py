#!/usr/bin/env python3
"""Build, for each implicated batch, one route back to a goods receipt of the lot."""
import sys, re, json
sys.path.insert(0, '/workspace/trace/scripts')
import trace as T

FILL = {(f['tub'], f['filled']): f for f in T.tubs}

def tub_leg(tub, filled):
    """Describe a tub fill and the way back from it to a goods receipt."""
    f = FILL[(tub, filled)]
    legs = []
    cur = f
    while True:
        if cur['grn']:
            legs.append(f"{cur['tub']} (fill {cur['filled']}) <- goods receipt {cur['grn']}")
            break
        src = cur['decanted_from']
        par = T.fill_at(src, cur['_filled'])
        legs.append(f"{cur['tub']} (fill {cur['filled']}) <- decanted from {src}")
        if par is None:
            break
        cur = par
    return legs

def route(run, seen=None, depth=0):
    seen = seen or set()
    if run in seen or depth > 15:
        return [f"{run}: (route continues as given for another batch)"]
    seen = seen | {run}
    why = T.impl_runs.get(run)
    if why is None:
        return []
    out = [f"{run} <- {why}"]

    m = re.match(r"tub (TUB-\d+) \(fill of ([^,]+), GRN ([^)]+)\)", why)
    if m:
        out += ['    ' + l for l in tub_leg(m.group(1), m.group(2))]
        return out

    m = re.match(r"AL-3 4\.3: unaccounted (TUB-\d+)", why)
    if m:
        tub = m.group(1)
        fills = [k for k in FILL if k[0] == tub and T.fkey(FILL[k]) in T.impl_fills]
        if fills:
            out += ['    ' + l for l in tub_leg(*sorted(fills)[-1])]
        return out

    m = re.match(r"rework off pallet (PAL-\d+) carrying (\S+)", why)
    if m:
        for b in m.group(2).split('/'):
            out += ['    ' + l for l in route(b, seen, depth + 1)]
        return out

    m = re.match(r"carry-over on line \S+ from (\S+)", why)
    if m:
        out += ['    ' + l for l in route(m.group(1), seen, depth + 1)]
        return out

    m = re.match(r"(BL-\d+|FB-\d+) on posted ticket", why)
    if m:
        out += ['    ' + l for l in route(m.group(1), seen, depth + 1)]
        return out
    return out

if __name__ == '__main__':
    batches = sorted(k for k in T.impl_runs if k.startswith('FB-'))
    res = {b: route(b) for b in batches}
    json.dump(res, open('/workspace/trace/raw/routes.json', 'w'), indent=1)
    for b in batches:
        print(f"--- {b}")
        for l in res[b]:
            print('   ', l)
