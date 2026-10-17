"""Runner behaviour added after the labs tests (editio-bench v3)."""
import json
from pathlib import Path

import pytest

from editio_bench import v3


def make_run(tmp_path: Path) -> v3.Run:
    run = v3.Run(tmp_path)
    run.state = {
        "item": {"id": "t", "witness": "W", "section": "S"},
        "withheld": [], "models": {"default": "m", "per_stage": {}},
        "effort": "none", "max_tokens": 1000, "stage_index": 0, "rounds": {},
        "identification": {}, "standards": "", "briefs": {}, "notes": [],
        "outputs": {}, "not_applicable": {}, "requests": {}, "last_response": {},
    }
    run.save()
    return run


def test_skill_has_independent_reading():
    common, stages = v3.load_skill()
    assert v3.INDEPENDENT in stages
    assert "image" in stages[v3.INDEPENDENT]


def test_plan_replaces_identification_and_drops_orient_notes(tmp_path):
    run = make_run(tmp_path)
    v3.apply_response(run, "orient", {"STATUS": "done", "IDENTIFICATION": '{"work": "A"}',
                                      "STANDARDS": "s", "NOTES": "about A"})
    assert run.state["identification"] == {"work": "A"}
    v3.apply_response(run, "plan", {"STATUS": "done", "IDENTIFICATION": '{"work": "B"}',
                                    "BRIEFS": "{}", "NOTES": "about B"})
    assert run.state["identification"] == {"work": "B"}
    assert [n["stage"] for n in run.state["notes"]] == ["plan"]


def test_plan_unchanged_identification(tmp_path):
    run = make_run(tmp_path)
    v3.apply_response(run, "orient", {"STATUS": "done", "IDENTIFICATION": '{"work": "A"}',
                                      "STANDARDS": "s", "NOTES": "about A"})
    blocks = {"STATUS": "done", "IDENTIFICATION": "unchanged", "BRIEFS": "{}"}
    assert v3.validate("plan", blocks) == []
    v3.apply_response(run, "plan", blocks)
    assert run.state["identification"] == {"work": "A"}
    assert [n["stage"] for n in run.state["notes"]] == ["orient"]


def test_later_stage_cannot_change_identification(tmp_path):
    run = make_run(tmp_path)
    run.state["identification"] = {"work": "A"}
    v3.apply_response(run, "transcribe", {"STATUS": "done", "WORK": "<div/>",
                                          "IDENTIFICATION": '{"work": "C"}'})
    assert run.state["identification"] == {"work": "A"}


def deliver(run, rid, files, by_stage="orient", for_stages=()):
    folder = run.dir / "materials" / rid
    folder.mkdir(parents=True)
    for name, data in files.items():
        (folder / name).write_bytes(data)
    run.state["requests"][rid] = {"need": "x", "by_stage": by_stage, "for_stages": list(for_stages),
                                  "delivered": True, "result": {"files": list(files)}}


def test_independent_messages_are_blind(tmp_path):
    run = make_run(tmp_path)
    run.state["notes"] = [{"stage": "plan", "text": "SEEDED READING"}]
    run.state["briefs"] = {"transcribe": {"goal": "SEEDED BRIEF", "inputs": ["R1", "R2"]}}
    run.state["outputs"] = {"transcribe": {"WORK": "<div>FIRST TRANSCRIPTION</div>"}}
    deliver(run, "R1", {"p.jpg": b"\xff\xd8jpeg"})
    deliver(run, "R2", {"ref.txt": b"STANDARD TEXT"})
    messages, rendered = v3.build_independent_messages(run, "common", "read it")
    flat = json.dumps(messages)
    for leak in ("SEEDED READING", "SEEDED BRIEF", "FIRST TRANSCRIPTION", "STANDARD TEXT"):
        assert leak not in flat
    assert "image_url" in flat and "read it" in flat


def test_independent_messages_fall_back_to_all_images(tmp_path):
    run = make_run(tmp_path)
    run.state["briefs"] = {"transcribe": {"inputs": ["R2"]}}
    deliver(run, "R1", {"p.png": b"png"})
    deliver(run, "R2", {"ref.txt": b"t"})
    messages, _ = v3.build_independent_messages(run, "c", "t")
    assert "image_url" in json.dumps(messages)


def test_no_images_no_independent_call(tmp_path):
    run = make_run(tmp_path)
    deliver(run, "R1", {"ref.txt": b"t"})
    v3.independent_reading(run, "c", "t", client=None, cache=None)
    assert run.state["independent_reading"] == ""


