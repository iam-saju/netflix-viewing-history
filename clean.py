import csv
from datetime import date, timedelta
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parent / "data"
END = date(2026, 11, 16)
CUTOFF = END - timedelta(days=6)


def read(name):
    with (DATA / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def main():
    catalog = read("Netflix title catalog, November 2026.csv")
    events = read("Netflix viewing events export, 17 Aug to 16 Nov 2026.csv")
    ids = {row["title_id"] for row in catalog}
    assert len(ids) == len(catalog) and "" not in ids
    assert len(events) == len({r["event_id"] for r in events}) == 5000
    groups = {"train": [], "holdout": [], "unmatched": []}
    for row in sorted(events, key=lambda r: (r["event_datetime"], r["event_id"])):
        day = date.fromisoformat(row["event_datetime"])
        assert date(2026, 8, 17) <= day <= END
        row["split"] = "train" if day < CUTOFF else "holdout"
        assert row["completed"] in ("True", "False")
        row["completed"] = row["completed"].lower()
        for key in ("device_type", "country"):
            row[key] = row[key].strip() or "unknown"
        raw = row["watch_seconds"]
        seconds = int(raw) if raw else None
        row["watch_issue"] = ("missing" if seconds is None else
                              "outlier" if not 0 <= seconds <= 8 * 3600 else "none")
        row["short_completion"] = str(
            row["completed"] == "true" and seconds is not None and seconds < 60
        ).lower()
        group = row["split"] if row["title_id"] in ids else "unmatched"
        groups[group].append(row)

    replacement = round(median(int(r["watch_seconds"]) for r in groups["train"]
                               if r["watch_issue"] == "none"))
    print("Training median", replacement)
    assert sum(map(len, groups.values())) == len(events)
    for name, rows in groups.items():
        for row in rows:
            if row["watch_issue"] != "none":
                row["watch_seconds"] = replacement
        print(name, len(rows), rows[0]["event_datetime"], rows[-1]["event_datetime"])
        with (DATA / f"{name}.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=events[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
