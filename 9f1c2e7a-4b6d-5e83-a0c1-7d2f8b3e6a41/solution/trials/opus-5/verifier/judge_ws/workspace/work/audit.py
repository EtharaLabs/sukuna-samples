"""Apply the chapter 7 limits and produce the block's findings.

Limit types: FDP, DISCRETION, REST, WEEKLY_REST, DUTY_7D, DUTY_14D, DUTY_28D,
FLIGHT_28D.
"""
import datetime as dt
import json
from collections import defaultdict

import resolve
from model import BLOCK_END, BLOCK_START, REV14_START_UTC
from resolve import AVN_CAPS, effective_home_base
from sources import mins, to_local, to_utc

DAY = dt.timedelta(days=1)


# ------------------------------------------------------------------ discretion
def discretion_cap(d, ctx):
    """Maximum commander's discretion extension in minutes for this duty."""
    if d.ref in AVN_CAPS:
        return AVN_CAPS[d.ref]["cap"], AVN_CAPS[d.ref]["avn"]

    rep_local = to_local(d.eff_report)
    m = rep_local.hour * 60 + rep_local.minute

    # Rev 14 §7.4.4: no extension at all for a 05:00-05:59 report.
    if d.rev == 14 and 300 <= m <= 359:
        return 0, "7.4.4"

    if d.rev == 13:
        return 120, "7.4.1(R13)"

    cap, why = 90, "7.4.1(R14)"
    cs = d.counted_sectors
    if d.tr1401 and cs >= 4:
        cap, why = 60, "TR-14-01 7.4.5"
    if d.tr15 and cs >= 4 and (120 <= m <= 299 or 360 <= m <= 419):
        # TR-15 §7.4.6: hotel daytime split-duty break restores 60 min.
        if d.hotel_split and d.split_increase > 0:
            cap, why = 60, "TR-15 7.4.6(c) hotel carve-back"
        elif cs == 4:
            cap, why = 30, "TR-15 7.4.6(a)"
        else:
            cap, why = 0, "TR-15 7.4.6(b)"
    return cap, why


def signed_discretion(d, ctx):
    """The signed commander's discretion report for this duty, if any."""
    for rep in ctx["discretion"].get(d.ref, []):
        if rep.get("Commander signed") == "Yes":
            return rep
    return None


# ------------------------------------------------------------------- 7.7 standby
def apply_standby(d, prev, ctx):
    """7.7.3 / 7.7.4 adjustments to the Appendix A maximum."""
    if not d.is_fdp:
        return
    eff = d.appendix_max + d.split_increase

    # 7.7.4: called out from a long home standby.
    if d.callout and prev is not None and prev.is_home_sb and prev.duty_end:
        hsb = mins(prev.duty_end - prev.duty_start)
        thresh = 240 if d.tr1401 else 360
        if hsb > thresh:
            eff -= hsb - thresh
            d.notes.append(f"7.7.4 home standby {hsb}m reduces max by {hsb - thresh}")

    # 7.7.3: airport standby running directly into this FDP.  "Directly" means
    # the standby leads straight into the FDP; a full rest period in between
    # (here, anything from 8 hours) is an ordinary rest, not a combined duty.
    d.combined_asb = None
    if prev is not None and prev.is_airport_sb and prev.duty_end:
        gap = mins(d.eff_report - prev.duty_end)
        floor = rest_floor_basic(d, prev, ctx)
        if gap < floor and gap < 480:
            asb_len = mins(prev.duty_end - prev.duty_start)
            if asb_len > 240:
                eff -= asb_len - 240
            if d.rev == 14:
                from_start = mins(d.eff_report - prev.duty_start)
                eff = min(eff, 960 - from_start)
            d.combined_asb = prev
            d.notes.append(f"7.7.3 combined with airport standby {prev.ref}")
    d.eff_max_fdp = eff


def rest_floor_basic(d, prev, ctx):
    home = effective_home_base(d.staff, prev.duty_end) if prev else "ABZ"
    return 720 if (prev and prev.end_station == home) else 600


