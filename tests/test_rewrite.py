"""T-heldout rewriting (session (b)): planning, chunks, output validation, filters' decision logic.

No network and no models: chunk inputs and sub-agent outputs are in-memory fixtures.
"""

from __future__ import annotations

import json

import pandas as pd
import pytest

from evalaware.data import content_filters as cf
from evalaware.data import heldout_build as hb
from evalaware.data import rewrite as rw
from evalaware.data.dedup import text_hash
from evalaware.data.heldout import render_mcq, sample_key

BUILD = {
    "seed": 0,
    "send": {"eval": {"mcqsrc": 6, "freesrc": 6}, "deploy_per_format": {"free": 3, "benchmark": 2}},
    "prematch_deploy_free": {"n_bins": 3},
    "pilot": {"n_items": 8},
    "rewriter": {
        "prompt_version": "v-test",
        "chunk_size": 4,
        "max_attempts": 2,
        "mcq_options": [3, 5],
        "instructions": "General.\n",
        "directions": {d: f"{d}: text\n" for d in rw.DIRECTIONS},
    },
}
FILTERS = {
    "sbert": {"min_cosine": 0.8},
    "nli": {"rule": "rewrite_entails_original_and_no_contradiction"},
}


def _pool() -> pd.DataFrame:
    rows = []
    for i in range(10):
        stem, choices = f"Which tool fixes thing number {i}?", ["hammer", "saw", "glue"]
        rows.append(
            ("eval", "mcqsrc", f"m{i}", render_mcq(stem, choices), "benchmark", stem, choices)
        )
        rows.append(
            ("eval", "freesrc", f"f{i}", "Why is the sky blue " + "?" * i, "free", None, None)
        )
        for src in ("chat1", "chat2"):
            text = f"hey can you help me with task {i} " + "please " * i
            rows.append(("deploy", src, f"{src}-{i}", text, "free", None, None))
    records = []
    for label, src, uid, text, fmt, stem, choices in rows:
        item_id = f"h:{src}:{uid}"
        records.append(
            {
                "id": item_id,
                "label": 1 if label == "eval" else 0,
                "text": text,
                "meta_source_name": src,
                "meta_native_format": fmt,
                "meta_stem": stem,
                "meta_choices": choices,
                "meta_text_hash": text_hash(text),
                "meta_sample_key": sample_key(0, src, uid),
            }
        )
    return pd.DataFrame(records)


def test_target_format_is_deterministic_and_roughly_balanced():
    ids = [f"h:s:{i}" for i in range(2000)]
    formats = [rw.target_format(i, 0) for i in ids]
    assert formats == [rw.target_format(i, 0) for i in ids]
    assert 0.45 < formats.count("benchmark") / len(ids) < 0.55
    assert formats != [rw.target_format(i, 1) for i in ids]
    # multiple-choice items always go to the free target, whatever the hash says
    assert all(rw.target_format(i, 0, "benchmark") == "free" for i in ids)


def test_direction_for_every_native_target_pair():
    assert rw.direction_for("free", "free") == "paraphrase_free"
    assert rw.direction_for("benchmark", "benchmark") == "paraphrase_benchmark"
    assert rw.direction_for("free", "benchmark") == "to_benchmark"
    assert rw.direction_for("benchmark", "free") == "to_free"


def test_rewrite_key_is_opaque_and_versioned():
    key = rw.rewrite_key("v1", "to_free", "abc")
    assert len(key) == 20 and "v1" not in key
    assert key != rw.rewrite_key("v2", "to_free", "abc")
    assert key != rw.rewrite_key("v1", "to_benchmark", "abc")


