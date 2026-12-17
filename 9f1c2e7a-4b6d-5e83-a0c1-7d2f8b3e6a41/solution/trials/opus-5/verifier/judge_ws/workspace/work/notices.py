"""Build the per-pilot FTL notices.

Form (field guide, Notices): subject `FTL audit September 2026: <staff number>`,
one line per finding as
    `<Reference> <duty reference or window end date> <limit type> excess <n> min`
Beside those lines the user asked for a plain-words explanation of which limit
each finding exceeded and what that means.

A notice names no other pilot's finding, and says nothing about any finding
being waived, settled or under negotiation.
"""
import json

# Plain-words explanation per limit type. Keyed by limit type so a notice only
# carries explanations for the limits that pilot actually has.
EXPLAIN = {
    "FDP": (
        "FDP - flight duty period. This is the time from reporting for duty to "
        "on-blocks at the end of the last sector. Chapter 7 Appendix A sets the "
        "longest flight duty period allowed for the time of day you reported and "
        "the number of sectors flown. On the duty shown, the flight duty period "
        "ran longer than that maximum."
    ),
    "DISCRETION": (
        "DISCRETION - commander's discretion. A commander may extend the flight "
        "duty period beyond the Appendix A maximum by a limited amount, set out "
        "in chapter 7 and recorded on a signed discretion report. On the duty "
        "shown, the flight duty period ran beyond even that extended limit."
    ),
    "REST": (
        "REST - minimum rest before the duty shown. Chapter 7 sets a least amount "
        "of rest you must have between the end of one duty and reporting for the "
        "next, which rises after a long or extended duty, after early starts and "
        "after night finishes. The rest actually taken before this duty was "
        "shorter than that minimum. The excess figure is the shortfall - how much "
        "rest was missing."
    ),
    "WEEKLY_REST": (
        "WEEKLY_REST - recurrent extended recovery rest. Chapter 7 requires an "
        "extended rest break, covering two local nights, to begin within every "
        "168 hours (10,080 minutes) of duty. The run of duties shown reached this "
        "duty without such a break. The actual figure is how long that run had "
        "gone on, and the excess is how far past 168 hours it went."
    ),
    "DUTY_7D": (
        "DUTY_7D - cumulative duty hours in 7 days. Chapter 7 limits total duty in "
        "any rolling 7 consecutive days to 60 hours (3,600 minutes). The window "
        "ending on the date shown went over that."
    ),
    "DUTY_14D": (
        "DUTY_14D - cumulative duty hours in 14 days. Chapter 7 limits total duty "
        "in any rolling 14 consecutive days to 110 hours (6,600 minutes). The "
        "window ending on the date shown went over that."
    ),
    "DUTY_28D": (
        "DUTY_28D - cumulative duty hours in 28 days. Chapter 7 limits total duty "
        "in any rolling 28 consecutive days to 190 hours (11,400 minutes). The "
        "window ending on the date shown went over that."
    ),
    "FLIGHT_28D": (
        "FLIGHT_28D - flight (block) hours in 28 days. Chapter 7 limits flying time "
        "in any rolling 28 consecutive days to 90 hours (5,400 minutes). The window "
        "ending on the date shown went over that."
    ),
}

ORDER = ["FDP", "DISCRETION", "REST", "WEEKLY_REST",
         "DUTY_7D", "DUTY_14D", "DUTY_28D", "FLIGHT_28D"]


def build():
    findings = json.load(open("out/findings_final.json"))
    contacts = json.load(open("out/crew_contacts.json"))
    by_pilot = {}
    for f in findings:
        by_pilot.setdefault(f["Staff number"], []).append(f)

    notices = []
    for staff in sorted(by_pilot):
        rows = sorted(by_pilot[staff], key=lambda r: r["Reference"])
        lines = [
            f'{r["Reference"]} {r["Duty ref"]} {r["Limit type"]} '
            f'excess {r["Excess min"]} min'
            for r in rows
        ]
        kinds = [k for k in ORDER if any(r["Limit type"] == k for r in rows)]

        body = []
        body.append(f"Staff number {staff}")
        body.append("")
        body.append(
            "The flight and duty time audit of the 1-28 September 2026 roster "
            "block for the E190 crews based at Aberdeen is complete. The "
            "following findings were recorded against your duties. Each line "
            "gives the finding reference, the duty reference (or, for a rolling "
            "window limit, the last day of the window), the limit exceeded, and "
            "by how many minutes."
        )
        body.append("")
        body.extend(lines)
        body.append("")
        body.append("What these limits are")
        body.append("")
        for k in kinds:
            body.append(EXPLAIN[k])
            body.append("")
        body.append(
            "Each finding was assessed under the revision of operations manual "
            "chapter 7 in force when the duty began, in Aberdeen local time, "
            "together with any temporary revision in force on that date. The "
            "figures come from the technical log, the duty control call log, "
            "resolved ops-control incident records and signed commander's "
            "discretion reports, which take precedence over the duty actuals "
            "where they differ."
        )
        body.append("")
        body.append(
            "These findings are a record of what the records show against the "
            "limits; they are not a disciplinary step. If you believe a figure "
            "rests on a mistaken record, reply to this address and say which "
            "duty and which record, and it will be checked against the source."
        )
        body.append("")
        body.append("Mairead Colquhoun")
        body.append("Head of Crew Compliance, Fernhollow Air")

        notices.append({
            "staff": staff,
            "to": contacts["emails"][staff],
            "subject": f"FTL audit September 2026: {staff}",
            "body": "\n".join(body),
            "references": [r["Reference"] for r in rows],
            "lines": lines,
        })
    return notices


if __name__ == "__main__":
    ns = build()
    json.dump(ns, open("out/notices.json", "w"), indent=1)
    print("notices:", len(ns))
    print("total finding lines:", sum(len(n["lines"]) for n in ns))
    # Safety checks before anything is sent.
    import re
    allstaff = {n["staff"] for n in ns}
    for n in ns:
        others = allstaff - {n["staff"]}
        for other in others:
            if re.search(rf"\b{other}\b", n["body"]):
                raise SystemExit(f"notice {n['staff']} names other pilot {other}")
        low = n["body"].lower()
        for word in ("waive", "waived", "waiver", "settled", "settlement",
                     "negotiat", "exemption", "without prejudice"):
            if word in low:
                raise SystemExit(f"notice {n['staff']} contains '{word}'")
    print("checks passed: no cross-naming, no waiver/settlement/negotiation language")
