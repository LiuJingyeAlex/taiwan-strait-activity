"""Integrity checks for the 2026-11-05 snapshot. All tests run without network access."""
from collections import Counter
from datetime import datetime
import unittest

from scripts import build as b


class TestRelease(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = b.read(b.SOURCE / 'bulletins.csv')
        cls.records = {r['record_id']: r for r in cls.rows}
        cls.output = b.build()
        cls.days = {d['report_date']: d for d in cls.output['calendar.csv']}
        cls.sample = cls.output['comparable_daily.csv']

    def test_traceability(self):
        self.assertEqual(len(self.records), 2032)
        self.assertCountEqual([r['record_id'] for r in self.rows],
                              [k for d in self.days.values() for k in d['record_ids'].split(';') if k])
        for key, row in self.records.items():
            self.assertTrue(key.isdigit())
            self.assertEqual(row['source_url'], 'https://www.mnd.gov.tw/news/plaact/' + key)
            for field in b.COUNTS:
                self.assertTrue(row[field] == '' or row[field].isdigit(), (key, field))
            if row['window_hours']:
                start, end = [datetime.fromisoformat(row[t]) for t in b.TIMES[1:3]]
                self.assertEqual((end - start).total_seconds(), 3600*int(row['window_hours']))

    def test_calendar(self):
        self.assertEqual(len(self.days), 2241)
        self.assertEqual(list(self.days), list(b.dates(b.FIRST,b.LAST)))
        self.assertEqual(sum(d['bulletin_count'] > 0 for d in self.days.values()), 2003)
        for day in self.days.values():
            if day['primary_record_id']:
                self.assertEqual(self.records[day['primary_record_id']]['effective_report_date'],
                                 day['report_date'])
            else:
                self.assertEqual((day[b.AIR], day[b.NAVY], day['eligible']), ('', '', 0))

    def test_selection(self):
        for date, key in [('2024-04-16','82860'), ('2024-11-03','83650')]:
            day = self.days[date]
            self.assertEqual(day['selection_status'], 'duplicate_identical_24h_reports')
            self.assertEqual(day['primary_record_id'], key)
        self.assertEqual(self.days['2024-05-20']['primary_record_id'], '82993')
        self.assertEqual(self.days['2022-11-13']['primary_record_id'], '')
        self.assertEqual(self.records['82645']['catalogue_date'], '2024-02-28')
        self.assertEqual(self.days['2024-02-29']['primary_record_id'], '82645')

    def test_conflicts(self):
        conflicts = b.read(b.SOURCE / 'conflicts.csv')
        self.assertEqual(len(conflicts), 6)
        for issue in conflicts:
            row = self.records[issue['record_id']]
            self.assertEqual(row['unresolved_conflict_fields'], issue['field'])
            self.assertEqual(row[issue['field']], '')
        self.assertEqual(self.days['2023-05-14']['eligible'], 0)
        self.assertEqual(self.days['2025-03-04']['eligible'], 1)

    def test_comparable(self):
        self.assertEqual(len(self.sample), 1410)
        self.assertEqual(self.sample[0]['report_date'], '2022-11-16')
        self.assertEqual(self.sample[-1]['report_date'], '2026-11-05')
        for day in self.sample:
            self.assertEqual(day['window_hours'], '24')
            self.assertEqual(day['measure_type'], 'perimeter_aggregate')
            self.assertTrue(day[b.PUB] and day[b.AIR] and day[b.NAVY])
            self.assertEqual(day['observation_end_tpe'][:10],day['report_date'])
        self.assertEqual(sum(d[b.AIR]=='0' for d in self.sample),89)
        self.assertEqual(sum(d[b.NAVY]=='0' for d in self.sample),8)
        self.assertEqual(self.days['2024-01-14'][b.AIR], '')
        self.assertEqual(self.days['2024-10-31'][b.NAVY], '')

    def test_market_windows(self):
        windows = self.output['study_predictors.csv']
        self.assertEqual(Counter(r['sample'] for r in windows), {'stock':916,'prediction':1017})
        seen = {}
        for row in windows:
            key = row['sample']
            self.assertGreater(row['first_report_date'], seen.get(key, ''))
            seen[key] = row['last_report_date']
            if key == 'prediction':
                self.assertEqual(row['report_count'], 1)
        example = next(r for r in windows if r['last_report_date']=='2022-11-21')
        self.assertEqual((example['report_count'], example['aircraft_sum']), (3,39))
        self.assertAlmostEqual(example['navy_mean'], 10/3)

    def test_no_missing_day_imputation(self):
        with self.assertRaises(KeyError):
            b.study_predictors(list(self.days.values()), [dict(
                sample='stock', first_report_date='2024-01-13', last_report_date='2024-01-14')])

    def test_snapshot_files(self):
        for name, records in self.output.items():
            self.assertEqual(b.encode(records), (b.OUT / name).read_bytes())


if __name__ == '__main__':
    unittest.main()