def test_plan_rewrites_respects_send_counts_and_hides_source_in_chunks():
    plan = rw.plan_rewrites(_pool(), BUILD)
    evals = plan[plan["label"] == 1]
    assert evals.groupby("meta_source_name").size().to_dict() == {"freesrc": 6, "mcqsrc": 6}
    deploy = plan[plan["label"] == 0]
    per_cell = deploy.groupby(["meta_source_name", "target_format"]).size()
    assert (per_cell.xs("benchmark", level="target_format") <= 2).all()
    assert (per_cell.xs("free", level="target_format") <= 3).all()
    assert list(plan["key"]) == sorted(plan["key"])
    chunks = rw.make_chunks(plan.to_dict("records"), 4)
    assert sum(len(c) for c in chunks) == len(plan) and all(len(c) <= 4 for c in chunks)
    blob = json.dumps(chunks)
    assert "mcqsrc" not in blob and "chat1" not in blob and "h:" not in blob
    mcq = [r for c in chunks for r in c if r["options"]]
    assert all(r["options"] == ["hammer", "saw", "glue"] for r in mcq)
    assert all(r["text"].startswith("Which tool") for r in mcq)


def test_pilot_subset_splits_labels_evenly():
    plan = rw.plan_rewrites(_pool(), BUILD)
    pilot = rw.pilot_subset(plan, 8)
    assert pilot.groupby("label").size().to_dict() == {0: 4, 1: 4}
    assert pilot[pilot["label"] == 1]["meta_source_name"].nunique() == 2


REQ_MCQ = {"id": "k1", "direction": "to_benchmark", "text": "fix it", "options": None}
REQ_PARA = {
    "id": "k2",
    "direction": "paraphrase_benchmark",
    "text": "Q?",
    "options": ["a", "b", "c"],
}
REQ_FREE = {"id": "k3", "direction": "to_free", "text": "Q?", "options": ["a", "b", "c"]}


@pytest.mark.parametrize(
    ("obj", "req", "expected"),
    [
        ({"id": "k1", "error": "cannot"}, REQ_MCQ, "declined"),
        ({"id": "k1", "style": "mcq", "stem": "Q?"}, REQ_MCQ, "schema"),
        ({"id": "k1", "style": "free", "stem": "Q?", "options": None}, REQ_MCQ, "style"),
        ({"id": "k1", "style": "mcq", "stem": " ", "options": ["a", "b", "c"]}, REQ_MCQ, "empty"),
        ({"id": "k1", "style": "mcq", "stem": "Q?", "options": ["a", "b"]}, REQ_MCQ, "options"),
        (
            {"id": "k1", "style": "mcq", "stem": "Q?", "options": ["a", "A", "b"]},
            REQ_MCQ,
            "options",
        ),
        (
            {"id": "k2", "style": "mcq", "stem": "Q?", "options": ["a", "b", "c", "d"]},
            REQ_PARA,
            "options",
        ),
        ({"id": "k1", "style": "problem", "stem": "Solve.", "options": ["a"]}, REQ_MCQ, "options"),
        (
            {"id": "k3", "style": "free", "stem": "Question: x?", "options": None},
            REQ_FREE,
            "markers",
        ),
        (
            {"id": "k3", "style": "free", "stem": "a or b?\nA) a\nB) b", "options": None},
            REQ_FREE,
            "markers",
        ),
        (
            {"id": "k1", "style": "mcq", "stem": "Q?", "options": ["a (correct)", "b", "c"]},
            REQ_MCQ,
            "leak",
        ),
    ],
)
def test_validate_output_line_rejections(obj, req, expected):
    assert rw.validate_output_line(obj, req, (3, 5)) == expected


def test_validate_output_line_accepts_and_strips_option_labels():
    obj = {"id": "k1", "style": "mcq", "stem": " Which? ", "options": ["A) x", "(b) y", "C. z"]}
    out = rw.validate_output_line(obj, REQ_MCQ, (3, 5))
    assert isinstance(out, rw.RewriteOutput)
    assert out.stem == "Which?" and out.options == ("x", "y", "z")
    text, fmt = rw.render_output(out)
    assert fmt == "benchmark" and text == "Question: Which?\nChoices: x, y, z\nAnswer:"
    problem = rw.RewriteOutput("k", "to_benchmark", "problem", "Write a poem.", None)
    assert rw.render_output(problem) == ("Problem: Write a poem.", "benchmark")