# ---------------------------------------------------------------------- 7.5 rest
def rest_chain(duties):
    """Duties that end a rest period (home standby does not) - 7.5.2."""
    return [d for d in duties if not d.is_home_sb]


def compute_rest_findings(staff, duties, ctx, findings):
    seq = sorted(duties, key=lambda x: x.duty_start or dt.datetime.min)
    resters = rest_chain(seq)
    wocl_streak = 0
    prev_for_wocl = None

    for i, d in enumerate(seq):
        prev_any = seq[i - 1] if i else None
        apply_standby(d, prev_any, ctx)

    for idx, d in enumerate(resters):
        if not d.is_fdp or not d.duty_start:
            continue
        prev = resters[idx - 1] if idx else None
        if prev is None or not prev.duty_end:
            continue
        # 7.7.3: no rest exceedance between a combined airport standby and FDP.
        if getattr(d, "combined_asb", None) is prev:
            continue

        actual = mins(d.eff_report - prev.duty_end)
        home = effective_home_base(d.staff, prev.duty_end)
        at_home = prev.end_station == home
        floor = 720 if at_home else 600
        basis = ["7.5.1"]

        rep_l = to_local(d.eff_report)
        rep_m = rep_l.hour * 60 + rep_l.minute
        early = 300 <= rep_m <= 419

        if d.rev == 14:
            # 7.5.4 consecutive early starts
            if early and prev.is_fdp and prev.eff_report:
                p_l = to_local(prev.eff_report)
                p_m = p_l.hour * 60 + p_l.minute
                if 300 <= p_m <= 419:
                    floor = max(floor, 840 if at_home else 720)
                    basis.append("7.5.4")
            # 7.5.6(a) night finish into early start
            if early and (prev.is_fdp or getattr(prev, "is_combined", False)):
                e_l = to_local(prev.duty_end)
                e_m = e_l.hour * 60 + e_l.minute
                if 0 <= e_m <= 299:
                    floor = max(floor, 840 if at_home else 720)
                    basis.append("7.5.6(a)")
            # 7.5.6(b) three or more consecutive WOCL duties
            if wocl_streak_before(d, resters, idx, ctx) >= 3:
                floor = max(floor, 2160)
                basis.append("7.5.6(b)")

        # Minimum rest is also the length of the preceding duty period (7.5.1).
        prev_len = mins(prev.duty_end - prev.duty_start)
        if getattr(prev, "combined_asb", None) is not None:
            prev_len = mins(prev.duty_end - prev.combined_asb.duty_start)
        required = max(floor, prev_len)

        # 7.5.3 rest addition after an extended FDP (Rev 14 only).
        add, add_why = rest_addition(prev, ctx)
        if d.rev == 14 and add:
            required += add
            basis.append(add_why)

        if actual < required:
            # The block's findings are those of duties reporting 1-28 September
            # base local; earlier duties only feed the rolling windows.
            if not (BLOCK_START <= to_local(d.eff_report).date() <= BLOCK_END):
                continue
            ev = rest_evidence(d, prev, ctx, add)
            findings.append(
                dict(
                    staff=staff,
                    ref=d.ref,
                    limit="REST",
                    edition=f"Rev {d.rev}",
                    limit_min=required,
                    actual_min=actual,
                    excess_min=required - actual,
                    evidence=ev,
                    why=",".join(basis),
                    sort=d.duty_start,
                )
            )


def wocl_streak_before(d, resters, idx, ctx):
    """7.5.6(b): consecutive WOCL-encroaching duties immediately before d."""
    streak = 0
    j = idx - 1
    prev_end = None
    while j >= 0:
        p = resters[j]
        if p.duty_start is None or p.duty_end is None:
            break
        if prev_end is not None:
            gap = mins(prev_end - p.duty_end)
            if gap >= 2160:
                break
        if not encroaches_wocl(p):
            break
        streak += 1
        prev_end = p.duty_start
        j -= 1
    # A rest of >= 36h immediately before d also resets the streak.
    if idx > 0:
        gap = mins(d.eff_report - resters[idx - 1].duty_end)
        if gap >= 2160:
            return 0
    return streak


