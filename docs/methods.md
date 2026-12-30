# From notices to daily observations

[Overview](../README.md) · [Field definitions](dictionary.md) · [Attribution](../NOTICE.md)

## Source boundary

The original collection spans 17 September 2020 to 5 November 2026. The archive inventory logged 2,032 notices, 3,815 distinct available attachments processed and 24 unavailable attachment links. Links can refer to the same file. These are archival counts, not a fresh assessment of live links.

The original workflow combined web text, PDF text layers and optical character recognition of documents and images. AI-assisted extraction and manual spot checks can both introduce errors. Taiwan Strait Monitor and Taiwan Strait Watch served as secondary comparisons. The public record table contains the author's extracted Ministry bulletin fields. It omits the other compilations, raw attachments, OCR text, device paths and market data.

The 5 November snapshot was checked against the 8 December 2026 analysis tables. All 2,241 dates agree on aircraft and naval counts, including blanks. The original comparison was conducted against local files. The automated checks in this repository verify the public snapshot independently of those files.

## Which bulletin represents a date?

1. Group notices by effective report date. Retain catalogue dates for audit. Bulletin [82645](https://www.mnd.gov.tw/news/plaact/82645) was listed on 28 February 2024. Its title and attachment support 29 February, so it is indexed on leap day.
2. Prefer a unique 24-hour window ending on the report date. On 20 May 2024 this selects 82993. The additional evening notice 82995 stays in the bulletin file.
3. If multiple qualifying records agree on the nine count fields and five time fields, keep the lowest ID. The duplicate pairs on 16 April and 3 November 2024 each contribute one observation.
4. Keep a single untimed or nonstandard notice as a calendar candidate. Where several reports cannot be reconciled, retain all IDs and leave the daily counts empty. Preserve days without a notice.
5. To enter the comparable sample a selected notice must report perimeter totals, a 24-hour window, a documented publication time, aircraft sorties and a naval count. Every included observation window ends on the effective report date. This is a definition of comparability, not a guarantee of measurement accuracy.

## Coverage accounting

Of 2,241 days, 2,003 have at least one bulletin. Exactly 1,977 days have a selected bulletin. The following table assigns the first applicable reason to each day, in processing order.

| Status | Days | Interpretation |
|---|---:|---|
| no_catalogue_entry | 238 | No archived entry on this date |
| multiple_bulletins_review_needed | 26 | No unique or identical qualifying notice |
| different_scope | 427 | Earlier aircraft-type lists describe a different reporting area |
| unknown_window | 99 | Duration could not be established |
| other_window | 7 | Documented duration of 23, 25 or 26 hours |
| missing_publication | 9 | No unambiguous publication timestamp |
| missing_aircraft | 20 | No usable perimeter aircraft total |
| missing_navy | 5 | No usable naval count |
| included | 1,410 | All eligibility checks passed |

The perimeter format first appears on 6 August 2022. The first eligible day is 16 November 2022. Of the 1,451 calendar days from then through the cutoff, 41 are excluded. Never fill these gaps with zero. Eligible reports include 89 explicit aircraft zeros and 8 naval zeros. Some excluded dates coincide with unusual observation windows, so gaps may be informative.

Six bulletins have conflicting values. The disputed field stays empty. Two disagreements concern non-core fields (official vessels and balloons), so those reports still qualify for the two-count series. A missing unit occurs for the eight explicit naval zeros. Among the other eligible rows, 729 use 艘 (vessels) and 673 use 艘次 (vessel appearances). Counts cannot identify distinct ships across days.

## Market study

The study *Military Signals and Market Responses: Evidence from the Taiwan Strait* used two complete-case samples. The released window list preserves the author's date choices after exclusions. It cannot determine which financial inputs were missing or reconstruct the market outcomes.

| Sample | First to last observation | Complete cases | Original panel rows |
|---|---|---:|---:|
| stock | 17 Nov 2022 – 5 Nov 2026 | 916 | 1,661 |
| prediction | 13 Oct 2023 – 3 Nov 2026 | 1,017 | 1,077 |

Each interval includes every eligible calendar report from its first through last date. The script rejects windows containing a missing or ineligible date. It checks publication on the report date before the applicable cutoff (Taipei time). In this snapshot all eligible reports were published by 10:00. A recorded publication time does not establish when traders first learned about an event.

- **Stock.** The window starts one calendar day after the previous observed Taiwan trading session and ends on the current trading day at 13:30. The 21 November 2022 window covers three reports. Aircraft sum to 39 and the reported naval counts average 10/3.
- **Prediction.** Each included date contributes one report. The source price series uses buckets spanning 20:00–23:00 Taipei time. The final analysis uses 23:00 as the conservative endpoint. Treating a bucket as a precise 20:00 quote would misstate the timing.
- **Aggregation.** Sum aircraft sorties and take the arithmetic mean of daily naval counts. For the paper's aircraft regressor, divide the sum by 10. The public predictors match the original complete-case counts on every study date (naval mean tolerance 1e-12). Match your own licensed outcomes by sample and last report date. A gap between retained windows can correspond to an excluded session.

To build a new study, construct a fresh window list from your own trading calendar and coverage rules. The included windows encode the original sample selection. Changes to publication times or market cutoffs require reassessing the alignment.