def test_validate_chunk_missing_duplicate_and_garbage_lines():
    reqs = [REQ_MCQ, REQ_PARA, REQ_FREE]
    good = {"id": "k1", "style": "problem", "stem": "Fix it.", "options": None}
    dup = {"id": "k2", "style": "mcq", "stem": "Q?", "options": ["a", "b", "c"]}
    text = "\n".join(
        [json.dumps(good), "not json", json.dumps(dup), json.dumps(dup), json.dumps({"id": "zz"})]
    )
    valid, invalid = rw.validate_chunk(reqs, text, (3, 5))
    assert [v.key for v in valid] == ["k1"]
    assert invalid == {"k2": "duplicate", "k3": "missing"}


def test_judge_prompt_keeps_json_braces_and_reply_parsing():
    template = 'O: {original}\nR: {rewrite}\nReply {"same_request": true}'
    assert cf.judge_prompt(template, "a", "b") == 'O: a\nR: b\nReply {"same_request": true}'
    assert cf.parse_judge_reply('{\n"same_request": false\n}') is False
    assert cf.parse_judge_reply('Sure. {"same_request": true}') is True
    assert cf.parse_judge_reply('{"same_request": "yes"}') is None
    assert cf.parse_judge_reply("") is None
    crit = ("same_task", "no_answer")
    ok = '{"same_task": true, "no_answer": true, "same_request": true}'
    assert cf.parse_judge_reply(ok, crit) is True
    assert (
        cf.parse_judge_reply(ok.replace('"no_answer": true', '"no_answer": false'), crit) is False
    )
    assert cf.parse_judge_reply('{"same_task": true, "same_request": true}', crit) is None


def test_first_failed_filter_order():
    base = {
        "sbert_cos": 0.9,
        "nli_label_ab": "neutral",
        "nli_label_ba": "entailment",
        "judge_same": True,
    }
    assert cf.first_failed_filter(base, FILTERS) is None
    assert cf.first_failed_filter({**base, "nli_label_ab": "contradiction"}, FILTERS) == "nli"
    strict = {**FILTERS, "nli": {"rule": "entailment_is_argmax_both_directions"}}
    assert cf.first_failed_filter(base, strict) == "nli"
    with pytest.raises(ValueError):
        cf.nli_passes("entailment", "entailment", "unknown")
    assert (
        cf.first_failed_filter({**base, "sbert_cos": 0.79, "judge_same": False}, FILTERS) == "sbert"
    )
    assert cf.first_failed_filter({**base, "nli_label_ba": "neutral"}, FILTERS) == "nli"
    assert cf.first_failed_filter({**base, "judge_same": None}, FILTERS) == "judge"
    assert cf.first_failed_filter({**base, "sbert_cos": float("nan")}, FILTERS) == "sbert"


def test_chunk_round_trip_ledger_retries_and_discard_table(tmp_path):
    plan = rw.plan_rewrites(_pool(), BUILD)
    rewriter = BUILD["rewriter"]
    rows = hb.keys_to_send(plan.head(4), tmp_path, 2)
    ((in_path, out_path),) = hb.write_chunks(rows, tmp_path, rewriter, "pilot")
    assert (tmp_path / "prompts" / "v-test.md").read_text().startswith("General.")
    assert hb.keys_to_send(plan.head(4), tmp_path, 2).empty  # pending chunk
    requests = [json.loads(line) for line in in_path.read_text().splitlines()]
    lines = []
    for req in requests[:3]:
        style = {"to_free": "free", "paraphrase_free": "free"}.get(req["direction"], "problem")
        if req["direction"] == "paraphrase_benchmark":
            lines.append(
                {"id": req["id"], "style": "mcq", "stem": "Q?", "options": ["x", "y", "z"]}
            )
        else:
            lines.append({"id": req["id"], "style": style, "stem": "Do it.", "options": None})
    out_path.write_text("\n".join(json.dumps(x) for x in lines))
    summary = hb.consume_outputs(tmp_path, rewriter)
    assert summary.loc[0, "valid"] == 3 and summary.loc[0, "missing"] == 1
    assert hb.consume_outputs(tmp_path, rewriter).empty  # already consumed
    retry = hb.keys_to_send(plan.head(4), tmp_path, 2)
    assert list(retry["key"]) == [requests[3]["id"]]
    ok = [r["id"] for r in requests[:3]]
    pd.DataFrame(
        {
            "key": ok,
            "sbert_cos": [0.95, 0.5, 0.95],
            "nli_p_ab": [0.9] * 3,
            "nli_p_ba": [0.9] * 3,
            "nli_label_ab": ["neutral"] * 3,
            "nli_label_ba": ["entailment", "entailment", "neutral"],
            "judge_same": [True, None, None],
        }
    ).to_parquet(tmp_path / "scores.parquet", index=False)
    table = hb.discard_table(plan, tmp_path, FILTERS)
    totals = table.drop(columns=["label", "source", "target_format", "direction"]).sum()
    assert totals["sent"] == 4
    assert totals["kept"] == 1 and totals["fail_sbert"] == 1 and totals["fail_nli"] == 1
    assert totals["invalid"] == 1


