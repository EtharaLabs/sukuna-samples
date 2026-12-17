"""Derive the duty-actuals corrections register from the findings.

One record per identifier that belongs in some finding's Evidence, naming the
duty whose duty-actuals record that identifier overrode.  Temporary revisions,
Authority Variation Notices and Detachment Notices are governing provisions, not
transcription overrides, so they never appear here.
"""
import audit


def owning_duty(ident, finding, ctx, byref):
    """The duty whose duty-actuals record this identifier set a value in."""
    staff = finding["staff"]
    # A discretion report belongs to the duty it was filed against.
    if ident.startswith("CDR-"):
        for ref, reports in ctx["discretion"].items():
            for r in reports:
                if r["Report number"] == ident:
                    return ref
        return None
    # Otherwise it is the duty that carries the identifier in its evidence.
    d = byref.get((finding["ref"], staff))
    if d is not None and ident in d.evidence:
        return d.ref
    for x in ctx["duties"]:
        if x.staff == staff and ident in x.evidence:
            return x.ref
    return None


def build(ctx, findings):
    byref = {(d.ref, d.staff): d for d in ctx["duties"]}
    out = {}
    for f in findings:
        for ident in f["evidence"]:
            ref = owning_duty(ident, f, ctx, byref)
            if ref is None:
                raise AssertionError(f"no owning duty for {ident} ({f})")
            prior = out.get(ident)
            if prior and prior[0] != ref:
                raise AssertionError(f"{ident} maps to {prior[0]} and {ref}")
            out[ident] = (ref, f["staff"])
    return out


if __name__ == "__main__":
    ctx, fs = audit.run()
    recs = build(ctx, fs)
    print("CORRECTIONS:", len(recs))
    from collections import Counter

    print(Counter(k[:3] for k in recs))
    for ident, (ref, staff) in sorted(recs.items()):
        print(f"  {ident:<10} {ref:<20} {staff}")
