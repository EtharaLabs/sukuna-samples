"""Working time code WT-7, editions 3 and 4, read from the two texts the depot publishes.

The reference solution's own reading of wt7-edition-3.txt, wt7-edition-4.txt and the auditor
field guide: which edition governs a duty, the limits each edition sets, and the exceedances a
duty, a calendar week or a rolling seven days shows against them. Plain values in and out; no
input or output of its own.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

# Field guide header and section 2: the 28 day period opens on a Monday, and the depot clocks
# went back at 02:00 BST on 2026-10-25, which is 01:00 UTC.
PERIOD_FIRST = date(2026, 10, 12)
PERIOD_LENGTH = 28
CLOCKS_BACK = datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc)
SUMMER_OFFSET = timedelta(hours=1)

# Edition 4, "Effective 26 October 2026", read against the duty start in depot local time (1.2).
EDITION_4_FROM = datetime(2026, 10, 26)
LABELS = {3: "WT-7 Ed 3", 4: "WT-7 Ed 4"}

# Limits both editions share, with the table line each one sits on.
DAILY_DRIVING = 540      # 2.1, table 2a row 1
CONTINUOUS = 270         # 3.1, table 3a row 1
BREAK_TOTAL = 45         # 5.1
DAILY_REST = 660         # 8.1, table 8a row 1
WEEKLY_REST = 2700       # 8.2, table 8a row 2
DAILY_WORK = 660         # 9.1, table 9a row 1

# Limits that differ by edition: night window as local minutes of the day, night working time
# ceiling (4.1), shortest block that counts towards a break (5.1), whether availability is
# working time (6.1), and the weekly ceiling (7.1).
NIGHT_WINDOW = {3: (0, 4 * 60), 4: (23 * 60, 5 * 60)}
NIGHT_WORK = {3: 480, 4: 420}
SHORTEST_BLOCK = {3: 15, 4: 30}
AVAILABILITY_IS_WORK = {3: False, 4: True}
WEEK = {3: 3600, 4: 3360}

# Field guide section 3: for these three the excess is the shortfall below a floor.
FLOORS = frozenset({"BREAK_COMPOSITION", "DAILY_REST", "WEEKLY_REST"})


def instant(text) -> datetime:
    """An ISO 8601 timestamp from a record, as an aware UTC datetime."""
    raw = str(text).strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    stamp = datetime.fromisoformat(raw)
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp.astimezone(timezone.utc)


def wall(moment: datetime) -> datetime:
    """The depot clock face at a UTC instant, as a naive datetime."""
    shift = SUMMER_OFFSET if moment < CLOCKS_BACK else timedelta(0)
    return (moment + shift).replace(tzinfo=None)


def edition_of(start: datetime) -> int:
    return 4 if wall(start) >= EDITION_4_FROM else 3


def period_day(start: datetime) -> int:
    return (wall(start).date() - PERIOD_FIRST).days


@dataclass(frozen=True)
class Duty:
    """One duty as its governing record states it; minutes throughout."""

    ref: str
    driver: str
    start: datetime
    end: datetime
    driving: int
    other_work: int
    availability: int
    breaks: tuple
    longest_drive: int | None
    rest_before: int
    weekly_rest_before: int
    record: str
    certified: bool

    @property
    def edition(self) -> int:
        return edition_of(self.start)

    def working_time(self, edition: int | None = None) -> int:
        edition = self.edition if edition is None else edition
        total = self.driving + self.other_work
        return total + self.availability if AVAILABILITY_IS_WORK[edition] else total

    def counted_break(self) -> int:
        floor = SHORTEST_BLOCK[self.edition]
        return sum(block for block in self.breaks if block >= floor)

    def at_night(self) -> bool:
        """True when any minute of the duty falls inside its edition's night window."""
        first, last = NIGHT_WINDOW[self.edition]
        minutes = int((self.end - self.start).total_seconds() // 60)
        for step in range(minutes):
            face = wall(self.start + timedelta(minutes=step))
            minute = face.hour * 60 + face.minute
            inside = first <= minute < last if first < last else minute >= first or minute < last
            if inside:
                return True
        return False


@dataclass(frozen=True)
class Exceedance:
    driver: str
    duty: str
    rule: str
    edition: int
    limit: int
    actual: int
    record: str
    start: datetime

    @property
    def excess(self) -> int:
        return self.limit - self.actual if self.rule in FLOORS else self.actual - self.limit

    @property
    def label(self) -> str:
        return LABELS[self.edition]

    def citation(self) -> str:
        """The governing record, then the gatehouse log for the duty's start date."""
        return "%s;KD-GATE-%s" % (self.record, wall(self.start).strftime("%Y%m%d"))


def _row(duty: Duty, rule: str, limit: int, actual: int) -> Exceedance:
    return Exceedance(duty.driver, duty.ref, rule, duty.edition, limit, actual, duty.record,
                      duty.start)


def duty_breaches(duty: Duty) -> list:
    """Everything one duty breaks on its own, under the edition its start falls in."""
    found = []
    if duty.driving > DAILY_DRIVING:
        found.append(_row(duty, "DAILY_DRIVING", DAILY_DRIVING, duty.driving))
    if duty.longest_drive is not None and duty.longest_drive > CONTINUOUS:
        found.append(_row(duty, "CONTINUOUS_DRIVING", CONTINUOUS, duty.longest_drive))
    if duty.counted_break() < BREAK_TOTAL:
        found.append(_row(duty, "BREAK_COMPOSITION", BREAK_TOTAL, duty.counted_break()))
    if 0 < duty.rest_before < DAILY_REST:
        found.append(_row(duty, "DAILY_REST", DAILY_REST, duty.rest_before))
    if 0 < duty.weekly_rest_before < WEEKLY_REST:
        found.append(_row(duty, "WEEKLY_REST", WEEKLY_REST, duty.weekly_rest_before))
    work = duty.working_time()
    if duty.at_night() and work > NIGHT_WORK[duty.edition]:
        found.append(_row(duty, "NIGHT_WORK", NIGHT_WORK[duty.edition], work))
    if work > DAILY_WORK:
        found.append(_row(duty, "AVAILABILITY", DAILY_WORK, work))
    return [row for row in found if row.excess > 0]


def weekly_breaches(duties: list) -> list:
    """Edition 3 calendar weeks and edition 4 rolling seven days, per driver.

    Each total counts only the duties its own edition governs (1.2). A breach is charged to
    the duty that closes the total: the week's last duty, or the duty on the day under test.
    A driver's rolling limit is recorded once, on the first day under test that runs over,
    as the instruction directs.
    """
    found = []
    drivers = {}
    for duty in duties:
        drivers.setdefault(duty.driver, []).append(duty)
    for driver in sorted(drivers):
        own = sorted(drivers[driver], key=lambda d: (d.start, d.ref))
        for week in range(PERIOD_LENGTH // 7):
            days = range(week * 7, week * 7 + 7)
            member = [d for d in own if d.edition == 3 and period_day(d.start) in days]
            total = sum(d.working_time(3) for d in member)
            if member and total > WEEK[3]:
                found.append(_row(member[-1], "ROLLING_WORKING_TIME", WEEK[3], total))
        fourth = [d for d in own if d.edition == 4]
        for day in sorted({period_day(d.start) for d in fourth}):
            member = [d for d in fourth if day - 6 <= period_day(d.start) <= day]
            total = sum(d.working_time(4) for d in member)
            if total > WEEK[4]:
                found.append(_row(member[-1], "ROLLING_WORKING_TIME", WEEK[4], total))
                break
    return found


def breaches(duties: list) -> list:
    """Every exceedance in the period, ordered by duty reference then rule."""
    found = [row for duty in duties for row in duty_breaches(duty)]
    found.extend(weekly_breaches(duties))
    return sorted(found, key=lambda row: (row.duty, row.rule))