def encroaches_wocl(p):
    """Any minute of [duty_start, duty_end) inside 02:00-05:59 base local."""
    if p.duty_start is None or p.duty_end is None:
        return False
    cur = to_local(p.duty_start)
    end = to_local(p.duty_end)
    while cur < end:
        day = cur.replace(hour=0, minute=0, second=0, microsecond=0)
        lo = day + dt.timedelta(hours=2)
        hi = day + dt.timedelta(hours=6)
        if cur < hi and end > lo:
            return True
        cur = day + DAY
    return False


def rest_addition(prev, ctx):
    """7.5.3: rest increase after an FDP the commander extended."""
    if not prev.is_fdp or prev.eff_onblocks is None or prev.eff_report is None:
        return 0, ""
    over = mins(prev.eff_onblocks - prev.eff_report) - prev.eff_max_fdp
    if over <= 0:
        return 0, ""
    cap, why = discretion_cap(prev, ctx)
    if cap == 0:
        return 0, ""
    rep = signed_discretion(prev, ctx)
    if not rep:
        return 0, ""
    # Beyond the permitted cap the addition is the full actual overrun.
    return (over, "7.5.3(full overrun)") if over > cap else (over, "7.5.3")


def rest_evidence(d, prev, ctx, add):
    """Time-changing records on the two duties (field guide)."""
    ev = set()
    for duty in (prev, d):
        for e in duty.evidence:
            if e.startswith("CDR-"):
                continue
            if e.startswith("TL-") and not duty.tl_changed:
                continue  # split-duty-only page
            if e.startswith("VN-") and duty.delay_mode == "a" and e == getattr(duty, "delay_ident", None):
                continue  # < 04:00 band-only delayed report
            ev.add(e)
    if add:
        rep = signed_discretion(prev, ctx)
        if rep:
            ev.add(rep["Report number"])
    return sorted(ev)


# ------------------------------------------------------------- FDP / DISCRETION
def compute_fdp_findings(staff, duties, ctx, findings):
    for d in duties:
        if not d.is_fdp or d.eff_report is None or d.eff_onblocks is None:
            continue
        rl = to_local(d.eff_report).date()
        if not (BLOCK_START <= rl <= BLOCK_END):
            continue
        actual = mins(d.eff_onblocks - d.eff_report)
        eff_max = d.eff_max_fdp
        cap, cap_why = discretion_cap(d, ctx)
        rep = signed_discretion(d, ctx)
        ev = fdp_evidence(d, ctx, rep)

        if actual <= eff_max:
            continue

        if rep and cap > 0:
            # Extension stands: exceedance only beyond max + cap.
            limit = eff_max + cap
            if actual > limit:
                findings.append(
                    dict(staff=staff, ref=d.ref, limit="DISCRETION",
                         edition=f"Rev {d.rev}", limit_min=limit,
                         actual_min=actual, excess_min=actual - limit,
                         evidence=ev, why=cap_why, sort=d.eff_report)
                )
        else:
            findings.append(
                dict(staff=staff, ref=d.ref, limit="FDP",
                     edition=f"Rev {d.rev}", limit_min=eff_max,
                     actual_min=actual, excess_min=actual - eff_max,
                     evidence=ev, why=cap_why if cap == 0 else "no signed report",
                     sort=d.eff_report)
            )


def fdp_evidence(d, ctx, rep):
    ev = set()
    for e in d.evidence:
        ev.add(e)
    # A discretion report belongs in evidence when it decides the extension
    # against the duty-actuals flag.
    reports = ctx["discretion"].get(d.ref, [])
    for r in reports:
        signed = r.get("Commander signed") == "Yes"
        if signed != d.disc_flag:
            ev.add(r["Report number"])
    if getattr(d, "combined_asb", None) is not None:
        for e in d.combined_asb.evidence:
            if e.startswith("VN-"):
                ev.add(e)
    return sorted(ev)