def test_reread_prompt_shows_independent_reading(tmp_path):
    run = make_run(tmp_path)
    run.state["independent_reading"] = "<div>BLIND</div>"
    _, rendered = v3.build_messages(run, "reread", "c", "stage text")
    assert "BLIND" in rendered
    _, rendered = v3.build_messages(run, "transcribe", "c", "stage text")
    assert "BLIND" not in rendered


def test_assemble_rejects_duplicate_include(tmp_path, monkeypatch):
    run = make_run(tmp_path)
    run.state["stage_index"] = v3.STAGES.index("assemble")
    run.state["outputs"] = {"apparatus": {"WORK": '<div xml:id="app"/>'}}
    doc = ('<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>'
           '<include stage="apparatus"/><include stage="apparatus"/></body></text></TEI>')
    replies = iter([f"=== WORK ===\n{doc}\n=== STATUS ===\ndone"] * 3)

    async def fake_call(*a, **k):
        return {"text": next(replies), "effort": "none", "prompt_tokens": 1,
                "completion_tokens": 1, "cost": 0, "latency": 0, "cached": False,
                "finish_reason": "stop"}
    monkeypatch.setattr(v3, "_call", fake_call)
    v3.run_stage(run, "assemble", "c", "t", None, None, False)
    errs = run.state["failures"][0]["errors"]
    assert any("appears 2 times" in e for e in errs)


def test_orient_without_materials_cannot_be_high():
    ident = json.dumps({"work": {"value": "A", "confidence": "high", "verify": False},
                        "date": {"value": "1752", "confidence": "medium", "verify": True},
                        "unknowns": []})
    errs = v3.unearned_confidence(ident)
    assert len(errs) == 1 and "work" in errs[0] and "date" not in errs[0]
    assert v3.unearned_confidence(ident.replace('"high"', '"low"')) == []


def test_xml_error_shows_excerpt():
    err = v3.check_xml("<p>\n" + "x " * 300 + "<w>shall</reg>\n</p>")
    assert "excerpt" in err and "<w>shall</reg>" in err


def test_assemble_lists_dangling_pointers(tmp_path, monkeypatch):
    run = make_run(tmp_path)
    run.state["stage_index"] = v3.STAGES.index("assemble")
    run.state["outputs"] = {}
    bad = ('<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>'
           '<listWit><witness xml:id="A"/></listWit>'
           '<app><rdg wit="#A #B">x</rdg></app></body></text></TEI>')
    good = bad.replace(' #B', '')
    replies = iter([f"=== WORK ===\n{bad}\n=== STATUS ===\ndone",
                    f"=== WORK ===\n{good}\n=== STATUS ===\ndone"])
    prompts = []

    async def fake_call(client, model, messages, *a, **k):
        prompts.append(messages)
        return {"text": next(replies), "effort": "none", "prompt_tokens": 1,
                "completion_tokens": 1, "cost": 0, "latency": 0, "cached": False,
                "finish_reason": "stop"}
    monkeypatch.setattr(v3, "_call", fake_call)
    v3.run_stage(run, "assemble", "c", "t", None, None, False)
    assert len(prompts) == 2 and "#B" in str(prompts[1])
    assert not run.state.get("failures")
    assert "#B" not in run.dir.joinpath("edition.xml").read_text()


def test_skill_separates_witnesses_from_related_texts():
    _, stages = v3.load_skill()
    assert "is not a witness" in stages["collate"]
    assert "do not supply it" in " ".join(stages[v3.INDEPENDENT].split())


def test_repeated_header_as_closing_marker_keeps_block():
    text = ("=== WORK ===\n<ab>x</ab>\n=== WORK ===\n\n"
            "=== STATUS ===\ndone\n=== STATUS ===\n")
    blocks = v3.parse_blocks(text)
    assert blocks["WORK"] == "<ab>x</ab>"
    assert blocks["STATUS"] == "done"


DIPL = ('<div xmlns="http://www.tei-c.org/ns/1.0"><ab><lb/>Black Cake <lb/>2 Pounds Flour '
        '<lb/>2 Pounds Sugar <lb/>2 Pounds Butter <lb/>19 Eggs <lb/>Beat Butter and Sugar</ab></div>')


def test_words_not_in_witness_flags_recited_continuation():
    work = ('<div xmlns="http://www.tei-c.org/ns/1.0"><ab>Black Cake. 2 pounds flour, 2 pounds '
            'sugar, 2 pounds butter, 19 eggs. Beat butter and sugar together. Add eggs without '
            'beating, and beat the mixture again. Bake in cake pans or in a milk pan.</ab></div>')
    errs = v3.words_not_in_witness(work, DIPL)
    assert errs and "mixture" in errs[0]


