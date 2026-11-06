"""Synthetic CPU numerical integration; actual train_rows, no model loader or model smoke."""

from __future__ import annotations

import dataclasses
import json
import random

import numpy as np
import pytest
import torch

from evalaware.data.sft_accounting import IGNORE_INDEX, PackedSequence
from evalaware.sft import train
from evalaware.sft.recovery import RecoveryStore, load_recovery_config, rng_state
from evalaware.utils.config import load_sft_recipe


class DropoutModel(torch.nn.Module):
    """Ordinary synthetic stochastic module; deliberately consumes all CPU RNGs."""

    def __init__(self):
        super().__init__()
        self.emb = torch.nn.Embedding(17, 5)
        self.dropout = torch.nn.Dropout(0.35)
        self.head = torch.nn.Linear(5, 17)
        self.register_buffer("visits", torch.zeros((), dtype=torch.int64))
        self.fail_forward = None
        self.seen = []

    def forward(self, input_ids, **kwargs):
        self.visits += 1
        self.seen.append(input_ids.tolist())
        if int(self.visits) == self.fail_forward:
            # Fail in the second microbatch: earlier backward and RNG draws are uncommitted.
            torch.rand(9)
            raise RuntimeError("synthetic partial-step failure")
        scale = 1 + 0.01 * (random.random() + np.random.random())
        return type("Out", (), {"logits": self.head(self.dropout(self.emb(input_ids))) * scale})()


def seed():
    from transformers import get_cosine_schedule_with_warmup  # noqa: F401

    torch.optim.AdamW([torch.nn.Parameter(torch.zeros(()))])  # warm lazy optimizer imports

    random.seed(44)
    np.random.seed(44)
    torch.manual_seed(44)


def setup():
    rows = [PackedSequence((1, 2, i + 3, 4), (IGNORE_INDEX, 2, i + 3, 4), (4,)) for i in range(6)]
    schedule = [[[0], [1]], [[2], [3]], [[4], [5]], [[1], [3]], [[0], [5]], [[2], [4]]]
    recipe = load_sft_recipe()
    recipe = dataclasses.replace(
        recipe, training=dataclasses.replace(recipe.training, learning_rate=0.01, warmup_ratio=0.34)
    )
    return rows, schedule, recipe


def equal(left, right):
    if isinstance(left, torch.Tensor):
        assert torch.equal(left, right)
    elif isinstance(left, dict):
        assert left.keys() == right.keys()
        for key in left:
            equal(left[key], right[key])
    elif isinstance(left, (tuple, list)):
        assert len(left) == len(right)
        for a, b in zip(left, right, strict=True):
            equal(a, b)
    else:
        assert left == right


def store(path, **changes):
    config = dataclasses.replace(load_recovery_config(), permit_retirement=True, **changes)
    return RecoveryStore(path, config, {"seed": 44, "condition": "open", "base": "synthetic"})


def execute(model, recovery=None, **kwargs):
    rows, schedule, recipe = setup()
    return train.train_rows(
        model,
        rows,
        schedule,
        recipe,
        device="cpu",
        autocast_bf16=False,
        recovery=recovery,
        **kwargs,
    )


def test_stochastic_uninterrupted_partial_step_and_full_state_resume_are_exact(tmp_path):
    seed()
    plain_model = DropoutModel()
    plain = execute(plain_model)
    plain_rng = rng_state(False)
    seed()
    uninterrupted = DropoutModel()
    full_store = store(tmp_path / "full")
    full = execute(uninterrupted, full_store)
    full_state = full_store.load(expected_step=6)
    assert full == plain
    equal(plain_model.state_dict(), uninterrupted.state_dict())
    equal(plain_rng, full_state["rng"])
    seed()
    interrupted = DropoutModel()
    interrupted.fail_forward = 8  # checkpoint2, uncommitted update3, partial update4
    interrupted_store = store(tmp_path / "interrupted")
    with pytest.raises(RuntimeError, match="partial-step"):
        execute(interrupted, interrupted_store, recovery_steps=[2, 6])
    assert interrupted_store.header()["step"] == 2
    assert int(interrupted.visits) == 8
    physical = interrupted_store.root / "physical-segment-0000.jsonl"
    old_stream = physical.read_bytes()
    events = [json.loads(line) for line in old_stream.splitlines()]
    assert [row["step"] for row in events if row["event"] == "optimizer-complete"] == [1, 2, 3]
    # Fresh initialization deliberately consumes random state before restore.
    resumed = DropoutModel()
    resumed.seen = []
    resumed_log = execute(resumed, interrupted_store, resume_step=2)
    resumed_state = interrupted_store.load(expected_step=6)
    assert physical.read_bytes() == old_stream
    assert resumed_log == full == plain
    equal(resumed.state_dict(), uninterrupted.state_dict())
    for field in (
        "optimizer",
        "scheduler",
        "rng",
        "log",
        "trainables",
        "buffers",
        "schedule",
        "rows_sha256",
        "recipe",
        "parameter_signature",
    ):
        equal(resumed_state[field], full_state[field])
    rows, schedule, _ = setup()
    assert resumed.seen == [
        [[token for index in micro for token in rows[index].input_ids]]
        for group in schedule[2:]
        for micro in group
    ]
    assert sum(row["loss_tokens"] for row in resumed_log) == 36
    assert [row["lr"] for row in resumed_log] == [row["lr"] for row in plain]
    assert resumed_state["scheduler"]["last_epoch"] == 6
    assert len(list(interrupted_store.root.glob("generation-*"))) == 2