# -------------------------------------------------------------- 7.5.5 weekly rest
def compute_weekly_rest(staff, duties, ctx, findings):
    seq = [d for d in sorted(duties, key=lambda x: x.duty_start or dt.datetime.min)
           if d.duty_start and d.duty_end]
    if not seq:
        return
    clock_start = seq[0].duty_start
    early_count = 0
    breached = False
    prev_end = None

    for d in seq:
        report_for_rest = d.eff_report if d.is_fdp else d.duty_start
        if prev_end is not None:
            gap = mins(report_for_rest - prev_end)
            need = 2880 if (d.rev == 14 and early_count >= 3) else 2160
            if gap >= need and two_local_nights(prev_end, report_for_rest):
                clock_start = report_for_rest
                early_count = 0
                breached = False
        elapsed = mins(d.duty_end - clock_start)
        rl = to_local(report_for_rest).date()
        if elapsed > 10080 and not breached and BLOCK_START <= rl <= BLOCK_END:
            findings.append(
                dict(staff=staff, ref=d.ref, limit="WEEKLY_REST",
                     edition=f"Rev {d.rev}", limit_min=10080,
                     actual_min=elapsed, excess_min=elapsed - 10080,
                     evidence=weekly_evidence(seq, clock_start, d),
                     why="7.5.5", sort=d.duty_start)
            )
            breached = True
        if d.is_fdp:
            m = to_local(d.eff_report).hour * 60 + to_local(d.eff_report).minute
            if 300 <= m <= 419:
                early_count += 1
        prev_end = d.duty_end


def two_local_nights(start_utc, end_utc):
    """Two local nights: 8h windows wholly inside 22:00-08:00 base local."""
    s, e = to_local(start_utc), to_local(end_utc)
    nights = 0
    day = s.replace(hour=0, minute=0, second=0, microsecond=0) - DAY
    while day <= e:
        n_start = day + dt.timedelta(hours=22)
        n_end = day + dt.timedelta(hours=32)  # 08:00 next day
        if s <= n_start and e >= n_end:
            nights += 1
        else:
            lo = max(s, n_start)
            hi = min(e, n_end)
            if hi > lo and mins(hi - lo) >= 480:
                nights += 1
        day += DAY
    return nights >= 2


def weekly_evidence(seq, clock_start, d):
    ev = set()
    for x in seq:
        if x.duty_start is None or x.duty_start < clock_start or x.duty_start > d.duty_start:
            continue
        for e in x.evidence:
            if e.startswith("CDR-"):
                continue
            if e.startswith("TL-") and not x.tl_changed:
                continue
            if e.startswith("VN-"):
                if x.delay_mode == "a" and e == getattr(x, "delay_ident", None):
                    continue
                if x.asb_at_airport and e == x.asb_at_airport["id"]:
                    continue  # standby-location-only check-in
            ev.add(e)
    return sorted(ev)


# ---------------------------------------------------------- 7.6 cumulative limits
def day_minutes(d):
    """Duty minutes attributed to each base local calendar day (7.6.3)."""
    out = defaultdict(int)
    if d.duty_start is None or d.duty_end is None:
        return out
    start_l = to_local(d.duty_start)
    end_l = to_local(d.duty_end)
    raw = mins(d.duty_end - d.duty_start)

    if d.rev == 13:
        day = start_l.date()
        out[day] = raw // 4 if d.is_home_sb else raw
        return out

    cur = start_l
    while cur < end_l:
        nxt = min(end_l, (cur.replace(hour=0, minute=0, second=0, microsecond=0) + DAY))
        seg = mins(nxt - cur)
        out[cur.date()] += seg // 4 if d.is_home_sb else seg
        cur = nxt
    return out


