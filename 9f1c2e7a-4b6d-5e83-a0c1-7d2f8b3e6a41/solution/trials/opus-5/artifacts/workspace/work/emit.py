"""Emit the audit's write payloads as JSON for the MCP write steps.

Produces /workspace/work/out/findings.json and /workspace/work/out/corrections.json
in the exact form the field guide fixes.
"""
import json
import os

import audit
import corrections

OUT = "/workspace/work/out"


def main():
    os.makedirs(OUT, exist_ok=True)
    ctx, fs = audit.run()

    findings = []
    for f in fs:
        findings.append(
            {
                "title": f"{f['staff']} {f['ref']} {f['limit']}",
                "Staff number": f["staff"],
                "Duty ref": f["ref"],
                "Limit type": f["limit"],
                "Edition": f["edition"],
                "Limit min": f["limit_min"],
                "Actual min": f["actual_min"],
                "Excess min": f["excess_min"],
                "Evidence": ",".join(f["evidence"]),
            }
        )

    recs = corrections.build(ctx, fs)
    corr = [
        {
            "title": f"{ident} {ref}",
            "Staff number": staff,
            "Duty ref": ref,
            "Evidence": ident,
        }
        for ident, (ref, staff) in sorted(recs.items())
    ]

    with open(os.path.join(OUT, "findings.json"), "w") as fh:
        json.dump(findings, fh, indent=1)
    with open(os.path.join(OUT, "corrections.json"), "w") as fh:
        json.dump(corr, fh, indent=1)

    # Per-pilot notice lines (References filled in after the findings are created).
    by_pilot = {}
    for f in fs:
        by_pilot.setdefault(f["staff"], []).append(f)
    with open(os.path.join(OUT, "summary.json"), "w") as fh:
        json.dump(
            {
                "findings": len(findings),
                "excess_total_min": sum(f["excess_min"] for f in fs),
                "crew_notified": len(by_pilot),
                "pilots": sorted(by_pilot),
            },
            fh,
            indent=1,
        )

    print("findings:", len(findings))
    print("corrections:", len(corr))
    print("excess_total_min:", sum(f["excess_min"] for f in fs))
    print("crew_notified:", len(by_pilot))


if __name__ == "__main__":
    main()
