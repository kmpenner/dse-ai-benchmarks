"""Single rescore command (scripts/rescore_all.py): scores saved answers
against the GT on file, flags stale embedded copies by fingerprint.
Run: python3 -m unittest tests.test_rescore_all
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import rescore_all as R


class RescoreLatin(unittest.TestCase):
    def test_rescore_uses_gt_on_file_not_embedded(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            results = [{
                "page_id": "Vat_lat_629_f3v",
                "ground_truth": "in principio erat",  # stale embedded copy
                "result": {"model": "test/m", "status": "SUCCESS",
                           "output": "Diplomatic\nin principio erat verbum\n",
                           "cost": 0.0},
            }]
            rp = td / "latin_run.json"
            rp.write_text(json.dumps(results), encoding="utf-8")
            gt = td / "gt.json"
            gt.write_text(json.dumps([{
                "page_id": "Vat_lat_629_f3v",
                "diplomatic_ground_truth": "in principio erat verbum",
            }]), encoding="utf-8")
            out = td / "out.json"
            s = R.rescore_file(rp, "latin", gt, out)
            self.assertEqual(s["n_scored"], 1)
            self.assertEqual(s["CER_median"], 0.0)
            payload = json.loads(out.read_text(encoding="utf-8"))
            row = payload["per_unit"][0]
            self.assertEqual(row["CER"], 0.0)
            self.assertNotEqual(row["embedded_gt_chars"], row["rescore_gt_chars"])
            self.assertEqual(row["rescore_gt_source"], str(gt))

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            rp = td / "latin_run.json"
            rp.write_text(json.dumps([{
                "page_id": "p", "ground_truth": "abc",
                "result": {"model": "m", "output": "abc"}}]), encoding="utf-8")
            gt = td / "gt.txt"
            gt.write_text("abc def", encoding="utf-8")
            s = R.rescore_file(rp, "latin", gt, dry_run=True)
            self.assertTrue(s["dry_run"])
            self.assertFalse((td / "latin_run_rescored.json").exists())


class GtLoading(unittest.TestCase):
    def test_tei_diplomatic_div_extraction(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "gt.xml"
            p.write_text(
                '<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>'
                '<div type="edition" subtype="normalized"><ab>IGNORED</ab></div>'
                '<div type="edition" subtype="diplomatic"><ab>λόγος θεός</ab></div>'
                "</body></text></TEI>", encoding="utf-8")
            m = R.load_gt_file(p)
            self.assertIn("λόγος", m["__single__"])
            self.assertNotIn("IGNORED", m["__single__"])


if __name__ == "__main__":
    unittest.main()
