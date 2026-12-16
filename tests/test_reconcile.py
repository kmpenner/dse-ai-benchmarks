"""Synthetic tests for scripts/reconcile_transcriptions.py."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import reconcile_transcriptions as rec  # noqa: E402


class TestReconcile(unittest.TestCase):
    def test_identical_transcriptions_agree(self):
        self.assertEqual(rec.reconcile("a b\nc d\n", "a b\nc d\n"), [])

    def test_substitution_word_id(self):
        rows = rec.reconcile("a b c\nd e f\n", "a b c\nd X f\n", id_a="ana", id_b="bo")
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["word_id"], "L2.2")
        self.assertEqual(row["kind"], "substitution")
        self.assertEqual((row["a"], row["b"]), ("e", "X"))
        self.assertEqual((row["pos_a"], row["pos_b"]), (2, 2))
        self.assertEqual((row["transcriber_a"], row["transcriber_b"]), ("ana", "bo"))

    def test_insertion_and_deletion(self):
        rows = rec.reconcile("a b c\n", "a b X c\n")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["kind"], "insertion")
        self.assertEqual(rows[0]["b"], "X")
        self.assertEqual(rows[0]["word_id"], "L1.3")  # precedes A-word 3
        self.assertEqual(rows[0]["pos_a"], 2)

        rows = rec.reconcile("a b X c\n", "a b c\n")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["kind"], "deletion")
        self.assertEqual(rows[0]["a"], "X")
        self.assertEqual(rows[0]["word_id"], "L1.3")

    def test_extra_line_in_one_file(self):
        rows = rec.reconcile("a b\nc d\n", "a b\n")
        self.assertEqual([r["word_id"] for r in rows], ["L2.1", "L2.2"])
        self.assertTrue(all(r["kind"] == "deletion" for r in rows))

    def test_word_id_helper(self):
        self.assertEqual(rec.word_id(12, 3), "L12.3")

    def test_parse_lines_keeps_blank_lines(self):
        self.assertEqual(rec.parse_lines("a b\n\nc\n"), [["a", "b"], [], ["c"]])


class TestOutputsAndCli(unittest.TestCase):
    def test_tsv_and_json_writers(self):
        rows = rec.reconcile("a b\n", "a X\n", id_a="ana", id_b="bo")
        with tempfile.TemporaryDirectory() as td:
            tsv_path = Path(td) / "disagree.tsv"
            json_path = Path(td) / "disagree.json"
            rec.write_tsv(rows, tsv_path)
            rec.write_json(rows, json_path)
            with open(tsv_path, newline="", encoding="utf-8") as fh:
                parsed = list(csv.DictReader(fh, delimiter="\t"))
            loaded = json.loads(json_path.read_text(encoding="utf-8"))
        self.assertEqual(parsed[0]["word_id"], "L1.2")
        self.assertEqual(parsed[0]["kind"], "substitution")
        self.assertEqual(loaded[0]["a"], "b")
        self.assertEqual(loaded[0]["line_a"], "a b")

    def test_cli_requires_an_output(self):
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / "a.txt"; b = Path(td) / "b.txt"
            a.write_text("a b\n", encoding="utf-8"); b.write_text("a X\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                rec.main([str(a), str(b)])
            tsv_path = Path(td) / "out.tsv"
            rc = rec.main([str(a), str(b), "--tsv", str(tsv_path),
                           "--id-a", "ana", "--id-b", "bo"])
            self.assertEqual(rc, 0)
            self.assertIn("ana", tsv_path.read_text(encoding="utf-8"))

    def test_reconcile_files(self):
        with tempfile.TemporaryDirectory() as td:
            a = Path(td) / "a.txt"; b = Path(td) / "b.txt"
            a.write_text("one two\n", encoding="utf-8")
            b.write_text("one 2\n", encoding="utf-8")
            rows = rec.reconcile_files(a, b, "ana", "bo")
        self.assertEqual([(r["word_id"], r["a"], r["b"]) for r in rows],
                         [("L1.2", "two", "2")])


if __name__ == "__main__":
    unittest.main()
