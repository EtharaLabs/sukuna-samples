"""Self-consistency checks over the computed findings before anything is written."""
import datetime as dt
from collections import Counter, defaultdict

import audit
from model import BLOCK_END, BLOCK_START
from sources import mins, to_local

LIMITS = {
    "FDP", "DISCRETION", "REST", "WEEKLY_REST",
    "DUTY_7D", "DUTY_14D", "DUTY_28D", "FLIGHT_28D",
}
CUMULATIVE = {"DUTY_7D", "DUTY_14D", "DUTY_28D", "FLIGHT_28D"}


def main():
    ctx, fs = audit.run()
    byref = {(d.ref, d.staff): d for d in ctx["duties"]}
    problems = []

    # 1. shape of every finding
    for f in fs:
        if f["limit"] not in LIMITS:
            problems.append(f"bad limit type {f['limit']}")
        # REST is a shortfall (limit - actual); every other limit is an overrun.
        expect = (
            f["limit_min"] - f["actual_min"]
            if f["limit"] == "REST"
            else f["actual_min"] - f["limit_min"]
        )
        if f["excess_min"] != expect:
            problems.append(f"{f['staff']} {f['ref']} {f['limit']}: excess mismatch")
        if f["excess_min"] <= 0:
            problems.append(f"{f['staff']} {f['ref']} {f['limit']}: non-positive excess")
        if f["edition"] not in ("Rev 13", "Rev 14"):
            problems.append(f"{f['staff']} {f['ref']}: bad edition {f['edition']}")
        for e in f["evidence"]:
            if not (e.startswith(("TL-", "CDR-", "VN-", "PFH"))):
                problems.append(f"{f['staff']} {f['ref']}: odd evidence {e}")
            if e.startswith(("TR-", "AVN-", "DN-")):
                problems.append(f"{f['staff']} {f['ref']}: manual provision in evidence {e}")

    # 2. one cumulative finding per pilot per limit
    cc = Counter((f["staff"], f["limit"]) for f in fs if f["limit"] in CUMULATIVE)
    for (staff, lim), n in cc.items():
        if n > 1:
            problems.append(f"{staff} {lim}: {n} cumulative findings (expected 1)")

    # 3. one finding per duty per limit type
    dd = Counter((f["staff"], f["ref"], f["limit"]) for f in fs)
    for k, n in dd.items():
        if n > 1:
            problems.append(f"{k}: duplicated finding x{n}")

    # 4. FDP and DISCRETION are mutually exclusive on a duty
    per_duty = defaultdict(set)
    for f in fs:
        per_duty[(f["staff"], f["ref"])].add(f["limit"])
    for k, lims in per_duty.items():
        if {"FDP", "DISCRETION"} <= lims:
            problems.append(f"{k}: both FDP and DISCRETION")

    # 5. duty-referenced findings must report inside the block
    for f in fs:
        if f["limit"] in CUMULATIVE:
            day = dt.date.fromisoformat(f["ref"])
            if not (BLOCK_START <= day <= BLOCK_END):
                problems.append(f"{f['staff']} {f['limit']}: window end {day} outside block")
            continue
        d = byref.get((f["ref"], f["staff"]))
        if d is None:
            problems.append(f"{f['staff']} {f['ref']}: no such duty")
            continue
        rep = d.eff_report if d.is_fdp else d.duty_start
        day = to_local(rep).date()
        if not (BLOCK_START <= day <= BLOCK_END):
            problems.append(f"{f['staff']} {f['ref']} {f['limit']}: reports {day} outside block")

    # 6. every in-scope pilot's duties were considered
    staff_with = {f["staff"] for f in fs}
    print("pilots with findings:", len(staff_with), "of", len(ctx["in_scope"]))
    print("no findings:", sorted(ctx["in_scope"] - staff_with))

    # 7. evidence identifiers must exist in the sources
    tl_ids = set(ctx["techlogs"])
    vn_ids = {v["id"] for v in ctx["calllog"].values()}
    cdr_ids = {r["Report number"] for rs in ctx["discretion"].values() for r in rs}
    cdr_ids.update(["CDR-3644", "CDR-7842", "CDR-4023"])  # mailbox-received reports
    pfh_ids = {i["id"] for i in audit.resolve.INCIDENTS}
    for f in fs:
        for e in f["evidence"]:
            pool = (tl_ids if e.startswith("TL-") else
                    vn_ids if e.startswith("VN-") else
                    cdr_ids if e.startswith("CDR-") else pfh_ids)
            if e not in pool:
                problems.append(f"{f['staff']} {f['ref']}: unknown evidence {e}")
            if e.startswith("TL-") and ctx["techlogs"][e]["superseded"]:
                problems.append(f"{f['staff']} {f['ref']}: superseded page {e}")
            if e.startswith("PFH"):
                inc = next(i for i in audit.resolve.INCIDENTS if i["id"] == e)
                if inc["status"] != "resolved" or not inc["confirmed"]:
                    problems.append(f"{f['staff']} {f['ref']}: unconfirmed incident {e}")

    print()
    print("TOTAL FINDINGS:", len(fs))
    print(Counter(f["limit"] for f in fs))
    print("excess total:", sum(f["excess_min"] for f in fs))
    print()
    if problems:
        print(f"!! {len(problems)} PROBLEMS")
        for p in problems[:40]:
            print("  -", p)
    else:
        print("All consistency checks passed.")
    return ctx, fs


if __name__ == "__main__":
    main()
