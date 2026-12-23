import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import numpy as np

from river_atlas import compare_months, read_data, station_matches
from river_atlas.__main__ import main
from river_atlas.core import DATA


class CalendarExportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.frame = read_data(DATA)

    def run_report(self, *args):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(main(list(map(str, args))), 0)
        return json.loads(output.getvalue())

    def test_calendar_sensitivity(self):
        report = self.run_report(DATA, 14, 13, "O2")
        for key, months, mean in [("shared_months", 147, .079082), ("same_dates", 139, .096367)]:
            result = report[key]
            self.assertEqual(result["shared_months"], months)
            self.assertAlmostEqual(result["mean_difference"], mean, places=6)
            self.assertEqual(result["shared_dates"], 141)

    def test_pandas_ids_and_numpy_years_export_as_json(self):
        ids = self.frame.id
        station = ids[ids == 14].iloc[0]
        result = compare_months(self.frame, station, np.int64(13), "O2",
                                np.int32(2000), np.int64(2021))
        self.assertEqual(json.loads(json.dumps(result, allow_nan=False))["station"], 14)

    def test_ambiguous_options_are_not_silently_converted(self):
        for arg in ("false", "true", 0, None):
            with self.assertRaisesRegex(ValueError, "same_dates"):
                compare_months(self.frame, 14, 13, "O2", same_dates=arg)
        for arg in (True, 14.5, "14"):
            with self.assertRaises(ValueError):
                station_matches(self.frame, arg, "O2")

    def test_different_days_are_not_a_zero_difference(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "two stations.csv"
            path.write_text("id;date;O2;NO3;NO2;SO4;PO4;CL\n"
                            "1;01.02.2010;5;;;;;\n2;02.02.2010;4;;;;;\n", encoding="utf8")
            report = self.run_report(path, 1, 2, "O2", "--start", 2010, "--end", 2010)
            self.assertIsNone(report["same_dates"])
            self.assertEqual(report["shared_months"]["mean_difference"], 1)
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                main([str(path), "1", "2", "O2", "--start", "2011"])
            self.assertEqual(error.exception.code, 2)
