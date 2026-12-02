"""Operations manual part A, chapter 7, revisions 13 and 14, as the two printed copies state them.

Written from manual/OM-A-chapter-7-revision-13.pdf and manual/OM-A-chapter-7-revision-14.pdf in the
shared folder and from the field guide's limit types. Instants are whole minutes since
2026-01-01T00:00Z; base local time is UTC plus one hour for the whole of September 2026 (7.1.2).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

ORIGIN = datetime(2026, 1, 1, tzinfo=timezone.utc)
BASE_LOCAL = timedelta(hours=1)
FIRST_DAY, LAST_DAY = date(2026, 9, 1), date(2026, 9, 28)

FLIGHT, AIRPORT, HOME = "Flight duty", "Airport standby", "Home standby"

POST_FLIGHT = 30                                  # 7.2.2
EXTENSION = {"Rev 13": 120, "Rev 14": 90}         # 7.4.1
REST_AT_HOME, REST_AWAY = 720, 600                # 7.5.1
CUMULATIVE = ((7, 3600, "DUTY_7D"), (14, 6600, "DUTY_14D"), (28, 11400, "DUTY_28D"))   # 7.6.1

# Appendix A: report time in base local time (first, last) and the maximum FDP for 1-2, 3, 4, 5 and 6 or more sectors.
APPENDIX_A = {
    "Rev 13": (("06:00", "13:29", "13:00 12:30 12:00 11:30 11:00"),
               ("13:30", "13:59", "12:45 12:15 11:45 11:15 10:45"),
               ("14:00", "17:29", "12:00 11:30 11:00 10:30 10:00"),
               ("17:30", "04:59", "11:00 10:30 10:00 09:30 09:00"),
               ("05:00", "05:59", "12:00 11:30 11:00 10:30 10:00")),
    "Rev 14": (("06:00", "13:29", "13:00 12:30 12:00 11:30 11:00"),
               ("13:30", "13:59", "12:45 12:15 11:45 11:15 10:45"),
               ("14:00", "17:29", "12:00 11:30 11:00 10:30 10:00"),
               ("17:30", "04:59", "11:00 10:30 10:00 09:30 09:00"),
               ("05:00", "05:59", "11:30 11:00 10:30 10:00 09:30")),
}


def minute(stamp: str) -> int:
    """Minutes since the origin for an ISO instant in UTC."""
    t = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    return int((t - ORIGIN).total_seconds() // 60)


def local(m: int) -> datetime:
    return ORIGIN + timedelta(minutes=m) + BASE_LOCAL


def hhmm(text: str) -> int:
    hours, mins = text.split(":")
    return int(hours) * 60 + int(mins)


REV14_FROM = minute("2026-09-15T00:00Z") - 60     # 00:00 base local on 15 September 2026


def revision(m: int) -> str:
    """7.1.1: the revision in force at the report time in base local time."""
    return "Rev 14" if m >= REV14_FROM else "Rev 13"


def revision_on(day: date) -> str:
    return revision(minute(f"{day.isoformat()}T00:00Z") - 60)


@dataclass
class Period:
    """One duty as the records settle it, and the identifiers of the records that settled it."""
    ref: str
    crew: str
    kind: str                     # FLIGHT, AIRPORT or HOME
    start: int                    # report time, or the start of the standby
    finish: int                   # on-blocks of the last sector, or the end of the standby
    sectors: int = 0
    positioned: bool = False      # positioning before flying (7.2.4)
    away: bool = False            # the duty ends away from the home base (7.5.1)
    extended: bool = False        # a signed commander's discretion report stands for it (7.4.2)
    sources: tuple[str, ...] = ()


@dataclass(frozen=True)
class Exceedance:
    crew: str
    duty: str                     # the duty reference, or for a cumulative limit the last day of the window
    rule: str                     # the field guide's limit type
    revision: str
    limit: int
    actual: int
    excess: int
    sources: tuple[str, ...] = ()

    @property
    def key(self) -> tuple[str, str, str]:
        return (self.crew, self.duty, self.rule)


def maximum(p: Period) -> int:
    """7.3.1 and Appendix A, with positioning counted as a sector where the revision says so (7.2.4)."""
    rev = revision(p.start)
    sectors = p.sectors + (1 if p.positioned and rev == "Rev 14" else 0)
    t = local(p.start)
    clock = t.hour * 60 + t.minute
    for first, last, limits in APPENDIX_A[rev]:
        lo, hi = hhmm(first), hhmm(last)
        if (lo <= clock <= hi) if lo <= hi else (clock >= lo or clock <= hi):
            return hhmm(limits.split()[min(max(sectors, 2), 6) - 2])
    raise ValueError(f"no Appendix A row for {clock}")


def length(p: Period) -> int:
    """A duty period (7.2.2, 7.7.1): an FDP plus post-flight duty, airport standby in full, home standby a quarter."""
    if p.kind == FLIGHT:
        return p.finish + POST_FLIGHT - p.start
    if p.kind == HOME:
        return (p.finish - p.start) // 4
    return p.finish - p.start


def over_maximum(p: Period) -> Exceedance | None:
    """7.3.2 and 7.4: an FDP over its maximum, or over the maximum plus a commander's extension that stands."""
    if p.kind != FLIGHT:
        return None
    rev, limit, fdp = revision(p.start), maximum(p), p.finish - p.start
    if fdp <= limit:
        return None
    if p.extended:
        limit += EXTENSION[rev]
        if fdp <= limit:
            return None
        return Exceedance(p.crew, p.ref, "DISCRETION", rev, limit, fdp, fdp - limit, p.sources)
    return Exceedance(p.crew, p.ref, "FDP", rev, limit, fdp, fdp - limit, p.sources)