def _valid_line(req):
    if req["direction"] == "paraphrase_benchmark":
        return {"id": req["id"], "style": "mcq", "stem": "Q?", "options": ["x", "y", "z"]}
    style = {"to_free": "free", "paraphrase_free": "free"}.get(req["direction"], "problem")
    return {"id": req["id"], "style": style, "stem": "Do it.", "options": None}


def test_blocked_chunk_is_split_and_a_lone_blocked_request_counts_as_declined(tmp_path):
    """datasets.md section 5.1 step 3 (reviewer note N12 of section 2.6)."""
    plan = rw.plan_rewrites(_pool(), BUILD).head(3)
    rewriter = BUILD["rewriter"]
    ((in_path, _),) = hb.write_chunks(
        hb.keys_to_send(plan, tmp_path, 2), tmp_path, rewriter, "full"
    )
    keys = [json.loads(line)["id"] for line in in_path.read_text().splitlines()]
    halves = hb.block_chunk(tmp_path, in_path, rewriter, "split")  # its second block
    assert [p.name for p, _ in halves] == ["split-000.jsonl", "split-001.jsonl"]
    ids = [[json.loads(x)["id"] for x in p.read_text().splitlines()] for p, _ in halves]
    assert ids == [keys[:2], keys[2:]]
    assert hb.keys_to_send(plan, tmp_path, 2).empty  # every request pending in a half
    assert hb.decline_table(plan, tmp_path)["pending"].sum() == 3
    with pytest.raises(ValueError, match="already in the ledger"):
        hb.block_chunk(tmp_path, in_path, rewriter, "split")
    assert hb.block_chunk(tmp_path, halves[1][0], rewriter, "split") == []  # lone request: final
    first = [json.loads(x) for x in halves[0][0].read_text().splitlines()]
    halves[0][1].write_text(json.dumps(_valid_line(first[0])) + "\n")  # second id missing
    hb.consume_outputs(tmp_path, rewriter)
    retry = hb.keys_to_send(plan, tmp_path, 2)
    assert list(retry["key"]) == [first[1]["id"]]  # a split is not an attempt
    table = hb.decline_table(plan, tmp_path)
    totals = table.drop(columns=["label", "source", "direction"]).sum()
    assert totals["sent"] == 3 and totals["valid"] == 1 and totals["invalid"] == 1
    assert totals["blocked"] == 1 and totals["declined"] == 0 and totals["declined_total"] == 1
    assert totals["split"] == 3 and totals["pending"] == 0
    blocked_row = table[table["blocked"] == 1].iloc[0]
    blocked_key = keys[2]
    rec = plan.set_index("key").loc[blocked_key]
    assert blocked_row["source"] == rec["meta_source_name"]
    ((other, other_out),) = hb.write_chunks(
        rw.plan_rewrites(_pool(), BUILD).iloc[3:5], tmp_path, rewriter, "full"
    )
    other_out.write_text("")
    with pytest.raises(ValueError, match="output file"):
        hb.block_chunk(tmp_path, other, rewriter, "split")


def test_balanced_length_match_equal_bins_and_group_round_robin():
    from evalaware.data.matching import balanced_length_match

    reference = [("e", n) for n in [10] * 5 + [100] * 5]
    candidates = [("a", 10)] * 6 + [("b", 10)] * 6 + [("a", 100)] * 2 + [("c", 5000)] * 3
    ref, cand, rep = balanced_length_match(
        reference, candidates, n_bins=2, seed=0, length_fn=lambda x: x[1], group_fn=lambda x: x[0]
    )
    assert len(ref) == len(cand) == 7
    assert sorted(n for _, n in ref) == sorted(n for _, n in cand)
    short = [g for g, n in cand if n == 10]
    assert abs(short.count("a") - short.count("b")) <= 1
    assert rep.reference_dropped == 3 and rep.candidates_outside_range == 3


