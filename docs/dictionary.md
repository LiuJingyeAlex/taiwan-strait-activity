# Data dictionary

[Overview](../README.md) · [Selection rules](methods.md)

CSV files are UTF-8, comma separated, with ISO dates (YYYY-MM-DD). Times include the Taipei UTC+08:00 offset. IDs are strings. Empty cells mean unavailable, unresolved or inapplicable. Keep literal zeros.

## Bulletin fields

The key in [bulletins.csv](../data/source/bulletins.csv) is `record_id`. When a field also appears in the calendar, it describes only the selected bulletin.

| Field | Definition |
|---|---|
| record_id | Unique notice identifier on the ministry website |
| source_url | Original notice URL, preserved even if it later stops resolving |
| catalogue_date | Date on the catalogue listing |
| effective_report_date | Date used for group selection, with one documented leap-day correction |
| measure_type | Earlier aircraft_type_list or later perimeter_aggregate |
| activity_date | Activity start date in the extract, when available |
| observation_start_tpe | Explicit observation start timestamp |
| observation_end_tpe | Explicit observation end timestamp |
| window_hours | Observation duration in hours, empty if not established |
| mnd_published_at_tpe | Publication time explicitly labelled in source materials |
| document_time_tpe | Other document time, not used as publication time |
| aircraft_perimeter_sorties | Reported perimeter-wide aircraft sorties, including explicit zeros |
| navy_vessels | Reported naval count in the original unit |
| navy_reported_unit | 艘 for vessels or 艘次 for vessel appearances. A zero may have no unit |
| listed_aircraft_sorties | Sum from a type list with its own geographic and temporal scope |
| official_vessels | Count described as 公務船, separate from navy and coast guard |
| coast_guard_vessels | Count explicitly labelled 海警船 or CCG. Categories may overlap |
| risky_airspace_subset | Original field name for the reported geographic subset. Scope varies, sometimes combining median line and air defence identification zone. No risk score is implied |
| median_line_sorties | Separate median-line count where identifiable. A total of zero implies a zero subset |
| balloons | Reported balloon count, where available |
| balloons_mapped | Count on trajectory diagrams, which may cover only a subset |
| unresolved_conflict_fields | Disputed field names. See the conflict table |
| unavailable_attachments | Unavailable attachment links per bulletin, potentially repeated across bulletins |

The nine count fields reflect the November extraction. The December analysis checked the two main totals and used separate procedures for supplemental geographic measures. Do not infer the December study's revised subset variables from these auxiliary columns.

[conflicts.csv](../data/source/conflicts.csv) uses `record_id`, `field` (affected column) and `candidates` (pipe-separated alternatives). These values are retained for audit, without a preferred value.

## Calendar and comparable sample

The key in [calendar.csv](../data/derived/calendar.csv) and [comparable_daily.csv](../data/derived/comparable_daily.csv) is `report_date`. The second table is exactly the subset with `eligible = 1`.

| Field | Definition |
|---|---|
| report_date | Calendar day indexed by effective report date |
| bulletin_count | Count of notices associated with the day, including duplicates |
| record_ids | All matching IDs separated by semicolons |
| primary_record_id | Selected notice ID, blank when absent or ambiguous |
| selection_status | See selection values below |
| eligible | 1 if the date passes all sample rules, otherwise 0 |
| sample_status | First exclusion reason or included. See [coverage accounting](methods.md#coverage-accounting) |

The selection values are `no_catalogue_entry`, `multiple_bulletins_review_needed`, `one_verified_24h_window`, `one_bulletin_window_unverified` and `duplicate_identical_24h_reports`. “Verified” here refers only to a documented 24-hour observation window. A single report with a known nonstandard duration falls under the unverified category.

## Summaries and study dates

[annual_summary.csv](../data/derived/annual_summary.csv) is keyed by `year`. Within the snapshot, `calendar_days` counts all dates, `bulletins` counts all notices, `days_with_bulletin` counts distinct dates with notices and `eligible_days` counts retained days. `mean_aircraft` and `mean_navy` are unweighted daily means on retained dates, rounded to two decimals. Boundary years are incomplete.

[study_windows.csv](../data/source/study_windows.csv) and [study_predictors.csv](../data/derived/study_predictors.csv) are keyed by `sample` (stock or prediction) and `last_report_date` (study observation date). Dates run from `first_report_date` through `last_report_date`, inclusive. The derived table adds `report_count` (calendar reports), `aircraft_sum` (total sorties) and `navy_mean` (arithmetic mean in the reported daily units). No prices, index levels or contract histories appear in these files.
