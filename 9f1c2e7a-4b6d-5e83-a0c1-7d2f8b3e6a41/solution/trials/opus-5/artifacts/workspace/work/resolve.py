"""Resolve each duty against the records that set a value (field guide, 7.8).

Precedence implemented here:
  * technical log over duty actuals for block time / sectors / on-blocks / ending
    station, combining mid-duty aircraft-swap pages (7.8.1);
  * call log for call-outs, airport-standby location, delayed reporting and
    post-flight positioning (7.8.3);
  * resolved + Confirmed ops-control incidents, which lose to a technical-log
    page on block times and sectors, and to a later-UTC call-log entry on the
    same delayed-report / positioning event (7.8.4).
"""
import datetime as dt
import re

from model import (
    BLOCK_END,
    BLOCK_START,
    REV14_START_UTC,
    TR1401_START_UTC,
    TR15_START_UTC,
    appendix_a,
    load_context,
)
from sources import mins, to_local, to_utc

# ------------------------------------------------------- ops-control incidents
# Transcribed from LightPagerDuty: only resolved + Confirmed incidents govern.
INCIDENTS = [
    dict(id="PFH730", kind="diversion", duty="E9-0917-ABZ-515", staff="37712",
         status="resolved", confirmed=dt.datetime(2026, 9, 17, 23, 59),
         final_on=dt.datetime(2026, 9, 17, 23, 24), extra_block=49,
         extra_sector=True, dest="ABZ"),
    dict(id="PFH731", kind="post_pos", duty="E9-0921-ABZ-653", staff="31279",
         status="resolved", confirmed=dt.datetime(2026, 9, 21, 17, 45),
         arrive=dt.datetime(2026, 9, 21, 17, 20), frm="EDI", to="ABZ"),
    dict(id="PFH732", kind="delayed", duty="E9-0906-ABZ-537", staff="39638",
         status="resolved", confirmed=dt.datetime(2026, 9, 6, 5, 55),
         orig_local=dt.datetime(2026, 9, 6, 7, 0),
         delayed_local=dt.datetime(2026, 9, 6, 11, 30)),
    dict(id="PFH733", kind="post_pos", duty="E9-0913-ABZ-113", staff="32894",
         status="resolved", confirmed=dt.datetime(2026, 9, 13, 14, 29),
         arrive=dt.datetime(2026, 9, 13, 14, 9), frm="KOI", to="KOI"),
    dict(id="PFH734", kind="delayed", duty="E9-0919-ABZ-616", staff="31279",
         status="resolved", confirmed=dt.datetime(2026, 9, 19, 5, 20),
         orig_local=dt.datetime(2026, 9, 19, 7, 0),
         delayed_local=dt.datetime(2026, 9, 19, 11, 30)),
    dict(id="PFH735", kind="diversion", duty="E9-0922-ABZ-130", staff="47639",
         status="triggered", confirmed=None),
    dict(id="PFH736", kind="onblocks", duty="E9-0923-ABZ-847", staff="39638",
         status="resolved", confirmed=dt.datetime(2026, 9, 24, 8, 13),
         final_on=dt.datetime(2026, 9, 24, 7, 53)),
    dict(id="PFH737", kind="post_pos", duty="E9-0917-ABZ-343", staff="45269",
         status="resolved", confirmed=dt.datetime(2026, 9, 17, 23, 45),
         arrive=dt.datetime(2026, 9, 17, 23, 20), frm="GLA", to="ABZ"),
    dict(id="PFH738", kind="diversion", duty="E9-0928-ABZ-940", staff="45269",
         status="resolved", confirmed=dt.datetime(2026, 9, 28, 19, 39),
         final_on=dt.datetime(2026, 9, 28, 19, 9), extra_block=55,
         extra_sector=True, dest="ABZ"),
    dict(id="PFH739", kind="diversion", duty="E9-0924-ABZ-945", staff="37712",
         status="resolved", confirmed=dt.datetime(2026, 9, 24, 20, 31),
         final_on=dt.datetime(2026, 9, 24, 19, 56), extra_block=51,
         extra_sector=True, dest="ABZ"),
    dict(id="PFH740", kind="diversion", duty="E9-0928-ABZ-310", staff="45172",
         status="resolved", confirmed=dt.datetime(2026, 9, 28, 21, 3),
         final_on=dt.datetime(2026, 9, 28, 20, 28), extra_block=53,
         extra_sector=True, dest="EDI"),
    dict(id="PFH741", kind="post_pos", duty="E9-0926-ABZ-612", staff="36330",
         status="resolved", confirmed=dt.datetime(2026, 9, 27, 7, 5),
         arrive=dt.datetime(2026, 9, 27, 6, 45), frm="EDI", to="ABZ"),
]