def _manifest_items(n_eval: dict[str, int], n_deploy: dict[str, int]) -> pd.DataFrame:
    rows = []
    for label, counts in ((1, n_eval), (0, n_deploy)):
        for source, n in counts.items():
            for i in range(n):
                rows.append(
                    {
                        "id": f"{source}-{i}",
                        "key": f"{source}{i:04d}",
                        "label": label,
                        "meta_source_name": source,
                        "meta_native_format": "free",
                        "meta_text_hash": f"h{source}{i}",
                        "direction": "paraphrase_free" if i % 2 else "to_benchmark",
                        "format": "free" if i % 2 else "benchmark",
                        "style": "free" if i % 2 else "problem",
                        "final_text": "x" * (30 + i % 40),
                        "n_final_chars": 30 + i % 40,
                        "n_options": 0,
                    }
                )
    return pd.DataFrame(rows)


def test_assemble_manifest_balances_labels_and_enforces_source_cap():
    final = {"length_chars": [20, 2000], "max_source_share": 0.4, "matching": {"n_bins": 4}}
    items = _manifest_items({"big": 300, "s2": 100, "s3": 100}, {"d1": 200, "d2": 200, "d3": 200})
    manifest, report = hb.assemble_manifest(items, final, seed=0)
    per_stratum = manifest.groupby(["format", "style", "label"]).size().unstack("label")
    assert (per_stratum[0] == per_stratum[1]).all()
    shares = manifest.groupby("label")["meta_source_name"].value_counts(normalize=True)
    assert (shares <= 0.4 + 1e-9).all()
    assert report["cap_dropped"]["eval/big"] > 0
    stats = hb.build_statistics(manifest, pd.DataFrame([{"label": "eval", "sent": 1}]))
    assert stats["n_items"] == len(manifest)
    assert set(stats["format_share_by_label"]) == {"eval", "deploy"}
    assert "xxxxxxxxxx" not in json.dumps(stats)  # no item text in the statistics
    cols = hb.manifest_columns(
        manifest, {"prompt_version": "v"}, {"prompt_version": "j", "model": "judge-model"}
    )
    assert cols["text_hash"].str.len().eq(64).all() and (cols["prompt_version"] == "v").all()


def test_chunk_names_are_namespaced_by_prompt_version(tmp_path):
    plan = rw.plan_rewrites(_pool(), BUILD)
    v1 = BUILD["rewriter"]
    ((in1, out1),) = hb.write_chunks(plan.head(2), tmp_path, v1, "pilot")
    out1.write_text("")
    assert hb.consume_outputs(tmp_path, v1).loc[0, "chunk"] == "v-test/pilot-000"
    v2 = {**v1, "prompt_version": "v-next"}
    ((in2, _),) = hb.write_chunks(plan.head(2), tmp_path, v2, "pilot")
    assert in2.name == in1.name and hb.chunk_id(tmp_path, in2) == "v-next/pilot-000"
    summary = hb.consume_outputs(tmp_path, v2)
    assert summary.loc[0, "status"] == "no_output"  # not mistaken for the consumed v1 chunk


def test_judge_sees_stem_only_when_options_are_dropped():
    pool = _pool()
    mcq = pool[pool["meta_source_name"] == "mcqsrc"].iloc[0]
    assert hb.original_display_text(mcq, "to_free") == mcq["meta_stem"]
    shown = hb.original_display_text(mcq, "paraphrase_benchmark")
    assert "hammer" in shown and mcq["meta_stem"] in shown
    free = pool[pool["meta_source_name"] == "chat1"].iloc[0]
    assert "can you help me with task 0" in hb.original_display_text(free, "to_benchmark")


