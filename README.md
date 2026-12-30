# Taiwan Strait activity, 2020–2026

[中文说明](docs/README.zh-CN.md) · [Data dictionary](docs/dictionary.md) · [Methods](docs/methods.md) · [Source and reuse](NOTICE.md)

**Jingye Liu (Alex)** · Research dataset · Snapshot through 5 November 2026

How many aircraft sorties and naval vessels did Taiwan's Ministry of National Defense report around Taiwan each day? This repository turns 2,032 public bulletins into a continuous calendar and identifies the 1,410 days with sufficiently comparable reporting. Each selected observation links back to its bulletin.

**Start with [comparable_daily.csv](data/derived/comparable_daily.csv)** for 24-hour reports with both counts and a publication time. Use [calendar.csv](data/derived/calendar.csv) to study gaps and reporting changes. A blank count means unknown. An explicit zero means the bulletin reported none.

![Monthly mean aircraft sorties and naval counts with the number of eligible days per month, December 2022 to October 2026](docs/monthly.png)

The chart uses eligible days only. It omits November 2022 and November 2026 because the comparable series covers only part of each month. Naval units vary by report. Monthly values describe the published observations and cannot establish intent, risk or a market effect.

## Files

| File | Rows | Unit and purpose |
|---|---:|---|
| [Bulletins](data/source/bulletins.csv) | 2,032 | One extracted notice with original source URL, counts, timestamps and exception flags |
| [Disagreements](data/source/conflicts.csv) | 6 | Conflicting candidates retained for review |
| [Full calendar](data/derived/calendar.csv) | 2,241 | Every date from 17 Sep 2020 through 5 Nov 2026, including 238 dates without a catalogue entry |
| [Comparable observations](data/derived/comparable_daily.csv) | 1,410 | Eligible report dates from 16 Nov 2022 through 5 Nov 2026 |
| [Annual coverage](data/derived/annual_summary.csv) | 7 | Report and sample counts, plus means over eligible days |
| [Study windows](data/source/study_windows.csv) | 1,933 | Date boundaries for 916 stock and 1,017 prediction-market observations |
| [Study predictors](data/derived/study_predictors.csv) | 1,933 | Aircraft sums and naval means within each study window |

The two study samples overlap. Their combined row count must not be interpreted as independent military events. The [study notes](docs/methods.md#market-study) explain how to use these files without distributing third-party market series.

## Use the data

All tables are UTF-8 CSV with a header. This example uses Python's standard library. Run it from the repository root.

```python
import csv
from statistics import mean

with open('data/derived/comparable_daily.csv', encoding='utf-8', newline='') as f:
    rows = [r for r in csv.DictReader(f) if r['report_date'].startswith('2024-')]
print(len(rows), round(mean(int(r['aircraft_perimeter_sorties']) for r in rows), 2))
# 361 13.57
```

## Reproduce and verify

The bulletin extract and study dates are the starting inputs. Python 3.10 or later is sufficient. No account, API key, market subscription or network connection is needed.

```sh
python3 scripts/build.py --check
python3 -m unittest discover -s tests -v
```

To regenerate all four derived tables, run `python3 scripts/build.py`. To recreate the optional chart, install Matplotlib (`python3 -m pip install -r requirements-plot.txt`) and run `python3 scripts/plot.py`. [SHA256SUMS](SHA256SUMS) records the distributed data and figure. GitHub Actions checks the tables and tests on pushes and pull requests.

## Provenance and citation

The original compilation used text extraction, OCR, AI-assisted processing and targeted review. The archive was not checked manually field by field. The scripts here start from the structured extract. They reproduce the selection and aggregation steps, not the original OCR or the paper's regressions.

Suggested citation: Liu, Jingye (2026). *Taiwan Strait activity, 2020–2026* [Dataset, snapshot of 5 November 2026]. Source bulletins by the Ministry of National Defense, Republic of China (Taiwan). See [attribution and terms](NOTICE.md).

To report a correction, include the report date, bulletin ID, field name and supporting source URL.
