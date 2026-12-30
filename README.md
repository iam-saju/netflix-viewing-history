# Netflix viewing history

Run `python3 clean.py` with Python 3.9 or later. Place the two unchanged source files in `data/` first.

- `Netflix title catalog, November 2026.csv`
- `Netflix viewing events export, 17 Aug to 16 Nov 2026.csv`

The script writes three CSVs in the same directory. All 5,000 event IDs are unique. Use only train.csv for fitting and reserve holdout.csv for evaluation.

| File | Events | Coverage |
| --- | ---: | --- |
| train.csv | 4,361 | August 17 through November 9, 2026 |
| holdout.csv | 344 | November 10 through 16, 2026 |

## Cleaning rules

Apply exclusions in order so each event counts once.

| Rule | Removed | Remaining |
| --- | ---: | ---: |
| Original export | 0 | 5,000 |
| Title ID absent from catalog | 180 | 4,820 |
| Blank watch_seconds | 69 | 4,751 |
| watch_seconds above 14,400 | 46 | 4,705 |

Five of the 74 blank watch times also had unmatched IDs. Exactly 14,400 seconds is allowed.

Recalculate completed as True when watch_seconds reaches at least 90% of runtime_minutes × 60. For the 103 retained events without a catalog runtime, set completed to False and runtime_missing to True. Treat those flags as unknown outcomes when analyzing completion rates. Preserve device_type and country as supplied, including blanks.

November 10 belongs to holdout because November 10–16 are the final seven calendar days. No holdout observations are used to estimate training values.

## Validation

Checked the generated files against the original export and catalog. Every eligible ID appears exactly once, each date falls on the correct side of the cutoff, and all completion flags agree with the rule above. Training has 1,078 confirmed completions and 96 missing runtimes. Holdout has 87 confirmed completions and 7 missing runtimes.
