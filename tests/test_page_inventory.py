"""Image type is recorded per benchmarked page (Paleo Bench lesson):
benchmarks.json image-bearing tasks carry image_type, and
editio-bench/data/page_inventory.json is the per-page record.
Run: python3 -m unittest tests.test_page_inventory
"""
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EB = ROOT / "editio-bench"


def load(p):
    return json.loads((EB / p).read_text(encoding="utf-8"))


class PageInventory(unittest.TestCase):
    def test_every_image_task_has_image_type(self):
        doc = load("data/benchmarks.json")
        for b in doc["benchmarks"]:
            if b.get("image_path"):
                self.assertIn(b.get("image_type"), ("colour", "infrared", "microfilm"),
                              f"{b['id']} lacks a recorded image_type")

    def test_aramaic_is_recorded_infrared(self):
        doc = load("data/benchmarks.json")
        b = next(x for x in doc["benchmarks"] if x["id"] == "trans-aramaic-4q530-f2ii")
        self.assertEqual(b["image_type"], "infrared")
        self.assertIn("infrared", b["image_source"]["note"])

    def test_manifest_matches_benchmarks(self):
        inv = load("data/page_inventory.json")
        doc = load("data/benchmarks.json")
        by_id = {b["id"]: b for b in doc["benchmarks"]}
        for page in inv["pages"]:
            self.assertIn(page["image_type"], ("colour", "infrared", "microfilm"))
            self.assertTrue(page["image_type_basis"])
            for bid in page["benchmark_ids"]:
                if bid in by_id and by_id[bid].get("image_path"):
                    self.assertEqual(by_id[bid]["image_type"], page["image_type"], bid)

    def test_v2_image_tasks_record_colour(self):
        doc = load("data/benchmarks_v2.json")
        benches = doc["benchmarks"] if isinstance(doc, dict) else doc
        seen = [b for b in benches if b.get("image_path")]
        self.assertTrue(seen)
        for b in seen:
            self.assertEqual(b.get("image_type"), "colour", b["id"])


if __name__ == "__main__":
    unittest.main()
