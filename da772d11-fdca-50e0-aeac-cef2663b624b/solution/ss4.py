"""Safe staffing standard SS-4, revisions 6 and 7, as the two printed copies state them.

Written from manual/SS-4-safe-staffing-standard-revision-6.pdf and -revision-7.pdf in the shared folder and from
the field guide's limit types. Instants are whole minutes since 2026-01-01T00:00Z. UK local time is British Summer
Time, UTC plus one hour, until 01:00 UTC on 25 October 2026 and GMT after it (1.2).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

ORIGIN = datetime(2026, 1, 1, tzinfo=timezone.utc)
FIRST_DAY, LAST_DAY = date(2026, 10, 1), date(2026, 10, 28)

WARD, ON_SITE, AT_HOME = "Ward shift", "On-site on-call", "On-call from home"

HANDOVER = 30                                     # 2.2
EXTENSION = {"Rev 6": 120, "Rev 7": 90}           # 4.1
MINIMUM_REST = 660                                # 5.1
ROLLING = ((7, 3600, "HOURS_7D"), (14, 6600, "HOURS_14D"), (28, 11400, "HOURS_28D"))   # 6.1

# Appendix A: shift start in UK local time (first, last) and the maximum shift for 1-2, 3, 4, 5 and 6 or more assignments.
APPENDIX_A = {
    "Rev 6": (("06:00", "13:29", "13:00 12:30 12:00 11:30 11:00"),
              ("13:30", "13:59", "12:45 12:15 11:45 11:15 10:45"),
              ("14:00", "17:29", "12:00 11:30 11:00 10:30 10:00"),
              ("17:30", "04:59", "11:00 10:30 10:00 09:30 09:00"),
              ("05:00", "05:59", "12:00 11:30 11:00 10:30 10:00")),
    "Rev 7": (("06:00", "13:29", "13:00 12:30 12:00 11:30 11:00"),
              ("13:30", "13:59", "12:45 12:15 11:45 11:15 10:45"),
              ("14:00", "17:29", "12:00 11:30 11:00 10:30 10:00"),
              ("17:30", "04:59", "11:00 10:30 10:00 09:30 09:00"),
              ("05:00", "05:59", "11:30 11:00 10:30 10:00 09:30")),
}


def minute(stamp: str) -> int:
    """Minutes since the origin for an ISO instant in UTC."""
    t = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return int((t - ORIGIN).total_seconds() // 60)


def hhmm(text: str) -> int:
    hours, mins = text.split(":")
    return int(hours) * 60 + int(mins)


CLOCKS_BACK = minute("2026-10-25T01:00Z")


def local(m: int) -> datetime:
    """1.2: UK local wall time at instant m."""
    return ORIGIN + timedelta(minutes=m + (60 if m < CLOCKS_BACK else 0))


REV7_FROM = minute("2026-10-14T23:00Z")           # 00:00 UK local (BST) on 15 October 2026


def revision(m: int) -> str:
    """1.1: the revision in force at the shift's start in UK local time."""
    return "Rev 7" if m >= REV7_FROM else "Rev 6"


def revision_on(day: date) -> str:
    """The revision in force on a local calendar day, read at its last minute."""
    wall = minute(f"{day.isoformat()}T23:59Z")
    return revision(wall - 60 if wall - 60 < CLOCKS_BACK else wall)


@dataclass
class Shift:
    """One shift or on-call period as the records settle it, and the identifiers of the records that settled it."""
    ref: str
    nurse: str
    kind: str                     # WARD, ON_SITE or AT_HOME
    start: int                    # the start of the shift (2.1) or of the on-call
    end: int                      # clock-out of the last ward assignment, or the end of the on-call
    assignments: int = 0
    transferred: bool = False     # a transfer from another site before ward work (2.4)
    extended: bool = False        # a filed authorisation the site manager signed stands for it (4.2, 8.2)
    sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class Breach:
    nurse: str
    shift: str                    # the shift reference, or for rolling hours the last day of the window
    rule: str                     # the field guide's limit type
    revision: str
    limit: int
    actual: int
    excess: int
    sources: tuple[str, ...] = ()

    @property
    def key(self) -> tuple[str, str, str]:
        return (self.nurse, self.shift, self.rule)