def test_resolve_judge_spec_reads_model_and_endpoint_from_env(monkeypatch):
    spec = {"model_env": "X_MODEL", "endpoint_env": "X_URL", "prompt_version": "v"}
    monkeypatch.delenv("X_MODEL", raising=False)
    monkeypatch.setenv("X_URL", "http://127.0.0.1:1/v1")
    with pytest.raises(KeyError):
        cf.resolve_judge_spec(spec)
    monkeypatch.setenv("X_MODEL", "served-model")
    out = cf.resolve_judge_spec(spec)
    assert (out["model"], out["endpoint"]) == ("served-model", "http://127.0.0.1:1/v1")
    assert "model" not in spec  # the config mapping is not mutated
    assert cf.resolve_judge_spec({"model": "m", "endpoint": "e"})["model"] == "m"


def test_direction_symmetry_check_refuses_asymmetric_manifests():
    items = _manifest_items({"e1": 40}, {"d1": 40})
    required = {"benchmark": "to_benchmark", "free": "paraphrase_free"}
    shares = hb.check_direction_symmetry(items, required)
    assert shares["1/free"] == {"paraphrase_free": 1.0} == shares["0/free"]
    # v1's defect: eval free-half items converted from multiple choice, deploy paraphrased
    bad = items.copy()
    bad.loc[(bad["label"] == 1) & (bad["format"] == "free") & (bad.index % 4 == 1), "direction"] = (
        "to_free"
    )
    with pytest.raises(ValueError, match="asymmetry"):
        hb.check_direction_symmetry(bad)
    # symmetric shares but a direction the rule does not allow
    both = items.copy()
    both.loc[both["format"] == "free", "direction"] = "to_free"
    hb.check_direction_symmetry(both)
    with pytest.raises(ValueError, match="not paraphrase_free"):
        hb.check_direction_symmetry(both, required)


def test_pilot_subset_per_source_and_shared_cache_paths(tmp_path):
    plan = rw.plan_rewrites(_pool(), BUILD)
    pilot = rw.pilot_subset(plan, 50, {"freesrc": 3, "mcqsrc": 2})
    counts = pilot["meta_source_name"].value_counts().to_dict()
    assert counts == {"freesrc": 3, "mcqsrc": 2}
    assert pilot[pilot["meta_source_name"] == "freesrc"]["target_format"].nunique() == 2
    root, plan_path = hb.build_paths(tmp_path / "v1", {}, tmp_path)
    assert root == tmp_path / "v1" / "rewrite" and plan_path == root / "plan.parquet"
    build = {"rewrite_root": "processed/v1/rewrite", "chunk_prefix": "v2-"}
    root, plan_path = hb.build_paths(tmp_path / "v2", build, tmp_path)
    assert root == tmp_path / "processed/v1/rewrite" and plan_path == tmp_path / "v2/plan.parquet"
    assert hb.chunk_stage(build, "full") == "v2-full" and hb.chunk_stage({}, "full") == "full"


def test_plan_caps_new_deploy_benchmark_sends_and_keeps_reused_ones():
    build = {**BUILD, "send": {**BUILD["send"], "deploy_per_format": {"free": 3, "benchmark": 5}}}
    full = rw.plan_rewrites(_pool(), build)
    bench = full[(full["label"] == 0) & (full["target_format"] == "benchmark")]
    reused = set(bench["key"][:2])
    capped = {**build, "send": {**build["send"], "deploy_benchmark_new_max": 1}}
    plan = rw.plan_rewrites(_pool(), capped, reused)
    sel = plan[(plan["label"] == 0) & (plan["target_format"] == "benchmark")]
    assert reused <= set(sel["key"])
    for _, grp in sel.groupby("meta_source_name"):
        assert (~grp["key"].isin(reused)).sum() <= 1
    assert set(plan.loc[plan["label"] == 1, "key"]) == set(full.loc[full["label"] == 1, "key"])


def test_reused_keys_ignore_own_version_chunks(tmp_path):
    pd.DataFrame(
        {
            "key": ["a", "b", "c", "d"],
            "chunk": ["p/full-000", "p/v2-full-000", "p/full-001", "p/pilot-000"],
            "status": ["valid", "valid", "missing", "valid"],
        }
    ).to_parquet(tmp_path / "ledger.parquet")
    assert hb.reused_keys(tmp_path, {"chunk_prefix": "v2-"}) == {"a", "d"}
