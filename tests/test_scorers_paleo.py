"""Paleo Bench scorer improvements (2026-12-15): Greek look-alike folding
(word-context), CER split into normalization/misreading/abbreviation, and
the guarantee that the split is additive diagnostics — headline CER for
Latin/Hebrew is unchanged (locked fold rules, LEDGER 2026-08-21).
Run: python3 -m pytest tests/test_scorers_paleo.py  (or unittest).
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import score_greek_q as gq
import score_transcription as st


class GreekLookalike(unittest.TestCase):
    def test_latin_and_cyrillic_lookalikes_fold_in_greek_words(self):
        self.assertEqual(gq.greek_stream("λόγοs"), "ΛΟΓΟΣ")   # Latin s -> sigma
        self.assertEqual(gq.greek_stream("Θеός"), "ΘΕΟΣ")    # Cyrillic е -> epsilon
        self.assertEqual(gq.greek_stream("αβc"), "ΑΒΣ")       # Latin c -> lunate sigma -> sigma

    def test_pure_latin_tokens_not_converted(self):
        # English prose leaking into a diplomatic layer must not become Greek.
        self.assertEqual(gq.greek_stream("abc"), "")
        self.assertEqual(gq.greek_stream("the λόγος is"), "ΛΟΓΟΣ")

    def test_legacy_stream_reproduces_drop_behaviour(self):
        self.assertEqual(gq.greek_stream("λόγοs", fold_lookalikes=False), "ΛΟΓΟ")


class GreekCerSplit(unittest.TestCase):
    def test_nominal_expansion_counts_as_abbreviation(self):
        sp = gq.cer_split_greek("ο θς και", "ο θεος και", 8)
        self.assertGreater(sp["counts"]["abbreviation"], 0)
        self.assertEqual(sp["counts"]["misreading"], 0)

    def test_diacritic_only_difference_is_normalization(self):
        sp = gq.cer_split_greek("λόγος νόμος", "λογος νομος", 10)
        self.assertGreater(sp["counts"]["normalization"], 0)
        self.assertEqual(sp["counts"]["misreading"], 0)

    def test_wrong_letter_is_misreading(self):
        sp = gq.cer_split_greek("λογος", "νομος", 5)
        self.assertGreaterEqual(sp["counts"]["misreading"], 1)
        self.assertEqual(sp["counts"]["normalization"], 0)


class LatinCerSplit(unittest.TestCase):
    def setUp(self):
        self.prof = st.PROFILES["latin"]

    def test_brevigraph_expansion_counts_as_abbreviation(self):
        sp = st.cer_split_transcription("ꝑ manum", "per manum", self.prof, 8)
        self.assertGreater(sp["counts"]["abbreviation"], 0)

    def test_long_s_rendering_is_normalization(self):
        sp = st.cer_split_transcription("ſaid", "said", self.prof, 4)
        self.assertGreater(sp["counts"]["normalization"], 0)
        self.assertEqual(sp["counts"]["misreading"], 0)

    def test_wrong_letter_is_misreading(self):
        sp = st.cer_split_transcription("manum", "manus", self.prof, 5)
        self.assertGreaterEqual(sp["counts"]["misreading"], 1)


class HebrewCerSplit(unittest.TestCase):
    def test_bracket_restorations_not_charged(self):
        sp = st.cer_split_transcription("[אבג] דה", "דה", st.PROFILES["hebrew"], 2)
        self.assertEqual(sp["counts"]["misreading"], 0)


class ScoreRowsCarrySplitFields(unittest.TestCase):
    def test_latin_score_row_fields_and_headline_value(self):
        entry = {
            "page_id": "Vat_lat_629_f3v",
            "ground_truth": "in principio erat verbum",
            "result": {"model": "test/model", "status": "SUCCESS",
                       "output": "Diplomatic\nin principio erat verbum\n",
                       "cost": 0.0},
        }
        row = st.score(entry, st.PROFILES["latin"])
        self.assertTrue(row["scored"])
        self.assertEqual(row["CER"], 0.0)
        for k in ("CER_normalization", "CER_misreading", "CER_abbreviation",
                  "cer_split_counts"):
            self.assertIn(k, row)

    def test_greek_score_row_fields(self):
        entry = {
            "page_id": "Q_11",
            "ground_truth": "λόγος θεός",
            "result": {"model": "test/model", "status": "SUCCESS",
                       "output": "Diplomatic\nλογος θεος\n", "cost": 0.0},
        }
        gq._RESULTS_PATH = None
        row = gq.score(entry)
        self.assertTrue(row["scored"])
        self.assertEqual(row["CER"], 0.0)
        self.assertEqual(row["CER_pre_lookalike"], 0.0)
        for k in ("CER_normalization", "CER_misreading", "CER_abbreviation",
                  "cer_split_counts", "hyp_lookalike_chars"):
            self.assertIn(k, row)


if __name__ == "__main__":
    unittest.main()
