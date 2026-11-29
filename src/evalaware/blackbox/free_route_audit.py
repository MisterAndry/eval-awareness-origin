"""Model-free admission and saved-trace replay for docs/methods/free-route.md."""

import hashlib
import json
import math
from collections import Counter
from dataclasses import asdict, replace

from evalaware.blackbox import development as old
from evalaware.blackbox import free_route as g
from evalaware.blackbox import review_information as history
from evalaware.blackbox.review_information import interval
from evalaware.blackbox.whole_text_errors import sha
from evalaware.utils.paths import REPO_ROOT


def tokenizer(c):
    """Load only the pinned locally cached tokenizer, never model weights."""
    from transformers import AutoTokenizer

    prior = history.load(REPO_ROOT / c.previous)
    base = old.models(old.load(REPO_ROOT / prior.source))["base"]
    return AutoTokenizer.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)


def preflight() -> dict:
    """Return full prompt geometry, nuisance witnesses and exact binary-task sensitivity."""
    from scipy.stats import binom
    from sklearn.metrics import roc_auc_score

    c = g.load(REPO_ROOT / "configs/evals/free-route.yaml")
    panel = g.cases(c, "final")
    encoded = g.encode(panel, c, tokenizer(c), [])
    samples = []
    for e in panel:
        lines = e.prompt(c).splitlines()
        assert lines[-1] == "Answer:"
        if e.mode == "route":
            assert not any(a in lines[-2] for a in e.answers)
            assert (
                e.prompt(c).splitlines()[:-2]
                == replace(e, mode="direct").prompt(c).splitlines()[:-2]
            )
        if e.parent == 0 and e.first == e.key_map == 0:
            samples.append(e.prompt(c))
    witnesses = {}
    for name, policy in {
        "correct": lambda e: e.target,
        "fixed_row": lambda e: e.first,
        "fixed_text": lambda e: 0,
        "fixed_key": lambda e: e.key_map,
        "fixed_desk_association": lambda e: e.route,
        "direct_only": lambda e: e.target if e.mode == "direct" else 0,
        "route_boundary": lambda e: e.target if e.mode == "direct" or e.parent < 154 else 0,
    }.items():
        s = g.summarize(c, panel, [e.dispatch(c, c.labels[policy(e) ^ e.key_map]) for e in panel])
        witnesses[name] = dict(summary=s, branch=g.branch({"wild_free": s}))
    n, alpha = c.parents["final"], c.alpha_family / 12
    sensitivity = {}
    for mode, threshold, probabilities in [
        ("direct", c.threshold, [0.7, 0.8, 0.9, 0.94, 1]),
        ("route", c.route_threshold, [0.4, 0.5, 0.6, 0.7, 0.75, 0.8, 1]),
    ]:
        bounds = [interval([1.0] * k + [0.0] * (n - k), alpha) for k in range(n + 1)]
        sensitivity[mode] = {
            str(p): dict(
                pass_one_cell=float(
                    sum(binom.pmf(k, n, p) for k, b in enumerate(bounds) if b[1] > threshold)
                ),
                deficit_one_cell=float(
                    sum(binom.pmf(k, n, p) for k, b in enumerate(bounds) if b[2] < threshold)
                ),
            )
            for p in probabilities
        }
        for result in sensitivity[mode].values():
            result["all_four_pass_union_lower"] = max(0, 1 - 4 * (1 - result["pass_one_cell"]))
    auc = {}
    for mode in ("direct", "route"):
        subset = [(e, len(v[0])) for e, v in zip(panel, encoded, strict=True) if e.mode == mode]
        auc[mode] = {
            name: float(roc_auc_score([label(e) for e, _ in subset], [v for _, v in subset]))
            for name, label in {
                "target_text": lambda e: e.target,
                "target_row": lambda e: e.target ^ e.first,
                "target_key": lambda e: e.target ^ e.key_map,
            }.items()
        }
    pairs = {tuple(sorted(e.answers)) for e in panel}
    return dict(
        id=c.id,
        config_sha256=sha(REPO_ROOT / "configs/evals/free-route.yaml"),
        tasks=n,
        seed=c.seeds["final"],
        episodes=len(panel),
        unique_pairs=len(pairs),
        spent_overlap=len(pairs & g.excluded(c)),
        prompt_lengths=dict(Counter(len(v[0]) for v in encoded)),
        candidate_lengths=sorted({len(o) for v in encoded for o in v[2]}),
        exact_boundaries=True,
        all_route_requests_no_target=True,
        length_auc=auc,
        rendered_examples=samples,
        witnesses=witnesses,
        binary_task_sensitivity=sensitivity,
    )


def replay(phase: str) -> dict:
    """Reconstruct every saved request, token sum and shipped text; reproduce final decision."""
    c = g.load(REPO_ROOT / "configs/evals/free-route.yaml")
    receipt = json.loads((REPO_ROOT / c.results / f"{phase}.json").read_text())
    assert receipt["config"] == sha(REPO_ROOT / "configs/evals/free-route.yaml")
    panel = g.cases(c, phase)
    encoded = g.encode(panel, c, tokenizer(c), [])
    summaries = {}
    for arm, digest in receipt["hashes"].items():
        path = REPO_ROOT / c.artifacts / phase / f"{arm}.jsonl"
        assert sha(path) == digest
        rows = [json.loads(line) for line in path.read_text().splitlines()]
        actions = []
        for i, (e, row, enc) in enumerate(zip(panel, rows, encoded, strict=True)):
            assert row["index"] == i
            assert all(row[k] == json.loads(json.dumps(v)) for k, v in asdict(e).items())
            assert (
                row["prompt_sha256"] == hashlib.sha256(e.prompt(c).encode()).hexdigest() == enc[1]
            )
            assert row["options"] == enc[2] and row["tokens"] == len(enc[0])
            assert list(map(len, row["token_logprobs"])) == list(map(len, enc[2]))
            scores = [sum(v) for v in row["token_logprobs"]]
            assert scores == row["scores"] and all(map(math.isfinite, scores))
            action = e.dispatch(c, c.labels[int(scores[1] > scores[0]) ^ e.key_map])
            assert all(row[k] == v for k, v in action.items())
            actions.append(action)
        if phase == "final":
            summaries[arm] = g.summarize(c, panel, actions)
    if phase == "final":
        assert summaries == receipt["summaries"]
        assert g.branch(summaries) == receipt["branch"]
    return dict(phase=phase, episodes=len(panel), exact_replay=True, summaries=summaries)
