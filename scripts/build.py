"""Rebuild the public calendar, comparable subsample and study predictors offline."""
import argparse
import csv
import io
from collections import defaultdict, Counter
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'data/source'
OUT = ROOT / 'data/derived'
FIRST = date(2020, 9, 17)
LAST = date(2026, 11, 5)
AIR, NAVY = 'aircraft_perimeter_sorties', 'navy_vessels'
PUB = 'mnd_published_at_tpe'
COUNTS = [AIR, NAVY, 'listed_aircraft_sorties', 'official_vessels', 'coast_guard_vessels',
          'risky_airspace_subset', 'median_line_sorties', 'balloons', 'balloons_mapped']
TIMES = ['activity_date', 'observation_start_tpe', 'observation_end_tpe', PUB, 'document_time_tpe']


def read(file):
    with file.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))


def dates(first, last):
    for i in range((last - first).days + 1):
        yield (first + timedelta(days=i)).isoformat()


def choose(group, day):
    """Never sum same-day notices. Collapse duplicates only on matching counts and times."""
    if not group:
        return None, 'no_catalogue_entry'
    exact = [r for r in group if r['window_hours'] == '24' and r['observation_end_tpe'][:10] == day]
    if len(exact) == 1:
        return exact[0], 'one_verified_24h_window'
    if len(group) == 1:
        return group[0], 'one_bulletin_window_unverified'
    if len(exact) > 1 and len({tuple(r[k] for k in COUNTS + TIMES) for r in exact}) == 1:
        return min(exact, key=lambda r: int(r['record_id'])), 'duplicate_identical_24h_reports'
    return None, 'multiple_bulletins_review_needed'


def reason(record, selection):
    if record is None:
        return selection
    if record['measure_type'] != 'perimeter_aggregate':
        return 'different_scope'
    if record['window_hours'] != '24':
        return 'other_window' if record['window_hours'] else 'unknown_window'
    if not record[PUB]:
        return 'missing_publication'
    if record[AIR] == '':
        return 'missing_aircraft'
    if record[NAVY] == '':
        return 'missing_navy'
    return 'included'


def calendar(bulletins):
    grouped = defaultdict(list)
    for row in bulletins:
        grouped[row['effective_report_date']].append(row)
    result = []
    for day in dates(FIRST, LAST):
        group = grouped[day]
        record, selection = choose(group, day)
        status = reason(record, selection)
        entry = dict(report_date=day, bulletin_count=len(group),
                     record_ids=';'.join(r['record_id'] for r in group),
                     selection_status=selection, primary_record_id=(record or {}).get('record_id', ''),
                     eligible=int(status == 'included'), sample_status=status)
        for k in [AIR, NAVY, 'navy_reported_unit', 'listed_aircraft_sorties', 'measure_type',
                  'activity_date', 'observation_start_tpe', 'observation_end_tpe',
                  'window_hours', PUB, 'unresolved_conflict_fields', 'source_url']:
            entry[k] = (record or {}).get(k, '')
        result.append(entry)
    return result


def study_predictors(days, windows):
    lookup = {d['report_date']: d for d in days if d['eligible']}
    result = []
    for window in windows:
        first = date.fromisoformat(window['first_report_date'])
        last = date.fromisoformat(window['last_report_date'])
        if first > last:
            raise ValueError(f'Reversed study window: {window}')
        reports = [lookup[day] for day in dates(first, last)]  # Missing reports must fail.
        cutoff = '13:30' if window['sample'] == 'stock' else '23:00'
        for r in reports:
            stamp = datetime.fromisoformat(r[PUB])
            if stamp.date().isoformat() != r['report_date'] or stamp.strftime('%H:%M') >= cutoff:
                raise ValueError(f'Review market alignment for {r["report_date"]}')
        result.append(dict(**window, report_count=len(reports),
                           aircraft_sum=sum(int(r[AIR]) for r in reports),
                           navy_mean=mean(int(r[NAVY]) for r in reports)))
    return result


def build():
    days = calendar(read(SOURCE / 'bulletins.csv'))
    comparable = [d for d in days if d['eligible']]
    windows = study_predictors(days, read(SOURCE / 'study_windows.csv'))
    annual = []
    for year in range(FIRST.year, LAST.year+1):
        rows = [r for r in days if r['report_date'].startswith(str(year))]
        selected = [r for r in rows if r['eligible']]
        annual.append(dict(year=year, calendar_days=len(rows), bulletins=sum(r['bulletin_count'] for r in rows),
                           days_with_bulletin=sum(bool(r['bulletin_count']) for r in rows),
                           eligible_days=len(selected),
                           mean_aircraft=f"{mean(int(r[AIR]) for r in selected):.2f}" if selected else '',
                           mean_navy=f"{mean(int(r[NAVY]) for r in selected):.2f}" if selected else ''))
    return {'calendar.csv': days, 'comparable_daily.csv': comparable,
            'annual_summary.csv': annual, 'study_predictors.csv': windows}


def encode(rows):
    buf = io.StringIO(newline='')
    writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue().encode('utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check committed files without writing')
    args = parser.parse_args()
    tables = build()
    for filename, rows in tables.items():
        path = OUT / filename
        data = encode(rows)
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                raise SystemExit(f'Out of date: {filename}')
        else:
            OUT.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        print(f'{filename}: {len(rows):,} rows')
    print(dict(Counter(r['sample_status'] for r in tables['calendar.csv'])))
