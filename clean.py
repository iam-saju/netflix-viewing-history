import csv
from datetime import date, timedelta
from pathlib import Path
from collections import Counter

DATA = Path(__file__).resolve().parent / "data"
END = date(2026, 11, 16)
CUTOFF = END - timedelta(days=6)


def read(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    catalog = read("Netflix title catalog, November 2026.csv")
    events = read("Netflix viewing events export, 17 Aug to 16 Nov 2026.csv")
    runtimes = {r["title_id"]: int(r["runtime_minutes"] or 0) for r in catalog}
    assert len(runtimes) == len(catalog) and "" not in runtimes
    assert len(events) == len({r["event_id"] for r in events}) == 5000
    groups = {"train": [], "holdout": []}
    dropped = Counter()
    print("Input", len(events))
    for row in sorted(events, key=lambda r: (r["event_datetime"], r["event_id"])):
        if row["title_id"] not in runtimes:
            dropped["unmatched"] += 1
            continue
        if not row["watch_seconds"].strip():
            dropped["blank"] += 1
            continue
        seconds = int(row["watch_seconds"])
        if seconds > 14400:
            dropped["over_limit"] += 1
            continue
        assert seconds >= 0
        minutes = runtimes[row["title_id"]]
        row["runtime_missing"] = minutes == 0
        row["completed"] = minutes > 0 and seconds >= minutes * 54  # 90% of 60
        day = date.fromisoformat(row["event_datetime"])
        assert date(2026, 8, 17) <= day <= END
        groups["train" if day < CUTOFF else "holdout"].append(row)

    print("Dropped", dict(dropped))
    assert sum(map(len, groups.values())) + sum(dropped.values()) == len(events)
    for name, rows in groups.items():
        print(name, len(rows), rows[0]["event_datetime"], rows[-1]["event_datetime"],
              "missing runtime", sum(r["runtime_missing"] for r in rows),
              "completed", sum(r["completed"] for r in rows))
        with (DATA / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