def test_words_not_in_witness_allows_marked_additions_and_scriptio_continua():
    work = ('<div xmlns="http://www.tei-c.org/ns/1.0"><ab>Black Cake: 2 pounds flour, 2 pounds '
            'sugar. Beat butter and sugar<supplied reason="lost" source="#J">together; add '
            'eggs without beating, and beat the mixture again</supplied>.</ab></div>')
    assert v3.words_not_in_witness(work, DIPL) == []
    continua = '<ab>ΑΦΕΛΕΤΕΤΑϹΠΟΝΗ<lb break="no"/>ΡΙΑϹΑΠΟΤѠΝΨΥΧѠΝΥΜѠΝ</ab>'
    assert v3.words_not_in_witness('<ab>ἀφέλετε τὰς πονηρίας ἀπὸ τῶν ψυχῶν ὑμῶν</ab>',
                                   continua) == []


def test_unsourced_parallels():
    work = ('<div xmlns="http://www.tei-c.org/ns/1.0" type="parallels">'
            '<note target="#l1"><bibl>Child 1832, p. 71</bibl> from memory, unverified</note>'
            '<note target="#l2" source="R3"><bibl>DEA</bibl></note>'
            '<note target="#l5"><bibl>Parloa 1880, p. 324</bibl> "Beat the butter"</note></div>')
    errs = v3.unsourced_parallels(work, {"R3"})
    assert errs and "#l5" in errs[0] and "#l1" not in errs[0]


def test_briefs_select_materials_and_single_files():
    from types import SimpleNamespace
    files = [f"{i:02d}_lot_{i}.jpg" for i in range(1, 21)]
    run = SimpleNamespace(state={
        "requests": {"R1": {"delivered": True, "for_stages": ["transcribe"], "by_stage": "orient",
                            "result": {"files": files}},
                     "R2": {"delivered": True, "for_stages": ["commentary"], "by_stage": "orient",
                            "result": {"files": ["01_press.txt"]}}},
        "briefs": {"transcribe": {"inputs": ["R1/11_lot_11.jpg", "R1/12_lot_12.jpg"]},
                   "normalize": {"inputs": ["reread"]},
                   "commentary": {"inputs": ["reread", "R2"]}}})
    assert v3.materials_for(run, "transcribe") == ["R1"]
    assert v3.files_for(run, "transcribe", "R1") == ["11_lot_11.jpg", "12_lot_12.jpg"]
    assert v3.materials_for(run, "normalize") == []        # brief names only stage outputs
    assert v3.materials_for(run, "commentary") == ["R2"]
    assert v3.materials_for(run, "translate") == ["R1", "R2"]  # no brief: everything
    assert v3.files_for(run, "plan", "R1") == files


def test_same_language_translation():
    norm = '<div type="edition" subtype="normalized" xml:lang="en"><ab>Thanks for the pictures</ab></div>'
    assert v3.same_language_translation('<div type="translation" xml:lang="en"><ab>Thank you</ab></div>', norm)
    assert v3.same_language_translation('<div type="translation" xml:lang="en"><ab>x</ab></div>',
                                        norm.replace('"en"', '"enm"')) == []
    assert v3.same_language_translation('<div type="translation" xml:lang="fr"><ab>Merci</ab></div>', norm) == []


def test_unseen_citations_and_unverified_quotes():
    work = ('<div type="parallels">'
            '<note target="a"><ref>Letter, R1/19_p.jpg and R1/21_desc.txt</ref>: '
            '<quote>I have got myself A trailer to paint in now</quote></note>'
            '<note target="b"><ref>R1/02_p.jpg</ref>: <quote>my own reading of a seen image</quote></note>'
            '<note target="c"><ref>R2</ref>: <quote>buried in Oblivion with the Hatchet and</quote></note>'
            '</div>')
    shown = {"R1/02_p.jpg", "R1/21_desc.txt", "R2/ocr.txt"}
    files = shown | {"R1/19_p.jpg"}
    errs = v3.unseen_citations(work, shown, files)
    assert len(errs) == 1 and "R1/19_p.jpg" in errs[0] and "02_p" not in errs[0]
    sources = {"R1/21_desc.txt": "She speaks of a trailer that she hopes to paint in.",
               "R2/ocr.txt": "th. tl^ H f Oblivion  with  the    Hatchet,  and \nthat"}
    errs = v3.unverified_quotes(work, sources, shown, "<ab>the snow is deep</ab>")
    assert len(errs) == 1 and errs[0].startswith("1 quotation") and "trailer" in errs[0]
