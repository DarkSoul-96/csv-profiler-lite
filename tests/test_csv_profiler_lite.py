import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from csv_profiler_lite import infer_type, main, profile_file, profile_rows


class InferTypeTests(unittest.TestCase):
    def test_types(self):
        self.assertEqual(infer_type([]), "empty")
        self.assertEqual(infer_type(["1", "-2", "3"]), "integer")
        self.assertEqual(infer_type(["1.5", "2"]), "float")
        self.assertEqual(infer_type(["true", "No"]), "boolean")
        self.assertEqual(infer_type(["2026-01-01", "2026-12-31"]), "date")
        self.assertEqual(infer_type(["1", "abc"]), "text")


class ProfileRowsTests(unittest.TestCase):
    def test_counts_missing_unique_duplicates(self):
        profile = profile_rows(
            ["name", "score"],
            [["Ali", "10"], ["Mona", ""], ["Ali", "10"], ["Sara", "7"]],
        )
        self.assertEqual(profile["rows"], 4)
        self.assertEqual(profile["duplicate_rows"], 1)
        name, score = profile["column_profiles"]
        self.assertEqual((name["type"], name["unique"], name["missing"]),
                         ("text", 3, 0))
        self.assertEqual(name["top_values"][0], {"value": "Ali", "count": 2})
        self.assertEqual((score["type"], score["missing"]), ("integer", 1))
        self.assertEqual(score["numeric"]["min"], 7.0)
        self.assertEqual(score["numeric"]["max"], 10.0)
        self.assertEqual(score["numeric"]["median"], 10.0)

    def test_ragged_rows_are_padded_and_truncated(self):
        profile = profile_rows(["a", "b"], [["1"], ["2", "x", "extra"]])
        self.assertEqual(profile["column_profiles"][1]["missing"], 1)


class ProfileFileTests(unittest.TestCase):
    def _write(self, text):
        tmp = tempfile.NamedTemporaryFile(
            "w", suffix=".csv", delete=False, encoding="utf-8")
        tmp.write(text)
        tmp.close()
        self.addCleanup(Path(tmp.name).unlink)
        return tmp.name

    def test_semicolon_delimiter_autodetected(self):
        path = self._write("city;temp\nDubai;40\nCairo;35\n")
        profile = profile_file(path)
        self.assertEqual(profile["delimiter"], ";")
        self.assertEqual(profile["column_profiles"][1]["type"], "integer")

    def test_empty_file(self):
        profile = profile_file(self._write(""))
        self.assertEqual(profile["rows"], 0)

    def test_cli_json_and_missing_file(self):
        path = self._write("a,b\n1,2\n")
        self.assertEqual(main([path, "--json"]), 0)
        self.assertEqual(main(["/nonexistent/nope.csv"]), 2)


if __name__ == "__main__":
    unittest.main()
