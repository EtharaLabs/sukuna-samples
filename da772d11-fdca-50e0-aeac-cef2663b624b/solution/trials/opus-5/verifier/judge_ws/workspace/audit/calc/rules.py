"""SS-4 / Circular 2026-04 / SI-2026-11 limit engine.

Pure functions only. No I/O. Times are UTC datetimes; UK local is derived.
"""
from datetime import datetime, timedelta, timezone

# ---------------------------------------------------------------- time
# BST (UTC+1) until 01:00 UTC on 2026-10-25, GMT (UTC+0) after.
BST_END = datetime(2026, 10, 25, 1, 0, tzinfo=timezone.utc)
REV7_FROM = datetime(2026, 10, 14, 23, 0, tzinfo=timezone.utc)  # 00:00 UK local 15 Oct


def uk_offset(dt):
    return timedelta(hours=1) if dt < BST_END else timedelta(0)


def uk_local(dt):
    return dt + uk_offset(dt)


def uk_day(dt):
    return uk_local(dt).date()


def revision(start_utc):
    return "Rev 7" if start_utc >= REV7_FROM else "Rev 6"


# ------------------------------------------------------- Appendix A
# columns: 1-2 assignments, 3, 4, 5, 6+
_ROWS = [
    # (start_min_inclusive, end_min_inclusive, [maxima])
    (6 * 60, 13 * 60 + 29, [780, 750, 720, 690, 660]),
    (13 * 60 + 30, 13 * 60 + 59, [765, 735, 705, 675, 645]),
    (14 * 60, 17 * 60 + 29, [720, 690, 660, 630, 600]),
]
_EVENING = [660, 630, 600, 570, 540]          # 17:30-04:59
_EARLY_R6 = [720, 690, 660, 630, 600]         # 05:00-05:59 Rev 6
_EARLY_R7 = [690, 660, 630, 600, 570]         # 05:00-05:59 Rev 7


def _col(assignments):
    if assignments <= 2:
        return 0
    if assignments == 3:
        return 1
    if assignments == 4:
        return 2
    if assignments == 5:
        return 3
    return 4


def appendix_a(start_utc, assignments, rev):
    """Base maximum shift length in minutes, by UK local start time."""
    lt = uk_local(start_utc)
    m = lt.hour * 60 + lt.minute
    c = _col(assignments)
    if 5 * 60 <= m <= 5 * 60 + 59:
        return (_EARLY_R7 if rev == "Rev 7" else _EARLY_R6)[c]
    for lo, hi, vals in _ROWS:
        if lo <= m <= hi:
            return vals[c]
    return _EVENING[c]   # 17:30-04:59


def extension_allowance(rev):
    return 90 if rev == "Rev 7" else 120


def is_night(start_utc):
    """Night = UK local start 17:30-04:59. On-call is never a night."""
    lt = uk_local(start_utc)
    m = lt.hour * 60 + lt.minute
    return m >= 17 * 60 + 30 or m <= 4 * 60 + 59


def oncall_home_minutes(length_min):
    """On-call from home counts floor(len/4), rounded down to whole minute."""
    return length_min // 4