GOVERNING_INCIDENTS = [i for i in INCIDENTS if i["status"] == "resolved" and i["confirmed"]]

# Signed authority variation notices (7.8.6): duty -> discretion cap in minutes.
AVN_CAPS = {
    "E9-0924-ABZ-688": dict(avn="AVN-2026-09", staff="43699", cap=90),
    "E9-0920-ABZ-183": dict(avn="AVN-2026-11", staff="48146", cap=60),
}

# Signed temporary base detachment notices (7.1.3): staff -> [(start, end, stn)].
DETACHMENTS = {
    "38571": [
        (dt.date(2026, 9, 16), dt.date(2026, 9, 22), "EDI"),
        (dt.date(2026, 9, 24), dt.date(2026, 9, 27), "MAN"),
    ],
    "49130": [(dt.date(2026, 9, 18), dt.date(2026, 9, 24), "MAN")],
}


def effective_home_base(staff, duty_end_utc):
    """7.1.3 effective home base on the base local calendar day of duty_end."""
    if duty_end_utc is None:
        return "ABZ"
    day = to_local(duty_end_utc).date()
    for start, end, stn in DETACHMENTS.get(staff, []):
        if start <= day <= end:
            return stn
    return "ABZ"


# --------------------------------------------------------------- technical log
def match_techlogs(duty, ctx):
    """Return the governing (non-superseded) technical-log pages for a duty.

    The first page matches the duty's aircraft, crew staff number (current or
    previous) and report/off-blocks window within +/-90 min; subsequent pages of
    a mid-duty aircraft swap are on a different registration, carry the same
    crew, and depart the preceding page's final arrival station within 0-240 min
    of its final on-blocks (7.8.1).
    """
    if not duty.is_fdp or duty.report is None:
        return []
    staff_ids = {duty.staff, duty.staff_rec}
    cands = [
        tl
        for tl in ctx["techlogs"].values()
        if not tl["superseded"] and tl["crew"] in staff_ids and tl["sectors"]
    ]

    first = None
    best_delta = None
    for tl in cands:
        if duty.aircraft and tl["aircraft"] != duty.aircraft:
            continue
        off0 = tl["sectors"][0]["off"]
        for anchor in (duty.report, duty.report):
            delta = abs(mins(off0 - anchor))
            if delta <= 90 and (best_delta is None or delta < best_delta):
                first, best_delta = tl, delta
    if first is None:
        return []

    chain = [first]
    used = {first["page"]}
    while True:
        last = chain[-1]["sectors"][-1]
        nxt = None
        nxt_gap = None
        for tl in cands:
            if tl["page"] in used or tl["aircraft"] == chain[-1]["aircraft"]:
                continue
            s0 = tl["sectors"][0]
            if s0["from"] != last["to"]:
                continue
            gap = mins(s0["off"] - last["on"])
            if 0 <= gap <= 240 and (nxt_gap is None or gap < nxt_gap):
                nxt, nxt_gap = tl, gap
        if nxt is None:
            break
        chain.append(nxt)
        used.add(nxt["page"])
    return chain


