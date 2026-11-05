"""New managed payload retirement retains canonical weights/evidence, never old artifacts."""

import hashlib

import pytest
import torch

from evalaware.compute.recovery_retirement import retire_payloads
from evalaware.sft.durable_training import remaining_storage
from evalaware.sft.recovery import RecoveryStore, load_recovery_config


def prepared(tmp_path):
    root = tmp_path / "new-job"
    root.mkdir()
    config = load_recovery_config()
    store = RecoveryStore(root / "recovery", config, {"seed": 1000, "condition": "open"})
    proofs = {}
    for step in (3, 6):
        path = root / "canonical" / f"step-{step}"
        path.mkdir(parents=True)
        weights = path / "adapter_model.safetensors"
        weights.write_bytes(f"canonical immutable weight {step}".encode())
        proof = dict(
            path=str(path.relative_to(root)),
            sha256=hashlib.sha256(weights.read_bytes()).hexdigest(),
            trainable_sha256="a" * 64,
        )
        proofs[str(step)] = proof
        store.save(
            {"step": step, "weights": torch.ones(2), "observer": {"canonical": dict(proofs)}}
        )
    return store, proofs


def test_retirement_is_scoped_atomic_idempotent_and_preserves_all_weights(tmp_path):
    old = tmp_path / "historical" / "optimizer.pt"
    old.parent.mkdir()
    old.write_bytes(b"never touch old files")
    store, proofs = prepared(tmp_path)
    result = retire_payloads(
        store.root,
        final_step=6,
        adapter_sha256=proofs["6"]["sha256"],
        identity_sha256=store.identity_sha,
    )
    assert result["final_step"] == 6
    assert not list(store.root.rglob("state.pt"))
    assert len(list(store.root.glob("generation-*/header.json"))) == 2
    assert old.read_bytes() == b"never touch old files"
    assert len(list(store.root.parent.glob("canonical/*/adapter_model.safetensors"))) == 2
    assert (
        retire_payloads(
            store.root,
            final_step=6,
            adapter_sha256=proofs["6"]["sha256"],
            identity_sha256=store.identity_sha,
        )
        == result
    )


@pytest.mark.parametrize(
    "defect", ["wrong-final", "missing-canonical", "aliased-canonical", "corrupt-payload"]
)
def test_retirement_rejects_before_deleting_any_generation(tmp_path, defect):
    store, proofs = prepared(tmp_path)
    final = proofs["6"]["sha256"]
    if defect == "wrong-final":
        final = "b" * 64
    elif defect == "missing-canonical":
        (store.root.parent / proofs["3"]["path"] / "adapter_model.safetensors").unlink()
    elif defect == "aliased-canonical":
        weights = store.root.parent / proofs["3"]["path"] / "adapter_model.safetensors"
        other = tmp_path / "outside"
        other.write_bytes(weights.read_bytes())
        weights.unlink()
        weights.symlink_to(other)
    else:
        (store.root / "generation-00000003/state.pt").write_bytes(b"corrupt")
    with pytest.raises((ValueError, FileNotFoundError)):
        retire_payloads(
            store.root, final_step=6, adapter_sha256=final, identity_sha256=store.identity_sha
        )
    assert len(list(store.root.glob("generation-*/state.pt"))) == 2


def test_entire_remaining_family_forecast_stops_early_and_does_not_assume_all_states_fit():
    config = load_recovery_config()
    fits = remaining_storage(
        config, measured_remote_bytes=25_000_000_000, pending_trainings=15, pending_capabilities=51
    )
    assert fits <= config.remote_new_bytes
    with pytest.raises(ValueError, match="complete remaining"):
        remaining_storage(
            config,
            measured_remote_bytes=35_000_000_000,
            pending_trainings=15,
            pending_capabilities=51,
        )
    with pytest.raises(ValueError):
        remaining_storage(
            config,
            measured_remote_bytes=0,
            pending_trainings=16,
            pending_capabilities=51,
            current_ring_bytes=config.peak_ring_bytes + 1,
        )