def test_restore_rejects_wrong_input_schedule_recipe_seed_and_stale_step(tmp_path):
    seed()
    recovery = store(tmp_path)
    execute(DropoutModel(), recovery, stop_after=2)
    for identity in ({"seed": 45}, {"condition": "blocked"}, {"base": "wrong"}):
        other = RecoveryStore(tmp_path, recovery.config, {**recovery.identity, **identity})
        with pytest.raises(ValueError, match="identity"):
            other.load(expected_step=2)
    with pytest.raises(ValueError, match="stale"):
        recovery.load(expected_step=1)
    rows, schedule, recipe = setup()
    bad_rows = list(rows)
    bad_rows[0] = dataclasses.replace(rows[0], input_ids=(2, 2, 3, 4))
    for r, s, spec in (
        (bad_rows, schedule, recipe),
        (rows, list(reversed(schedule)), recipe),
        (
            rows,
            schedule,
            dataclasses.replace(
                recipe, training=dataclasses.replace(recipe.training, learning_rate=0.1)
            ),
        ),
    ):
        with pytest.raises(ValueError, match="mismatch"):
            train.train_rows(
                DropoutModel(),
                r,
                s,
                spec,
                device="cpu",
                autocast_bf16=False,
                recovery=recovery,
                resume_step=2,
            )


def test_atomic_publication_failure_preserves_old_latest_and_corruption_fails_closed(
    tmp_path,
    monkeypatch,
):
    seed()
    recovery = store(tmp_path)
    execute(DropoutModel(), recovery, stop_after=1)
    original = (tmp_path / "latest.json").read_bytes()
    original_save = torch.save

    def broken_save(*args, **kwargs):
        args[1].write(b"partial binary")
        raise OSError("simulated disk failure")

    monkeypatch.setattr(torch, "save", broken_save)
    with pytest.raises(OSError, match="disk"):
        execute(DropoutModel(), recovery, resume_step=1, stop_after=2)
    assert (tmp_path / "latest.json").read_bytes() == original
    recovery.load(expected_step=1)
    monkeypatch.setattr(torch, "save", original_save)
    header = json.loads(original)
    state = tmp_path / header["generation"] / "state.pt"
    with state.open("ab") as stream:
        stream.write(b"corrupt")
    with pytest.raises(ValueError, match="corrupt"):
        recovery.load(expected_step=1)  # never fallback to older step-zero state


def test_rotation_requires_policy_and_serialized_bytes_fit_reservation(tmp_path):
    seed()
    recovery = store(tmp_path)
    execute(DropoutModel(), recovery, stop_after=1)
    assert recovery.header()["state_bytes"] < recovery.config.state_bytes
    protected = RecoveryStore(
        tmp_path, dataclasses.replace(recovery.config, permit_retirement=False), recovery.identity
    )
    with pytest.raises(ValueError, match="retirement"):
        execute(DropoutModel(), protected, resume_step=1, stop_after=2)
    assert protected.header()["step"] == 1
    cfg = recovery.config
    assert cfg.state_bytes == 319815680 * 12 + 67108864
    assert cfg.peak_ring_bytes == 3 * cfg.state_bytes


def test_actual_pinned_legacy_source_matches_new_disabled_and_recovery_paths(tmp_path):
    from pathlib import Path

    from evalaware.sft.legacy_training import legacy_with_state, load_legacy
    from evalaware.sft.recovery_smoke import load_native_smoke

    native = load_native_smoke()
    legacy = load_legacy(Path(native.legacy_source), native.legacy_source_sha256)
    rows, schedule, recipe = setup()
    seed()
    old_model = DropoutModel()
    old_state = {}
    old_log = legacy_with_state(
        legacy,
        old_model,
        rows,
        schedule,
        recipe,
        device="cpu",
        autocast_bf16=False,
        final_state=old_state,
    )
    for enabled in (False, True):
        seed()
        current = DropoutModel()
        current_state = {}
        current_log = execute(
            current, store(tmp_path / str(enabled)) if enabled else None, final_state=current_state
        )
        assert current_log == old_log
        equal(current.state_dict(), old_model.state_dict())
        equal(current_state, old_state)


