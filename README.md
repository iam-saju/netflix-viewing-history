# Netflix viewing history

Run `python3 clean.py` with Python 3.9 or later. Place the two unchanged source files in `data/` first.

- `Netflix title catalog, November 2026.csv`
- `Netflix viewing events export, 17 Aug to 16 Nov 2026.csv`

The script writes three CSVs in the same directory. All 5,000 event IDs are unique. Use only train.csv for fitting and reserve holdout.csv for evaluation.

| File | Events | Coverage |
| --- | ---: | --- |
| train.csv | 4,461 | August 17 through November 9, 2026 |
| holdout.csv | 359 | November 10 through 16, 2026, the final seven calendar days |
| unmatched.csv | 180 | Both periods, identified by split and excluded from modeling |

## Cleaning decisions

- The 300 catalog IDs are unique. TT-0412 (65 events), TT-0347 (61) and TT-0588 (54) have no match. Examples include EV-000002, EV-000003 and EV-000093. The export has no title names to support remapping. Revisit these rows when a corrected catalog is available.
- 74 watch times are blank, including EV-000030, EV-000466 and EV-000490. Another 46 exceed eight hours. Observed durations jump from at most 3,600 seconds to 31,300 or more. Use eight hours as a conservative anomaly threshold. Replace both groups with 1,821 seconds, the median of valid matched training observations. The watch_issue column distinguishes missing and outlier values from observed durations.
- All completion flags parse as booleans. Store them as lowercase true or false. Flag the nine completions under 60 seconds for review in short_completion. A resumed session can finish quickly, so preserve the recorded outcome. Ten catalog titles lack runtime and session length alone cannot establish completion.
- Replace 135 blank device types and 49 blank countries with unknown to avoid guessing.