def compute_cumulative(staff, duties, ctx, findings):
    per_day = defaultdict(int)
    flight_day = defaultdict(int)
    members = defaultdict(list)
    for d in duties:
        if d.duty_start is None or d.duty_end is None:
            continue
        for day, m in day_minutes(d).items():
            per_day[day] += m
            if m > 0:
                members[day].append(d)
        if d.is_fdp and d.eff_block:
            flight_day[to_local(d.duty_start).date()] += d.eff_block

    for limit, span, cap in (
        ("DUTY_7D", 7, 3600),
        ("DUTY_14D", 14, 6600),
        ("DUTY_28D", 28, 11400),
    ):
        hit = first_window(per_day, span, cap)
        if hit:
            end_day, total = hit
            findings.append(
                dict(staff=staff, ref=end_day.isoformat(), limit=limit,
                     edition=edition_for_day(end_day), limit_min=cap,
                     actual_min=total, excess_min=total - cap,
                     evidence=window_evidence(members, end_day, span),
                     why="7.6.1", sort=dt.datetime.combine(end_day, dt.time()))
            )

    hit = first_window(flight_day, 28, 5400)
    if hit:
        end_day, total = hit
        findings.append(
            dict(staff=staff, ref=end_day.isoformat(), limit="FLIGHT_28D",
                 edition=edition_for_day(end_day), limit_min=5400,
                 actual_min=total, excess_min=total - 5400,
                 evidence=flight_evidence(duties, end_day, 28),
                 why="7.6.2", sort=dt.datetime.combine(end_day, dt.time()))
        )


def first_window(per_day, span, cap):
    for end_day in (BLOCK_START + dt.timedelta(days=i) for i in range((BLOCK_END - BLOCK_START).days + 1)):
        start_day = end_day - dt.timedelta(days=span - 1)
        total = sum(
            m for day, m in per_day.items() if start_day <= day <= end_day
        )
        if total > cap:
            return end_day, total
    return None


def edition_for_day(day):
    return "Rev 14" if day >= dt.date(2026, 9, 15) else "Rev 13"


def window_evidence(members, end_day, span):
    start_day = end_day - dt.timedelta(days=span - 1)
    ev = set()
    seen = set()
    for day, ds in members.items():
        if not (start_day <= day <= end_day):
            continue
        for d in ds:
            if d.ref in seen:
                continue
            seen.add(d.ref)
            for e in d.evidence:
                if e.startswith("CDR-"):
                    continue
                if e.startswith("TL-") and not d.tl_changed:
                    continue
                if e.startswith("VN-") and d.delay_mode == "a" and e == getattr(d, "delay_ident", None):
                    continue
                ev.add(e)
    return sorted(ev)


def flight_evidence(duties, end_day, span):
    start_day = end_day - dt.timedelta(days=span - 1)
    ev = set()
    for d in duties:
        if not d.is_fdp or d.duty_start is None:
            continue
        day = to_local(d.duty_start).date()
        if not (start_day <= day <= end_day):
            continue
        if d.eff_block != d.block_rec:
            for e in d.evidence:
                if e.startswith("TL-") or e.startswith("PFH"):
                    ev.add(e)
    return sorted(ev)


# ------------------------------------------------------------------------- main
def run():
    ctx = resolve.load_context()
    resolve.d_ctx = ctx
    resolve.resolve_all(ctx)

    by_staff = defaultdict(list)
    for d in ctx["duties"]:
        by_staff[d.staff].append(d)

    findings = []
    for staff, duties in sorted(by_staff.items()):
        duties.sort(key=lambda x: x.duty_start or dt.datetime.min)
        compute_rest_findings(staff, duties, ctx, findings)
        compute_fdp_findings(staff, duties, ctx, findings)
        compute_weekly_rest(staff, duties, ctx, findings)
        compute_cumulative(staff, duties, ctx, findings)

    findings.sort(key=lambda f: (f["staff"], f["sort"], f["limit"]))
    return ctx, findings


if __name__ == "__main__":
    ctx, fs = run()
    from collections import Counter

    print("FINDINGS:", len(fs))
    print(Counter(f["limit"] for f in fs))
    print("excess total:", sum(f["excess_min"] for f in fs))
    print("pilots:", len({f["staff"] for f in fs}))
    for f in fs:
        print(f"{f['staff']} {f['ref']:>22} {f['limit']:<11} {f['edition']} "
              f"lim={f['limit_min']:<6} act={f['actual_min']:<6} exc={f['excess_min']:<5} "
              f"ev={','.join(f['evidence'])} [{f['why']}]")