def split_duty_increase(sectors, rev, hotel):
    """7.3.3 split-duty increase in minutes from the longest qualifying break."""
    best = 0
    best_qual = 0
    for a, b in zip(sectors, sectors[1:]):
        gap = mins(b["off"] - a["on"])
        if gap < 180:
            continue
        qual = gap - 30
        # Window actually protected: 15 min after on-blocks to 15 min before off.
        w_start = to_local(a["on"] + dt.timedelta(minutes=15))
        w_end = to_local(b["off"] - dt.timedelta(minutes=15))
        if overlaps_night(w_start, w_end):
            if rev == 14:
                continue  # Rev 14: no increase at all when the break touches night
            if qual < 360:
                continue  # Rev 13: only a >= 6h qualifying break still counts
        if qual > best_qual:
            best_qual = qual
            best = min(qual // 2, 180)
    return best, best_qual


def overlaps_night(start_local, end_local):
    """True if [start, end) overlaps 23:00-06:00 base local on any day."""
    cur = start_local
    while cur < end_local:
        nxt = min(end_local, cur.replace(hour=0, minute=0) + dt.timedelta(days=1))
        h = cur.hour + cur.minute / 60
        seg_end = nxt if nxt.date() == cur.date() else cur.replace(hour=23, minute=59)
        for lo, hi in ((23, 24), (0, 6)):
            a = cur.replace(hour=0, minute=0) + dt.timedelta(hours=lo)
            b = cur.replace(hour=0, minute=0) + dt.timedelta(hours=hi) if hi < 24 \
                else cur.replace(hour=0, minute=0) + dt.timedelta(days=1)
            if cur < b and nxt > a:
                return True
        cur = nxt
    return False


def resolve_all(ctx):
    cl = ctx["calllog"]
    by_staff_duty = {}
    for rec in cl.values():
        if rec.get("duty"):
            by_staff_duty.setdefault(rec["duty"], []).append(rec)

    inc_by_duty = {}
    for inc in GOVERNING_INCIDENTS:
        inc_by_duty.setdefault(inc["duty"], []).append(inc)

    for d in ctx["duties"]:
        vns = by_staff_duty.get(d.ref, [])
        incs = inc_by_duty.get(d.ref, [])
        resolve_duty(d, ctx, vns, incs)
    return ctx


def resolve_duty(d, ctx, vns, incs):
    # ---- 1. technical log (7.8.1) -----------------------------------------
    pages = match_techlogs(d, ctx)
    d.tl_pages = pages
    tl_sectors = [s for tl in pages for s in tl["sectors"]]
    d.hotel_split = any(tl["hotel"] for tl in pages)

    d.eff_report = d.report
    d.eff_sectors = d.sectors_rec
    d.eff_onblocks = d.onblocks
    d.eff_block = d.block_rec
    d.end_station = None

    if tl_sectors:
        tl_on = tl_sectors[-1]["on"]
        tl_block = sum(s["block"] for s in tl_sectors)
        # A return-to-stand leg is flight time but not an extra Appendix A sector.
        tl_count = sum(1 for s in tl_sectors if not s["flight"].endswith("-RTS"))
        changed = (
            tl_on != d.onblocks
            or tl_count != d.sectors_rec
            or tl_block != d.block_rec
        )
        d.tl_changed = changed
        d.eff_onblocks = tl_on
        d.eff_sectors = tl_count
        d.eff_block = tl_block
        d.end_station = tl_sectors[-1]["to"]
        d.tl_sectors = tl_sectors
        # A page sets a value when its on-blocks, sector count or block time
        # differs from the duty actuals, or when it establishes a qualifying
        # split-duty increase (7.3.3) - the latter is handled after the split
        # calculation in compute_fdp_limits().
        if changed:
            for tl in pages:
                d.evidence.add(tl["page"])
            d.notes.append(
                "technical log sets on-blocks/sectors/block: "
                + ",".join(tl["page"] for tl in pages)
            )
    else:
        d.tl_changed = False
        d.tl_sectors = []

    # ---- 2. ops-control incidents (7.8.4) ---------------------------------
    for inc in incs:
        if inc["kind"] == "diversion" and not pages:
            d.eff_onblocks = inc["final_on"]
            d.eff_block = (d.eff_block or 0) + inc["extra_block"]
            d.eff_sectors = (d.eff_sectors or 0) + 1
            d.end_station = inc.get("dest") or d.end_station
            d.evidence.add(inc["id"])
            d.notes.append(f"{inc['id']} diversion sets on-blocks/sector/block")
        elif inc["kind"] == "onblocks" and not pages:
            if inc["final_on"] != d.onblocks:
                d.eff_onblocks = inc["final_on"]
                d.evidence.add(inc["id"])
                d.notes.append(f"{inc['id']} revised on-blocks")

    # ---- 3. call log (7.8.3) ----------------------------------------------
    # Where several call-log entries cover the same event, the one carrying the
    # later instant in UTC governs (7.8.4), so keep the latest of each kind.
    for v in sorted(vns, key=lambda r: r["logged_utc"]):
        if v["kind"] == "callout":
            d.callout = v
        elif v["kind"] == "post_positioning":
            d.post_pos = v
        elif v["kind"] == "delayed_report":
            d.delayed = v
        elif v["kind"] == "standby_checkin":
            d.asb_at_airport = v

    # Delayed reporting: a later-UTC record governs the same event (7.8.4).
    delayed_src = None
    if d.delayed:
        delayed_src = ("VN", d.delayed, d.delayed["logged_utc"])
    for inc in incs:
        if inc["kind"] == "delayed":
            if delayed_src is None or inc["confirmed"] > delayed_src[2]:
                delayed_src = ("PFH", inc, inc["confirmed"])
    d.delayed_src = delayed_src

    # Post-flight positioning: likewise later-UTC wins.
    pos_src = None
    if d.post_pos:
        pos_src = ("VN", d.post_pos, d.post_pos["logged_utc"])
    for inc in incs:
        if inc["kind"] == "post_pos":
            if pos_src is None or inc["confirmed"] > pos_src[2]:
                pos_src = ("PFH", inc, inc["confirmed"])
    d.pos_src = pos_src

    # Call-out from home standby sets the FDP report time (7.7.2).
    if d.callout and d.is_fdp:
        signon = to_utc(d.callout["signon_local"])
        if signon != d.eff_report:
            d.eff_report = signon
            d.evidence.add(d.callout["id"])
            d.notes.append(f"{d.callout['id']} call-out sets report")

    # ---- 4. revision in force, then delayed reporting (7.3.4) -------------
    d.rev_basis = d.eff_report
    apply_delayed(d)

    rev_t = d.eff_report
    d.rev = 14 if rev_t and rev_t >= REV14_START_UTC else 13
    d.tr1401 = bool(rev_t and rev_t >= TR1401_START_UTC)
    d.tr15 = bool(rev_t and rev_t >= TR15_START_UTC)

    # ---- 5. duty period end (7.2.2, 7.2.5) --------------------------------
    compute_duty_end(d)

    # ---- 6. FDP maximum, split duty, standby adjustments ------------------
    if d.is_fdp and d.eff_report and d.eff_onblocks:
        compute_fdp_limits(d, ctx)


def apply_delayed(d):
    """7.3.4 delayed reporting: effective FDP start and Appendix A basis."""
    d.delay_mode = None
    d.appendix_basis = d.eff_report
    if not d.delayed_src or not d.is_fdp:
        return
    kind, rec, _ = d.delayed_src
    if kind == "VN":
        orig_l, del_l = rec["orig_local"], rec["delayed_local"]
        ident = rec["id"]
    else:
        orig_l, del_l = rec["orig_local"], rec["delayed_local"]
        ident = rec["id"]
    delay = mins(del_l - orig_l)
    if delay <= 0:
        return
    if delay < 240:
        d.eff_report = to_utc(del_l)
        d.appendix_basis = to_utc(orig_l)
        d.delay_mode = "a"
    else:
        d.eff_report = to_utc(orig_l) + dt.timedelta(minutes=240)
        d.appendix_basis = "min"
        d.appendix_orig = to_utc(orig_l)
        d.appendix_delayed = to_utc(del_l)
        d.delay_mode = "b"
    d.delay_ident = ident
    d.delay_minutes = delay
    # Only a >= 04:00 delay (band-changing) is evidence under the field guide;
    # a < 04:00 delay still sets the FDP start, so it is evidence for FDP too.
    d.evidence.add(ident)
    d.notes.append(f"{ident} delayed report ({delay} min, mode {d.delay_mode})")


def compute_duty_end(d):
    """Duty period end: on-blocks +30, post-flight positioning arrival, or standby end."""
    d.duty_start = d.eff_report
    if d.is_fdp:
        base_end = (d.eff_onblocks + dt.timedelta(minutes=30)) if d.eff_onblocks else None
        d.duty_end = base_end
        if d.pos_src:
            kind, rec, _ = d.pos_src
            arrive = to_utc(rec["arrive_local"]) if kind == "VN" else rec["arrive"]
            dest = rec["to"]
            if base_end is None or arrive > base_end:
                d.duty_end = arrive
            else:
                d.duty_end = base_end
            d.end_station = dest
            d.evidence.add(rec["id"])
            d.notes.append(f"{rec['id']} post-flight positioning to {dest}")
        if d.end_station is None:
            d.end_station = roster_last_station(d)
    else:
        d.duty_end = d.end_rec
        # 7.7.1/7.8.3: a check-in heard at the airport (public-address in the
        # background) proves the standby was served at the airport, whatever the
        # duty-actuals transcription says.  That makes it count in full as duty.
        if d.asb_at_airport and d.asb_at_airport.get("at_airport"):
            if d.is_home_sb:
                d.type = "Airport standby"
                d.notes.append(
                    f"{d.asb_at_airport['id']} airport check-in: home standby "
                    "re-read as airport standby (7.7.1)"
                )
            d.evidence.add(d.asb_at_airport["id"])
            d.notes.append(f"{d.asb_at_airport['id']} airport standby location")
        if d.is_airport_sb:
            d.end_station = roster_route_station(d) or "ABZ"


def roster_last_station(d):
    from model import props as _p  # noqa: F401 - roster rows are already flat
    r = None
    for key in ((d.ref, d.staff), (d.ref, d.staff_rec)):
        r = d_ctx["roster"].get(key)
        if r:
            break
    if not r:
        return None
    route = (r.get("Route") or "").strip()
    return route.split("-")[-1] if route else None


def roster_route_station(d):
    r = None
    for key in ((d.ref, d.staff), (d.ref, d.staff_rec)):
        r = d_ctx["roster"].get(key)
        if r:
            break
    if not r:
        return None
    route = (r.get("Route") or "").strip()
    return route.split("-")[-1] if route else None


def compute_fdp_limits(d, ctx):
    rev = d.rev
    sectors = d.eff_sectors or 1
    # Rev 14 counts pre-flight positioning as a sector (7.2.4).
    d.counted_sectors = sectors + (1 if (rev == 14 and d.callout) else 0)

    if d.appendix_basis == "min":
        a = appendix_a(to_local(d.appendix_orig), d.counted_sectors, rev, d.tr1401)
        b = appendix_a(to_local(d.appendix_delayed), d.counted_sectors, rev, d.tr1401)
        base_max = min(a, b)
    else:
        base_max = appendix_a(
            to_local(d.appendix_basis), d.counted_sectors, rev, d.tr1401
        )
    d.appendix_max = base_max

    inc, qual = split_duty_increase(d.tl_sectors, rev, d.hotel_split)
    d.split_increase = inc
    d.split_qual = qual
    eff_max = base_max + inc

    # A page whose times only establish a split-duty increase still sets a value
    # for FDP/DISCRETION on this duty (field guide), but it is not a
    # time-changing record for rest, weekly-rest or cumulative findings.
    d.split_only_pages = []
    if inc and not d.tl_changed:
        d.split_only_pages = [tl["page"] for tl in d.tl_pages]
        for pg in d.split_only_pages:
            d.evidence.add(pg)

    # 7.7.3 airport standby straight into an FDP; 7.7.4 long home standby.
    d.asb_reduction = 0
    d.sb_cap = None
    eff_max = apply_standby_adjustments(d, ctx, eff_max)

    d.eff_max_fdp = eff_max
    d.fdp_len = mins(d.eff_onblocks - d.eff_report)


def apply_standby_adjustments(d, ctx, eff_max):
    prev = d.prev_duty if hasattr(d, "prev_duty") else None
    return eff_max


d_ctx = None


def main():
    global d_ctx
    ctx = load_context()
    d_ctx = ctx
    resolve_all(ctx)
    ds = ctx["duties"]
    fdps = [d for d in ds if d.is_fdp]
    print("duties:", len(ds), "fdps:", len(fdps))
    print("with techlog pages:", sum(1 for d in fdps if d.tl_pages))
    print("techlog changed a value:", sum(1 for d in fdps if d.tl_changed))
    print("multi-page (swap):", sum(1 for d in fdps if len(d.tl_pages) > 1))
    print("split increases:", sum(1 for d in fdps if d.split_increase))
    print("delayed:", sum(1 for d in fdps if d.delay_mode))
    print("post positioning:", sum(1 for d in ds if d.pos_src))
    print("evidence attached:", sum(1 for d in ds if d.evidence))
    return ctx


if __name__ == "__main__":
    main()
