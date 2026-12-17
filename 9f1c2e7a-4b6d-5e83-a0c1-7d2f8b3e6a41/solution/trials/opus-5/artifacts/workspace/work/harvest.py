"""Harvest helper: merge Notion search/query result files into per-database JSON stores.

Reads raw tool-result JSON files (saved by the MCP layer) given as argv paths,
dedupes rows by page id, and writes /workspace/work/store/<db>.json.
"""
import json
import os
import sys

STORE = "/workspace/work/store"
os.makedirs(STORE, exist_ok=True)


def load_rows(path):
    with open(path) as fh:
        d = json.load(fh)
    out = d.get("output")
    if isinstance(out, str) or out is None:
        return []
    return out.get("results", []) or []


def main(paths):
    by_db = {}
    for p in paths:
        try:
            rows = load_rows(p)
        except Exception as exc:  # noqa: BLE001 - report and continue
            print(f"skip {p}: {exc}")
            continue
        for r in rows:
            db = r.get("parent_id")
            if not db:
                continue
            by_db.setdefault(db, {})[r["id"]] = r

    for db, rows in sorted(by_db.items()):
        path = os.path.join(STORE, f"{db}.json")
        existing = {}
        if os.path.exists(path):
            with open(path) as fh:
                existing = {r["id"]: r for r in json.load(fh)}
        existing.update(rows)
        with open(path, "w") as fh:
            json.dump(list(existing.values()), fh)
        print(f"{db}: +{len(rows)} -> {len(existing)} total")


if __name__ == "__main__":
    main(sys.argv[1:])
