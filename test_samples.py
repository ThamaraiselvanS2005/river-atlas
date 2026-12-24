import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from pandas.testing import assert_frame_equal

from river_atlas import TARGETS, read_data, read_samples
from river_atlas.__main__ import main


class SampleTests(unittest.TestCase):
    def result(self, *args):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(main([*args, "--field"]), 0)
        return json.loads(output.getvalue())

    def test_calendar_reverses_direction(self):
        args = ("examples/field.csv", "1", "2", "O2")
        report = self.result(*args)
        monthly = report["shared_months"]
        self.assertEqual(monthly["start"], 2025)
        self.assertEqual(monthly["mean_difference"], 1)
        matched = report["same_dates"]
        self.assertEqual(matched["mean_difference"], -0.5)
        self.assertEqual(matched["readings"], [2, 2])

    def test_matches_original(self):
        result = self.result("PB_All_2000_2021.csv", "14", "13", "O2")["shared_months"]
        self.assertEqual(result["shared_months"], 147)
        self.assertAlmostEqual(result["mean_difference"], 0.0791, places=4)

    def test_field_reader_preserves_all_reference_measurements(self):
        path = Path(__file__).with_name("PB_All_2000_2021.csv")
        reference = read_data(path)
        for indicator in TARGETS:
            with self.subTest(indicator=indicator):
                field = read_samples(path, indicator)
                # Inputs may arrive out of order. Compare each station-day,
                # including blank readings, before any monthly aggregation.
                field = field.sort_values(["date", "id"]).reset_index(drop=True)
                assert_frame_equal(
                    reference[["id", "date", indicator]], field,
                    check_exact=True, check_dtype=False,
                )

    def test_zero_blank_and_duplicate(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "field.csv"
            header = "\ufeffid;date;O2\n1;29.02.2024;0\n"
            path.write_text(header + "2;29.02.2024;\n", encoding="utf8")
            values = read_samples(path, "O2").O2
            self.assertEqual(values[0], 0)
            self.assertTrue(values.isna()[1])
            for row in ["1;2024-02-29;4", "2;2025-02-29;0", "0;2024-02-29;1",
                        "2;2024-02-29;NaN", "2;2024-02-29;1e500", "2;2024-02-29;-1"]:
                path.write_text(header + row, encoding="utf8")
                with self.assertRaises(ValueError):
                    read_samples(path, "O2")

    def test_quoted_headers_and_numeric_underflow(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "field.csv"
            for sep in [",", ";"]:
                header = sep.join(['"field ""A""; note, label"', "id", "date", "O2"])
                for raw in ["0e-500", "1e-500"]:
                    row = sep.join(["note", "1", "2025-01-01", raw])
                    path.write_text(header + "\n" + row, encoding="utf-8")
                    with self.subTest(separator=sep, reading=raw):
                        if raw == "0e-500":
                            self.assertEqual(read_samples(path, "O2").O2.iloc[0], 0)
                        else:
                            with self.assertRaisesRegex(ValueError, "line 2"):
                                read_samples(path, "O2")

    def test_error_does_not_echo_measurement(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "field.csv"
            path.write_text("id,date,O2\n1,2024-01-01,PRIVATE", encoding="utf8")
            output = io.StringIO()
            with redirect_stderr(output), self.assertRaises(SystemExit) as error:
                main([str(path), "1", "2", "O2", "--field"])
            self.assertEqual(error.exception.code, 2)
            self.assertNotIn("PRIVATE", output.getvalue())
