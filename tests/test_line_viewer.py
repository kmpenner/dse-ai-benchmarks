"""Synthetic tests for scripts/build_line_viewer.py (no large/real files)."""

import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import build_line_viewer as blv  # noqa: E402


class TestSplitAndAlign(unittest.TestCase):
    def test_split_lines_drops_blanks_and_strips(self):
        self.assertEqual(blv.split_lines(" a b \n\n  c\n"), ["a b", "c"])
        self.assertEqual(blv.split_lines(""), [])
        self.assertEqual(blv.split_lines(None), [])

    def test_align_equal(self):
        rows = blv.align_lines(["a b", "c d"], ["a b", "c d"])
        self.assertEqual([r["status"] for r in rows], ["equal", "equal"])
        self.assertEqual((rows[1]["gt_line"], rows[1]["model_line"]), (2, 2))

    def test_align_replace_insert_delete(self):
        rows = blv.align_lines(["a b", "gone", "same"], ["a X", "same", "extra"])
        statuses = [r["status"] for r in rows]
        self.assertIn("replace", statuses)
        self.assertIn("equal", statuses)
        # 'gone' has no model counterpart, 'extra' no GT counterpart.
        self.assertTrue(any(r["status"] == "delete" and r["gt"] == "gone" for r in rows))
        self.assertTrue(any(r["status"] == "insert" and r["model"] == "extra" for r in rows))

    def test_word_diff_ops_tags_and_positions(self):
        ops = blv.word_diff_ops("a b c", "a X c d")
        by_tag = {}
        for op in ops:
            by_tag.setdefault(op["tag"], []).append(op)
        self.assertEqual(by_tag["equal"][0]["gt"], "a")
        self.assertEqual((by_tag["replace"][0]["gt"], by_tag["replace"][0]["model"]), ("b", "X"))
        self.assertEqual((by_tag["replace"][0]["gt_pos"], by_tag["replace"][0]["model_pos"]), (2, 2))
        self.assertEqual(by_tag["insert"][0]["model"], "d")
        self.assertEqual(by_tag["insert"][0]["gt_pos"], None)

    def test_word_diff_delete(self):
        ops = blv.word_diff_ops("a b", "a")
        self.assertEqual([(o["tag"], o["gt"]) for o in ops if o["tag"] != "equal"],
                         [("delete", "b")])


class TestRegionsAndImage(unittest.TestCase):
    def test_equal_strips_cover_image(self):
        regions = blv.equal_strip_regions(4)
        self.assertEqual(regions[1], [0.0, 0.0, 100.0, 25.0])
        self.assertEqual(regions[4][1] + regions[4][3], 100.0)
        self.assertEqual(blv.equal_strip_regions(0), {})

    def test_normalize_regions_accepts_string_keys(self):
        regions = blv.normalize_regions({"L2": [0, 10, 50, 20], "3": [0, 30, 50, 20]})
        self.assertEqual(regions[2], [0.0, 10.0, 50.0, 20.0])
        self.assertEqual(regions[3][1], 30.0)

    def test_normalize_regions_rejects_out_of_bounds(self):
        with self.assertRaises(ValueError):
            blv.normalize_regions({"1": [90, 0, 20, 10]})

    def test_resolve_image_url_template_and_plain(self):
        self.assertEqual(
            blv.resolve_image_url("Vat.gr.2125_0029_pa_0011.jp2",
                                  iiif_template="https://example.org/{id}/full/full/0/default.jpg"),
            "https://example.org/Vat.gr.2125_0029_pa_0011.jp2/full/full/0/default.jpg")
        self.assertEqual(blv.resolve_image_url("p1", image="https://example.org/p.jpg"),
                         "https://example.org/p.jpg")
        self.assertIsNone(blv.resolve_image_url("p1"))
        with self.assertRaises(ValueError):
            blv.resolve_image_url("p1", iiif_template="https://example.org/no-placeholder")


class TestLoaders(unittest.TestCase):
    def test_load_raw_results_synthetic(self):
        raw = [{"page_id": "p1", "ground_truth": "a b\nc d",
                "result": {"model": "m1", "output": "a b\nc X"}},
               {"page_id": "p1", "ground_truth": "a b\nc d",
                "result": {"model": "m2", "output": "a b\nc d"}}]
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "raw.json"
            path.write_text(json.dumps(raw), encoding="utf-8")
            records = blv.load_raw_results(path)
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0]["page_id"], "p1")
        self.assertEqual(records[0]["model"], "m1")
        self.assertEqual(records[0]["output"], "a b\nc X")

    def test_load_editio_csv_with_benchmarks(self):
        bench = {"benchmarks": [{"id": "t1", "ground_truth": "a b\nc d"},
                                {"id": "t2", "ground_truth": "e f"}]}
        with tempfile.TemporaryDirectory() as td:
            bench_path = Path(td) / "benchmarks.json"
            bench_path.write_text(json.dumps(bench), encoding="utf-8")
            csv_path = Path(td) / "run.csv"
            with open(csv_path, "w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=["benchmark", "model", "answer"])
                writer.writeheader()
                writer.writerow({"benchmark": "t1", "model": "m1", "answer": "a b\nc X"})
                writer.writerow({"benchmark": "t2", "model": "m1", "answer": "e f"})
            records = blv.load_editio_csv(csv_path, bench_path)
        self.assertEqual(records[0]["ground_truth"], "a b\nc d")
        self.assertEqual(records[0]["output"], "a b\nc X")
        self.assertEqual(records[1]["page_id"], "t2")


class TestRenderHtml(unittest.TestCase):
    def test_render_marks_diffs_and_image(self):
        records = [{"page_id": "p1", "model": "m1", "ground_truth": "a b\nc d",
                    "output": "a b\nc X", "source": "synthetic"}]
        out = blv.render_html(records, image="https://example.org/p1.jpg")
        self.assertIn('data-page-id="p1"', out)
        self.assertIn("https://example.org/p1.jpg", out)
        self.assertIn("diff-rep-gt", out)       # GT word 'd' marked
        self.assertIn("diff-rep-model", out)    # model word 'X' marked
        self.assertIn('data-x="0.0"', out)      # overlay region data
        self.assertIn("line-highlight", out)

    def test_render_groups_models_without_image(self):
        records = [{"page_id": "p1", "model": "m1", "ground_truth": "a",
                    "output": "a", "source": "s"},
                   {"page_id": "p1", "model": "m2", "ground_truth": "a",
                    "output": "b", "source": "s"}]
        out = blv.render_html(records)
        self.assertIn("No page image supplied", out)
        self.assertIn("model-select", out)
        self.assertIn(">m2</option>", out)

    def test_cli_writes_html(self):
        with tempfile.TemporaryDirectory() as td:
            raw = Path(td) / "raw.json"
            raw.write_text(json.dumps(
                [{"page_id": "p1", "ground_truth": "a b",
                  "result": {"model": "m1", "output": "a X"}}]), encoding="utf-8")
            out = Path(td) / "viewer.html"
            rc = blv.main([str(raw), "--out", str(out),
                           "--image", "https://example.org/p.jpg"])
            self.assertEqual(rc, 0)
            self.assertTrue(out.exists())
            self.assertIn("p1", out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