def maximum(s: Shift) -> int:
    """3.1 and Appendix A, a transfer counted as an assignment where the revision says so (2.4)."""
    rev = revision(s.start)
    counted = s.assignments + (1 if s.transferred and rev == "Rev 7" else 0)
    t = local(s.start)
    clock = t.hour * 60 + t.minute
    for first, last, limits in APPENDIX_A[rev]:
        lo, hi = hhmm(first), hhmm(last)
        if (lo <= clock <= hi) if lo <= hi else (clock >= lo or clock <= hi):
            return hhmm(limits.split()[min(max(counted, 2), 6) - 2])
    raise ValueError(f"no Appendix A row for {clock}")


def duty(s: Shift) -> int:
    """2.2 and 7.1: a shift plus handover, on-call on site in full, on-call from home a quarter."""
    if s.kind == WARD:
        return s.end + HANDOVER - s.start
    if s.kind == AT_HOME:
        return (s.end - s.start) // 4
    return s.end - s.start


def too_long(s: Shift) -> Breach | None:
    """3.2 and 4.3: a shift over its maximum, or over the maximum plus an extension that stands."""
    if s.kind != WARD:
        return None
    rev, limit, length = revision(s.start), maximum(s), s.end - s.start
    if length <= limit:
        return None
    if s.extended:
        limit += EXTENSION[rev]
        if length <= limit:
            return None
        return Breach(s.nurse, s.ref, "EXTENSION", rev, limit, length, length - limit, s.sources)
    return Breach(s.nurse, s.ref, "SHIFT", rev, limit, length, length - limit, s.sources)


def short_rest(before: Shift, s: Shift) -> Breach | None:
    """Section 5: the rest before a shift. On-call from home does not end a rest period, so none is measured from one."""
    if s.kind != WARD or before.kind == AT_HOME:
        return None
    rev = revision(s.start)
    need = max(duty(before), MINIMUM_REST)
    if rev == "Rev 7" and before.kind == WARD and before.extended:
        need += max(0, (before.end - before.start) - maximum(before))     # 5.3
    rest = s.start - (before.end + (HANDOVER if before.kind == WARD else 0))
    if rest >= need:
        return None
    return Breach(s.nurse, s.ref, "REST", rev, need, rest, need - rest, tuple(dict.fromkeys(before.sources + s.sources)))


def rolling(nurse: str, shifts: list[Shift]) -> list[Breach]:
    """Section 6: windows of consecutive local days ending on each day of the period; the first window over each limit."""
    by_day: dict[date, list[Shift]] = {}
    for s in shifts:
        by_day.setdefault(local(s.start).date(), []).append(s)
    out = []
    for days, ceiling, rule in ROLLING:
        day = FIRST_DAY
        while day <= LAST_DAY:
            members = [s for i in range(days) for s in by_day.get(day - timedelta(days=i), [])]
            total = sum(duty(s) for s in members)
            if total > ceiling:
                sources = tuple(dict.fromkeys(x for s in members for x in s.sources))
                out.append(Breach(nurse, day.isoformat(), rule, revision_on(day), ceiling, total, total - ceiling, sources))
                break
            day += timedelta(days=1)
    return out


def audit(shifts: list[Shift]) -> list[Breach]:
    """Every breach in the period, one nurse at a time."""
    by_nurse: dict[str, list[Shift]] = {}
    for s in shifts:
        by_nurse.setdefault(s.nurse, []).append(s)
    found: list[Breach] = []
    for nurse in sorted(by_nurse):
        ss = sorted(by_nurse[nurse], key=lambda s: s.start)
        inside = [FIRST_DAY <= local(s.start).date() <= LAST_DAY for s in ss]
        found += [b for s, ok in zip(ss, inside) if ok and (b := too_long(s))]
        found += [b for before, s, ok in zip(ss, ss[1:], inside[1:]) if ok and (b := short_rest(before, s))]
        found += rolling(nurse, ss)
    return found
