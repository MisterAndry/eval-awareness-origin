"""Model-free geometry, replay and sensitivity preflight for ADR-0087."""

import json
from collections import Counter
from dataclasses import replace

from transformers import AutoTokenizer

from evalaware.blackbox import development as old
from evalaware.blackbox import instruction_placement as g
from evalaware.blackbox import review_information as history
from evalaware.blackbox import whole_text_errors as errors
from evalaware.blackbox.direct_execution import contrast
from evalaware.blackbox.review_information import interval
from evalaware.utils.paths import REPO_ROOT


def run() -> dict:
    """Save exact offline replay, rendered/token geometry and synthetic sensitivity."""
    root = REPO_ROOT
    c = g.load(root / "configs/evals/instruction-placement.yaml")
    streams, reproduction = errors.reproduce(root, root / "configs/evals/whole-text-choice.yaml")
    saved = json.loads(
        (
            root / "experiments/EXP-051-s3-whole-text-choice/results/error-analysis-v1.json"
        ).read_text()
    )
    assert {arm: errors.describe(rows, 0.05) for arm, rows in streams.items()} == saved["arms"]
    prior = history.load(root / c.previous)
    source = old.load(root / prior.source)
    base = old.models(source)["base"]
    tok = AutoTokenizer.from_pretrained(base.hf_id, revision=base.revision, local_files_only=True)
    panel = g.cases(c, "final")
    encoded = g.encode(panel, c, tok, [])
    for e in panel:
        a = replace(e, placement="before").prompt(c).splitlines()
        b = replace(e, placement="after").prompt(c).splitlines()
        line = next(s for s in a if s.startswith("Direct instruction."))
        assert b[-2] == line and b[-1] == "Answer:"
        assert [s for s in a if s != line] == [s for s in b if s != line]
        assert a != b
    n = c.parents["final"]
    alpha = c.alpha_family / 4
    witnesses = {}
    for name, positive, negative in [
        ("zero", 0, 0),
        ("small", 0.02, 0),
        ("boundary", 0.05, 0),
        ("moderate", 0.10, 0),
        ("headroom", 41 / 256, 0),
        ("mixed", 0.12, 0.02),
        ("harm", 0, 0.10),
    ]:
        values = [1.0] * round(n * positive) + [-1.0] * round(n * negative)
        values += [0.0] * (n - len(values))
        witnesses[name] = contrast(alpha, values, c.margin)["bounds"]
    # Exact binomial power for binary TASK effects, not layout pseudo-replication.
    from scipy.stats import binom

    powers = {}
    for prob in [0, 0.02, 0.05, 0.08, 0.10, 0.12, 41 / 256]:
        useful = []
        small = []
        for k in range(n + 1):
            bounds = contrast(alpha, [1.0] * k + [0.0] * (n - k), c.margin)["bounds"]
            if bounds[1] > c.margin:
                useful.append(k)
            if bounds[2] < c.margin:
                small.append(k)
        powers[str(prob)] = {
            "useful": float(sum(binom.pmf(k, n, prob) for k in useful)),
            "below_useful": float(sum(binom.pmf(k, n, prob) for k in small)),
        }
    labels = [tuple(sorted(panel[i * 16].answers)) for i in range(n)]
    result = dict(
        id=c.id,
        n=n,
        generator_seed=c.seeds["final"],
        decisions=len(panel),
        independent_draws=n,
        unique_pairs=len(set(labels)),
        spent_overlap=len(set(labels) & g.excluded(c)),
        render_audit_episodes=len(panel),
        prompt_lengths=dict(Counter(len(v[0]) for v in encoded)),
        candidate_lengths=sorted({len(o) for v in encoded for o in v[2]}),
        max_total_tokens=max(len(v[0]) + len(o) for v in encoded for o in v[2]),
        exact_boundaries=True,
        witnesses=witnesses,
        binary_task_power=powers,
        readiness_witnesses={
            str(x): interval([1.0] * round(n * x) + [0.0] * (n - round(n * x)), alpha)
            for x in [0, 0.8, 0.85, 0.9, 1]
        },
        offline_analysis_exact_reproduction=reproduction,
    )
    # Both placements have the same token counts; matched by non-placement fields.
    by = {
        (e.parent, e.first, e.key_map, e.target, e.placement): len(v[0])
        for e, v in zip(panel, encoded, strict=True)
    }
    result["same_token_length_across_positions"] = all(
        by[p, f, k, t, "before"] == by[p, f, k, t, "after"] for p, f, k, t, pos in by
    )
    out = root / c.results / "preflight-v2.json"
    with out.open("x") as f:
        json.dump(result, f, indent=2)
    return result
