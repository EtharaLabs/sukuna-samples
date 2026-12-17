"""Parse the shared-folder sources (technical logs, duty-control call log) and
the harvested Notion stores into normalised Python structures.

All times are returned as timezone-naive UTC datetimes unless a name says
`_local` (base local = UTC+1 for the whole of September 2026).
"""
import datetime as dt
import glob
import json
import os
import re

DATA = "/workspace/data"
STORE = "/workspace/work/store"
BASE_OFFSET = dt.timedelta(hours=1)  # base local = UTC+1


# ---------------------------------------------------------------- time helpers
def to_local(u):
    return u + BASE_OFFSET


def to_utc(l):
    return l - BASE_OFFSET


def parse_z(s):
    """'2026-09-01T10:44Z' or '2026-09-01' -> naive UTC datetime."""
    if not s:
        return None
    s = s.strip().replace("Z", "")
    for fmt in ("%Y-%m-%dT%H:%M", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d"):
        try:
            return dt.datetime.strptime(s, fmt)
        except ValueError:
            continue
    raise ValueError(f"bad datetime {s!r}")


def mins(td):
    return int(td.total_seconds() // 60)


def hhmm_to_min(s):
    h, m = s.strip().split(":")
    return int(h) * 60 + int(m)


# ------------------------------------------------------------------- notion io
def load_store(name):
    with open(os.path.join(STORE, f"{name}.json")) as fh:
        return json.load(fh)


def props(row):
    """Flatten a Notion row's properties to {name: value}."""
    return {k: v.get("value") for k, v in row["properties"].items()}


# --------------------------------------------------------------- technical log
SECTOR_RE = re.compile(
    r"^\s*(\d+)\s*\|\s*(\S+)\s*\|\s*([A-Z]{3})\s*\|\s*([A-Z]{3})\s*\|\s*"
    r"(\d{2}:\d{2})\s*\|\s*(\d{2}:\d{2})\s*\|\s*(\d+:\d{2})\s*$"
)


def parse_techlog(path):
    text = open(path).read()
    head = text.split("\n")[1] if "\n" in text else ""
    m_page = re.search(r"Page\s+(TL-\d+)", text)
    m_ac = re.search(r"Aircraft\s+(\S+)", text)
    m_crew = re.search(r"Crew\s+(\d+)", text)
    m_date = re.search(r"Date\s+(\d{4}-\d{2}-\d{2})", text)
    m_sup = re.search(r"Supersedes\s+(TL-\d+)", text)
    day = dt.datetime.strptime(m_date.group(1), "%Y-%m-%d")

    sectors = []
    prev_on = None
    for line in text.split("\n"):
        m = SECTOR_RE.match(line)
        if not m:
            continue
        idx, flight, frm, to, off_s, on_s, blk = m.groups()
        off = day + dt.timedelta(
            hours=int(off_s[:2]), minutes=int(off_s[3:])
        )
        on = day + dt.timedelta(hours=int(on_s[:2]), minutes=int(on_s[3:]))
        # Legs may cross UTC midnight: roll forward past the previous on-blocks.
        if prev_on is not None:
            while off < prev_on:
                off += dt.timedelta(days=1)
        while on < off:
            on += dt.timedelta(days=1)
        prev_on = on
        sectors.append(
            {
                "idx": int(idx),
                "flight": flight,
                "from": frm,
                "to": to,
                "off": off,
                "on": on,
                "block": hhmm_to_min(blk),
            }
        )

    return {
        "page": m_page.group(1),
        "aircraft": m_ac.group(1),
        "crew": m_crew.group(1),
        "date": m_date.group(1),
        "supersedes": m_sup.group(1) if m_sup else None,
        "hotel": "Accommodation: Hotel" in text,
        "sectors": sectors,
        "path": os.path.basename(path),
        "head": head,
    }


def load_techlogs():
    pages = {}
    for p in sorted(glob.glob(os.path.join(DATA, "techlog", "*.txt"))):
        tl = parse_techlog(p)
        pages[tl["page"]] = tl
    superseded = {tl["supersedes"] for tl in pages.values() if tl["supersedes"]}
    for pid, tl in pages.items():
        tl["superseded"] = pid in superseded
    return pages


# ------------------------------------------------------------ duty control log
def parse_calllog(path):
    text = open(path).read()
    m_id = re.search(r"call log\s+(VN-\d+)", text)
    m_log = re.search(r"Logged\s+(\d{4}-\d{2}-\d{2})\s+(\d{2}:\d{2})\s+base local", text)
    logged_local = dt.datetime.strptime(
        f"{m_log.group(1)} {m_log.group(2)}", "%Y-%m-%d %H:%M"
    )
    body = text.split("base local", 1)[1]
    m_staff = re.search(r"staff number (\d+)", text)
    m_duty = re.search(r"[Dd]uty reference ([A-Z0-9-]+)", text)

    rec = {
        "id": m_id.group(1),
        "logged_local": logged_local,
        "logged_utc": to_utc(logged_local),
        "staff": m_staff.group(1) if m_staff else None,
        "duty": m_duty.group(1).rstrip(".;,") if m_duty else None,
        "kind": "routine",
        "text": text,
        "path": os.path.basename(path),
    }

    day = logged_local.date()
    if "Delayed reporting notice" in text:
        rec["kind"] = "delayed_report"
        m = re.search(
            r"Original planned report (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) base local,"
            r" delayed to (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) base local",
            text,
        )
        rec["orig_local"] = dt.datetime.strptime(
            f"{m.group(1)} {m.group(2)}", "%Y-%m-%d %H:%M"
        )
        rec["delayed_local"] = dt.datetime.strptime(
            f"{m.group(3)} {m.group(4)}", "%Y-%m-%d %H:%M"
        )
    elif "Called out" in text:
        rec["kind"] = "callout"
        m = re.search(r"signing on for positioning at (\d{2}:\d{2}) base local", text)
        t = dt.datetime.strptime(m.group(1), "%H:%M").time()
        signon = dt.datetime.combine(day, t)
        # A sign-on earlier in the clock than the log entry belongs to the next day.
        if signon < logged_local - dt.timedelta(hours=12):
            signon += dt.timedelta(days=1)
        rec["signon_local"] = signon
        m_ap = re.search(r"Taxi to (.+?) airport", text)
        rec["airport_text"] = m_ap.group(1) if m_ap else None
    elif "Post-flight positioning" in text:
        rec["kind"] = "post_positioning"
        m = re.search(
            r"Positioned from ([A-Z]{3}) to ([A-Z]{3}) after on-blocks,"
            r" arriving (\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}) base local",
            text,
        )
        rec["from"], rec["to"] = m.group(1), m.group(2)
        rec["arrive_local"] = dt.datetime.strptime(
            f"{m.group(3)} {m.group(4)}", "%Y-%m-%d %H:%M"
        )
    elif "Standby check-in" in text:
        rec["kind"] = "standby_checkin"
        # An airport public-address announcement places the standby at the airport.
        rec["at_airport"] = "public address" in text.lower()
    return rec


def load_calllog():
    """Return call-log entries keyed by '<VN id>@<log date>'.

    Identifiers are reused across days (e.g. VN-127 on 09-08 and 09-09), so the
    identifier alone is not unique; each record keeps its bare id in ['id'].
    """
    out = {}
    for p in sorted(glob.glob(os.path.join(DATA, "duty-control", "*.txt"))):
        r = parse_calllog(p)
        out[f"{r['id']}@{r['logged_local'].date()}"] = r
    return out


if __name__ == "__main__":
    tls = load_techlogs()
    vns = load_calllog()
    print(f"techlog pages: {len(tls)}  superseded: {sum(t['superseded'] for t in tls.values())}")
    print(f"call log entries: {len(vns)}")
    import collections

    print(collections.Counter(v["kind"] for v in vns.values()))
    print("hotel pages:", [p for p, t in tls.items() if t["hotel"]])
    print("supersede chains:", [(p, t["supersedes"]) for p, t in tls.items() if t["supersedes"]])