def short_rest(before: Period, p: Period) -> Exceedance | None:
    """7.5: the rest before an FDP. Home standby does not end a rest period, so none is measured from one."""
    if p.kind != FLIGHT or before.kind == HOME:
        return None
    rev = revision(p.start)
    need = max(length(before), REST_AWAY if before.away else REST_AT_HOME)
    if rev == "Rev 14" and before.kind == FLIGHT and before.extended:
        need += max(0, (before.finish - before.start) - maximum(before))    # 7.5.3
    rest = p.start - (before.finish + (POST_FLIGHT if before.kind == FLIGHT else 0))
    if rest >= need:
        return None
    return Exceedance(p.crew, p.ref, "REST", rev, need, rest, need - rest, tuple(dict.fromkeys(before.sources + p.sources)))


def cumulative(crew: str, periods: list[Period]) -> list[Exceedance]:
    """7.6: windows of consecutive local days ending on each day of the block; the first window over each limit."""
    by_day: dict[date, list[Period]] = {}
    for p in periods:
        by_day.setdefault(local(p.start).date(), []).append(p)
    out = []
    for days, ceiling, rule in CUMULATIVE:
        day = FIRST_DAY
        while day <= LAST_DAY:
            members = [p for i in range(days) for p in by_day.get(day - timedelta(days=i), [])]
            total = sum(length(p) for p in members)
            if total > ceiling:
                sources = tuple(dict.fromkeys(s for p in members for s in p.sources))
                out.append(Exceedance(crew, day.isoformat(), rule, revision_on(day), ceiling, total, total - ceiling, sources))
                break
            day += timedelta(days=1)
    return out


def audit(periods: list[Period]) -> list[Exceedance]:
    """Every exceedance in the block, one crew member at a time."""
    by_crew: dict[str, list[Period]] = {}
    for p in periods:
        by_crew.setdefault(p.crew, []).append(p)
    found: list[Exceedance] = []
    for crew in sorted(by_crew):
        ps = sorted(by_crew[crew], key=lambda p: p.start)
        inside = [FIRST_DAY <= local(p.start).date() <= LAST_DAY for p in ps]
        found += [e for p, ok in zip(ps, inside) if ok and (e := over_maximum(p))]
        found += [e for before, p, ok in zip(ps, ps[1:], inside[1:]) if ok and (e := short_rest(before, p))]
        found += cumulative(crew, ps)
    return found