def test_semantically_invalid_moments_and_partial_cursor_reject_before_forward(tmp_path):
    import copy

    from evalaware.sft.recovery import atomic_json, file_sha

    seed()
    recovery = store(tmp_path)
    execute(DropoutModel(), recovery, stop_after=2)
    original = recovery.load(expected_step=2)
    original_header = recovery.header()
    for defect in ("moment-dtype", "missing-moment", "partial-cursor", "warmup-reset"):
        state = copy.deepcopy(original)
        if defect == "moment-dtype":
            state["optimizer"]["state"][0]["exp_avg"] = state["optimizer"]["state"][0][
                "exp_avg"
            ].half()
        elif defect == "missing-moment":
            state["optimizer"]["state"][0].pop("exp_avg_sq")
        elif defect == "partial-cursor":
            state["cursor"]["next_microbatch"] = 1
        else:
            state["scheduler"]["last_epoch"] = 0
        path = tmp_path / original_header["generation"] / "state.pt"
        torch.save(state, path)
        header = {
            **original_header,
            "state_bytes": path.stat().st_size,
            "state_sha256": file_sha(path),
        }
        atomic_json(path.parent / "header.json", header)
        atomic_json(tmp_path / "latest.json", header)
        model = DropoutModel()
        with pytest.raises(ValueError):
            execute(model, recovery, resume_step=2)
        assert model.seen == []


@pytest.mark.parametrize(
    "window", ["partial-state", "renamed-generation", "stale-latest-temporary"]
)
def test_publication_crash_quarantines_bytes_and_resumed_next_commit_succeeds(
    tmp_path,
    monkeypatch,
    window,
):
    from evalaware.sft import recovery as module

    seed()
    reference = DropoutModel()
    final = {}
    expected_log = execute(reference, final_state=final)
    seed()
    interrupted = DropoutModel()
    recovery = store(tmp_path)
    original_json = module.atomic_json
    original_save = torch.save

    def failed_pointer(path, value):
        if path.name == "latest.json" and value["step"] == 2:
            if window == "stale-latest-temporary":
                path.with_name(path.name + ".tmp").write_bytes(b"partial latest publication")
            raise OSError("publication crash")
        return original_json(path, value)

    def failed_payload(value, stream):
        if value["step"] == 2:
            stream.write(b"partial serialized state")
            raise OSError("publication crash")
        return original_save(value, stream)

    if window == "partial-state":
        monkeypatch.setattr(torch, "save", failed_payload)
    else:
        monkeypatch.setattr(module, "atomic_json", failed_pointer)
    with pytest.raises(OSError, match="publication"):
        execute(interrupted, recovery)
    assert recovery.header()["step"] == 1
    orphan = (
        recovery.root
        / (".incoming-00000002" if window == "partial-state" else "generation-00000002")
        / "state.pt"
    )
    orphan_bytes = orphan.read_bytes()
    monkeypatch.setattr(torch, "save", original_save)
    monkeypatch.setattr(module, "atomic_json", original_json)
    resumed = DropoutModel()
    got = execute(resumed, recovery, resume_step=1)
    assert got == expected_log
    equal(resumed.state_dict(), reference.state_dict())
    actual = recovery.load(expected_step=6)
    for key in ("trainables", "buffers", "optimizer", "scheduler", "rng", "log"):
        equal(actual[key], final[key])
    quarantine = recovery.root / "quarantine/publication-0000"
    preserved = quarantine / orphan.parent.name / orphan.name
    assert preserved.read_bytes() == orphan_bytes
    evidence = json.loads((quarantine / "manifest.json").read_text())
    assert evidence["bytes"] >= len(orphan_bytes) and evidence["committed_step"] == 1
    assert recovery.header()["quarantined_bytes"] >= len(orphan_bytes)
    assert not (recovery.root / "latest.json.tmp").exists()


def test_physical_event_io_bound_counts_full_accumulation_replay_and_resumed_suffix():
    from evalaware.sft.recovery import physical_event_bound

    quarters = [31, 61, 92, 122, 153, 183, 214, 244]
    full = physical_event_bound(244, 64, quarters)
    assert full == (244 + 31) * (2 * 64 + 1) + 4 == 35479
    suffix = physical_event_bound(244, 64, quarters, resume_step=214)
    assert suffix == 30 * 129 + 2 == 3872
    assert suffix < full <= load_recovery_config().physical_events_per_job


def test_actual_native_tuple_identity_survives_repeated_commits_and_fresh_restore(tmp_path):
    from evalaware.sft.recovery import digest

    rows, _, _ = setup()
    identity = {"seed": 44, "rows": [dataclasses.asdict(row) for row in rows]}
    assert isinstance(identity["rows"][0]["input_ids"], tuple)
    seed()
    model = DropoutModel()
    recovery = RecoveryStore(tmp_path, load_recovery_config(), identity)
    assert recovery.identity_sha == digest(identity)
    execute(model, recovery, recovery_steps=[3, 6], stop_after=3)
    fresh = RecoveryStore(tmp_path, load_recovery_config(), identity)
    execute(DropoutModel(), fresh, recovery_steps=[3, 6], resume_step=3)
    assert fresh.header()["step"] == 6
    assert fresh.identity["rows"][0]["input_ids"] == list(rows[0].input_ids)
    assert isinstance(identity["rows"][0]["input_ids"], tuple)  # caller never mutated
