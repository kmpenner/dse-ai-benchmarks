"""Draft-then-vote pure core (scripts/run_draft_vote.py) + scribe-habit
prompt injection (editio-bench/editio_bench/scribe_habits.py).
Run: python3 -m unittest tests.test_draft_vote
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "editio-bench"))

import run_draft_vote as dv
from editio_bench.scribe_habits import corpus_key, habits_for, prompt_with_habits


class WordIds(unittest.TestCase):
    def test_assign(self):
        rendered, words = dv.assign_word_ids("in principio\n erat verbum")
        self.assertEqual([w["id"] for w in words],
                         ["L1.1", "L1.2", "L2.1", "L2.2"])
        self.assertIn("L2.2 verbum", rendered)


class Parse(unittest.TestCase):
    def test_brace_format(self):
        self.assertEqual(dv.parse_corrections("L1.2: {principio / principium}"),
                         {"L1.2": "principium"})

    def test_arrow_format(self):
        self.assertEqual(dv.parse_corrections("L2.1 verbum -> verba"),
                         {"L2.1": "verba"})

    def test_noise_ignored(self):
        self.assertEqual(dv.parse_corrections("looks fine\nL9.9 orphan"), {})


class Vote(unittest.TestCase):
    def test_two_of_three_kept_one_of_three_rejected(self):
        _, words = dv.assign_word_ids("in principio erat")
        checks = [{"L1.2": "principium"}, {"L1.2": "principium"},
                  {"L1.3": "fuit"}]
        corrected, changes = dv.vote_corrections(words, checks)
        self.assertEqual(corrected, "in principium erat")
        self.assertEqual(changes, [{"id": "L1.2", "from": "principio",
                                    "to": "principium", "votes": 2}])

    def test_conflicting_corrections_no_majority(self):
        rep = dv.run_vote("in principio", [
            "L1.2: {principio / principium}",
            "L1.2: {principio / principia}",
            "L1.2: {principio / principium}",
        ])
        # principium has 2 votes -> kept; sanity that tally counts exact strings
        self.assertEqual(rep["corrected"], "in principium")

    def test_three_way_split_keeps_nothing(self):
        rep = dv.run_vote("in principio", [
            "L1.2: {principio / principium}",
            "L1.2: {principio / principia}",
            "L1.2: {principio / principio}",
        ])
        self.assertEqual(rep["corrected"], "in principio")
        self.assertEqual(rep["changes"], [])


class MockCli(unittest.TestCase):
    def test_mock_mode_end_to_end(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / "checks.json").write_text(json.dumps({"checks": [
                "L1.2: {principio / principium}",
                "L1.2: {principio / principium}",
                "nothing to fix",
            ]}), encoding="utf-8")
            (td / "draft.txt").write_text("in principio erat", encoding="utf-8")
            out = td / "report.json"
            r = subprocess.run(
                [sys.executable, str(ROOT / "scripts/run_draft_vote.py"),
                 "--mock", str(td / "checks.json"),
                 "--draft-file", str(td / "draft.txt"), "--out", str(out)],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            rep = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(rep["corrected"], "in principium erat")


class ScribeHabits(unittest.TestCase):
    def test_corpus_keying(self):
        self.assertEqual(corpus_key({"id": "trans-latin-vatlat629-f3v"}), "vatlat629")
        self.assertEqual(corpus_key({"id": "trans-greek-marchalianus-p11"}), "marchalianus")
        self.assertEqual(corpus_key({"id": "trans-aramaic-4q530-f2ii"}), "4q530")
        self.assertIsNone(corpus_key({"id": "something-else"}))

    def test_latin_habits_name_traps(self):
        note = habits_for({"id": "trans-latin-vatlat629-f3v"})
        for needle in ("ſ", "ꝑ", "ꝓ", "p̄"):
            self.assertIn(needle, note)

    def test_prompt_injection_transcription_only(self):
        b = {"id": "trans-latin-vatlat629-f3v", "task_type": "transcription",
             "prompt": "Transcribe:"}
        self.assertIn("SCRIBE HABITS", prompt_with_habits(b))
        b2 = dict(b, task_type="translation")
        self.assertEqual(prompt_with_habits(b2), "Transcribe:")


if __name__ == "__main__":
    unittest.main()
