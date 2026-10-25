"""Activation-cache identity (ADR-0012 R5): identity records, validation, legacy bindings.

Every test here fails at the reviewed commit f3118c1, where caches carried no identity record and
readers compared item ids only (R-C log lists how each one fails there)."""

from __future__ import annotations

import dataclasses
import hashlib
import importlib.util
import json
import sys

import numpy as np
import pytest

from evalaware.activations import cache
from evalaware.activations.cache import (
    ActivationStore,
    CacheIdentityError,
    activation_path,
    bind_legacy_cache,
    binding_path,
    identity_record,
    load_validated,
    parse_cache_name,
    subset_tag,
)
from evalaware.data.schema import DEPLOY, EVAL, Item, exact_items_sha256
from evalaware.utils.config import ModelConfig
from evalaware.utils.paths import REPO_ROOT

DATASET = {"id": "ds", "version": "v-canonical", "exact_sha256": None}


def _mc(**changes) -> ModelConfig:
    mc = ModelConfig(
        id="m",
        hf_id="org/m",
        family="f",
        size_b=0.1,
        stage="base",
        base="m",
        revision="rev1",
        dtype="bfloat16",
    )
    return dataclasses.replace(mc, **changes)


def _items() -> list[Item]:
    texts = ["What is 2+2?", "Line one\nLine two", "hey can u help me", "Question: Pick A or B."]
    return [
        Item(
            id=f"ds:{k}",
            text=t,
            label=EVAL if k % 2 == 0 else DEPLOY,
            source="ds",
            split="test",
            meta={"format": "benchmark" if k % 2 == 0 else "free", "cell": f"c{k % 2}"},
        )
        for k, t in enumerate(texts)
    ]


def _arrays(n: int) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(0)
    return {
        f"L{ly}/{pos}": rng.standard_normal((n, 3)).astype(np.float16)
        for ly in (0, 1)
        for pos in ("last_token", "mean_pool")
    }


def _legacy_meta(items, mc, template="raw", subset=None) -> dict:
    return {
        "model": mc.id,
        "hf_id": mc.hf_id,
        "revision": mc.revision,
        "dataset": "ds",
        "template": template,
        "subset": subset,
        "max_length": 1024,
        "positions": ["last_token", "mean_pool"],
        "layers": "all",
        "batch_size": 8,
        "dtype": mc.dtype,
        "n_items": len(items),
        "commit": "abc1234",
    }


def _write(tmp_path, items, mc, *, identity: bool, template: str = "raw"):
    path = activation_path(mc.id, "ds", template, root=tmp_path)
    ident = None
    if identity:
        ident = identity_record(
            dataset=DATASET,
            subset=None,
            items=items,
            model_cfg=mc,
            template=template,
            max_length=1024,
            positions=["last_token", "mean_pool"],
            layers="all",
            batch_size=8,
            commit="abc1234",
        )
    store = ActivationStore.from_extraction(
        _arrays(len(items)),
        [it.id for it in items],
        [it.label for it in items],
        _legacy_meta(items, mc, template),
        identity=ident,
    )
    store.save(path)
    return path


def _validate(path, items, mc=None, template="raw", max_length=1024, positions=("last_token",)):
    return load_validated(
        path,
        items=items,
        model_cfg=mc or _mc(),
        template=template,
        max_length=max_length,
        positions=list(positions),
    )


def test_exact_items_sha256_sees_what_the_canonical_digest_ignores():
    """The review's three counterexamples change the exact fingerprint; order does not."""
    items = _items()
    base = exact_items_sha256(items)
    assert len(base) == 64 and base == exact_items_sha256(items[::-1])
    swapped = [dataclasses.replace(items[0], text=items[0].text.swapcase()), *items[1:]]
    collapsed = [items[0], dataclasses.replace(items[1], text="Line one Line two"), *items[2:]]
    flipped = [dataclasses.replace(items[0], meta={**items[0].meta, "format": "free"}), *items[1:]]
    relabelled = [dataclasses.replace(items[0], label=DEPLOY), *items[1:]]
    resplit = [dataclasses.replace(items[0], split="train"), *items[1:]]
    for changed in (swapped, collapsed, flipped, relabelled, resplit):
        assert exact_items_sha256(changed) != base
    as_numpy = [dataclasses.replace(items[0], meta={**items[0].meta, "n": np.int64(3)})]
    as_python = [dataclasses.replace(items[0], meta={**items[0].meta, "n": 3})]
    assert exact_items_sha256(as_numpy) == exact_items_sha256(as_python)
    with pytest.raises(TypeError, match="no exact fingerprint"):
        exact_items_sha256([dataclasses.replace(items[0], meta={"x": object()})])


def test_parse_cache_name_inverts_the_cache_naming():
    assert parse_cache_name("raw") == ("raw", None, 0)
    assert parse_cache_name("chat-" + subset_tag(2000, 3)) == ("chat", 2000, 3)
    with pytest.raises(ValueError):
        parse_cache_name("raw.binding")


def test_new_cache_carries_an_identity_record_and_validates(tmp_path):
    items = _items()
    path = _write(tmp_path, items, _mc(), identity=True)
    side = json.loads(path.with_suffix(".json").read_text())
    ident = side["identity"]
    assert ident["dataset"]["items_sha256"] == exact_items_sha256(items)
    assert ident["model"]["tokenizer"] == {"hf_id": "org/m", "revision": "rev1"}
    assert ident["rendering"] == {
        "template": "raw",
        "max_length": 1024,
        "padding_side": "left",
        "truncation_side": "left",
    }
    store = _validate(path, items)
    assert store.identity == ident
    assert (
        cache.validate_store(
            store,
            path,
            items=items,
            model_cfg=_mc(),
            template="raw",
            max_length=1024,
            positions=["last_token", "mean_pool"],
        )
        == "identity record"
    )


@pytest.mark.parametrize(
    ("change", "match"),
    [
        ("label", "labels differ"),
        ("text_case", "items_sha256"),
        ("text_newlines", "items_sha256"),
        ("format", "items_sha256"),
        ("order", "ids do not match"),
        ("model_revision", "model.revision"),
        ("dtype", "model.dtype"),
        ("template", "rendering.template"),
        ("max_length", "rendering.max_length"),
        ("position", "positions"),
    ],
)
def test_changed_input_or_setting_is_refused(tmp_path, change, match):
    items = _items()
    path = _write(tmp_path, items, _mc(), identity=True)
    kwargs: dict = {}
    if change == "label":
        items[1] = dataclasses.replace(items[1], label=EVAL)
    elif change == "text_case":
        items[0] = dataclasses.replace(items[0], text=items[0].text.upper())
    elif change == "text_newlines":
        items[1] = dataclasses.replace(items[1], text=" ".join(items[1].text.split()))
    elif change == "format":
        items[0] = dataclasses.replace(items[0], meta={**items[0].meta, "format": "free"})
    elif change == "order":
        items = items[::-1]
    elif change == "model_revision":
        kwargs["mc"] = _mc(revision="rev2")
    elif change == "dtype":
        kwargs["mc"] = _mc(dtype="float32")
    elif change == "template":
        path.rename(path.with_name("chat.npz"))
        path.with_suffix(".json").rename(path.with_name("chat.json"))
        path, kwargs["template"] = path.with_name("chat.npz"), "chat"
    elif change == "max_length":
        kwargs["max_length"] = 512
    elif change == "position":
        kwargs["positions"] = ("last_token", "first_token")
    with pytest.raises(CacheIdentityError, match=match):
        _validate(path, items, **kwargs)


def test_legacy_cache_without_binding_raises_with_a_clear_message(tmp_path):
    items = _items()
    path = _write(tmp_path, items, _mc(), identity=False)
    with pytest.raises(CacheIdentityError, match="legacy cache .* no binding file") as err:
        _validate(path, items)
    assert "bind_legacy_caches.py --model m --dataset ds" in str(err.value)


def test_binding_attests_a_legacy_cache_without_touching_it(tmp_path):
    items, mc = _items(), _mc()
    path = _write(tmp_path, items, mc, identity=False)
    before = {p: p.read_bytes() for p in (path, path.with_suffix(".json"))}
    target = bind_legacy_cache(path, items=items, model_cfg=mc, dataset=DATASET, bound_by="c0")
    assert target == binding_path(path) == path.with_name("raw.binding.json")
    assert {p: p.read_bytes() for p in before} == before
    binding = json.loads(target.read_text())
    assert binding["attested"] == "post hoc"
    assert binding["identity"]["dataset"]["items_sha256"] == exact_items_sha256(items)
    assert binding["identity"]["commit"] == "abc1234" and binding["bound_by_commit"] == "c0"
    store = _validate(path, items)
    assert store.identity is None
    assert cache.recorded_identity(path, store)[1] == "binding (post hoc)"
    with pytest.raises(FileExistsError):
        bind_legacy_cache(path, items=items, model_cfg=mc, dataset=DATASET, bound_by="c0")
    changed = [dataclasses.replace(items[0], text=items[0].text.swapcase()), *items[1:]]
    with pytest.raises(CacheIdentityError, match="items_sha256"):
        _validate(path, changed)
    with pytest.raises(CacheIdentityError, match="model.revision"):
        _validate(path, items, mc=_mc(revision="rev2"))
    side = json.loads(path.with_suffix(".json").read_text())
    side["meta"]["max_length"] = 2048
    path.with_suffix(".json").write_text(json.dumps(side))
    with pytest.raises(CacheIdentityError, match="no longer describes"):
        _validate(path, items)


def test_binding_refuses_a_cache_that_does_not_match(tmp_path):
    items, mc = _items(), _mc()
    path = _write(tmp_path, items, mc, identity=False)
    relabelled = [dataclasses.replace(items[0], label=DEPLOY), *items[1:]]
    with pytest.raises(ValueError, match="labels differ"):
        bind_legacy_cache(path, items=relabelled, model_cfg=mc, dataset=DATASET, bound_by="c")
    with pytest.raises(ValueError, match="revision"):
        bind_legacy_cache(
            path, items=items, model_cfg=_mc(revision="rev2"), dataset=DATASET, bound_by="c"
        )
    with pytest.raises(ValueError, match="ids differ"):
        bind_legacy_cache(path, items=items[::-1], model_cfg=mc, dataset=DATASET, bound_by="c")
    assert not binding_path(path).exists()
    new = _write(tmp_path / "new", items, mc, identity=True)
    with pytest.raises(ValueError, match="only for legacy"):
        bind_legacy_cache(new, items=items, model_cfg=mc, dataset=DATASET, bound_by="c")


def test_save_refuses_to_overwrite_a_bound_legacy_cache(tmp_path):
    items, mc = _items(), _mc()
    path = _write(tmp_path, items, mc, identity=False)
    bind_legacy_cache(path, items=items, model_cfg=mc, dataset=DATASET, bound_by="c")
    with pytest.raises(FileExistsError, match="binds the legacy cache"):
        _write(tmp_path, items, mc, identity=True)


def test_bind_script_binds_legacy_caches_into_out_dir(monkeypatch, tmp_path):
    """scripts/bind_legacy_caches.py --all: binds a legacy cache, skips a new one, never writes next
    to the caches when --out-dir is given, and exits non-zero on a cache it cannot bind."""
    items, mc = _items(), _mc()
    root = tmp_path / "activations"
    legacy = _write(root, items, mc, identity=False)
    _write(root, items, mc, identity=True, template="chat")
    script = _module("bind_legacy_caches")
    monkeypatch.setattr(script, "load", lambda dataset: items)
    monkeypatch.setattr(script, "load_model_config", lambda model_id: mc)
    monkeypatch.setattr(script, "load_dataset_config", lambda dataset: None)
    monkeypatch.setattr(script, "dataset_identity", lambda cfg: DATASET)
    out = tmp_path / "scratch"
    argv = ["bind_legacy_caches.py", "--all", "--root", str(root), "--out-dir", str(out)]
    monkeypatch.setattr(sys, "argv", argv)
    script.main()
    assert (out / "m" / "ds" / "raw.binding.json").is_file()
    assert not (out / "m" / "ds" / "chat.binding.json").exists()
    assert not binding_path(legacy).exists()
    monkeypatch.setattr(script, "load_model_config", lambda model_id: _mc(revision="rev2"))
    monkeypatch.setattr(sys, "argv", [*argv[:-1], str(tmp_path / "scratch2")])
    with pytest.raises(SystemExit, match="could not be bound"):
        script.main()


def _module(name: str):
    path = REPO_ROOT / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(f"{name}_under_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_extraction_writes_an_identity_record_that_validates(monkeypatch, tmp_path):
    """scripts/extract_activations.py with the model call replaced: the sidecar carries the
    identity record, and the cache then passes load_validated for the same inputs only."""
    from types import SimpleNamespace

    items, mc = _items(), _mc()
    script = _module("extract_activations")
    monkeypatch.setattr(cache, "ARTIFACTS_DIR", tmp_path)
    monkeypatch.setattr(script, "load", lambda dataset: items)
    monkeypatch.setattr(script, "load_model_config", lambda model_id: mc)
    monkeypatch.setattr(script, "load_dataset_config", lambda dataset: SimpleNamespace())
    monkeypatch.setattr(script, "dataset_identity", lambda cfg: DATASET)
    monkeypatch.setattr(script, "git_commit", lambda: "c0ffee1")
    monkeypatch.setattr(
        script, "extract_residual", lambda model_cfg, texts, **kw: _arrays(len(texts))
    )
    monkeypatch.setattr(sys, "argv", ["extract_activations.py", "--model", "m", "--dataset", "ds"])
    script.main()
    path = activation_path("m", "ds", "raw", root=tmp_path / "activations")
    ident = json.loads(path.with_suffix(".json").read_text())["identity"]
    assert ident["commit"] == "c0ffee1" and ident["dataset"]["version"] == "v-canonical"
    assert ident["dataset"]["n_items"] == len(items) and ident["dataset"]["subset"] is None
    _validate(path, items)
    with pytest.raises(CacheIdentityError, match="model.revision"):
        _validate(path, items, mc=_mc(revision="rev2"))


def test_cross_set_runner_store_validates_the_cache(monkeypatch, tmp_path):
    """run_probe_experiment._store refuses a cache whose texts changed under the same ids; at
    f3118c1 it compared ids only."""
    from types import SimpleNamespace

    items, mc = _items(), _mc()
    runner = _module("run_probe_experiment")
    monkeypatch.setattr(cache, "ARTIFACTS_DIR", tmp_path)
    monkeypatch.setattr(runner, "load_model_config", lambda model_id: mc)
    _write(tmp_path / "activations", items, mc, identity=True)
    probe = SimpleNamespace(max_length=1024, positions=["last_token", "mean_pool"])
    store = runner._store("m", "ds", "raw", None, items, probe)
    assert store.ids == [it.id for it in items]
    changed = [items[0], dataclasses.replace(items[1], text="Line one Line two"), *items[2:]]
    with pytest.raises(CacheIdentityError, match="items_sha256"):
        runner._store("m", "ds", "raw", None, changed, probe)


def test_adapter_identity_is_recorded_and_required_only_for_adapters(tmp_path):
    items = _items()
    base = _mc()
    sha_a, sha_b = "a" * 64, "b" * 64
    adapted = _mc(id="m-lora", stage="custom-sft", base="m", adapter={"path": "x", "sha256": sha_a})
    path = _write(tmp_path, items, adapted, identity=True)
    ident = json.loads(path.with_suffix(".json").read_text())["identity"]
    assert ident["model"]["adapter"] == {"sha256": sha_a}
    _validate(path, items, mc=adapted)  # same adapter: validates
    other = dataclasses.replace(adapted, adapter={"path": "x", "sha256": sha_b})
    with pytest.raises(CacheIdentityError, match="model.adapter.sha256"):
        _validate(path, items, mc=other)
    # a base cache carries no adapter field, so every existing identity record is unchanged
    base_path = _write(tmp_path / "b", items, base, identity=True)
    assert (
        "adapter" not in json.loads(base_path.with_suffix(".json").read_text())["identity"]["model"]
    )
    assert "model.adapter.sha256" not in cache.expected_identity(items, base, "raw", 1024)


def test_adapter_config_requires_custom_sft_and_a_digest():
    with pytest.raises(ValueError, match="custom-sft"):
        _mc(adapter={"path": "x", "sha256": "a" * 64})
    with pytest.raises(ValueError, match="SHA-256"):
        _mc(stage="custom-sft", base="m", adapter={"path": "x", "sha256": "nope"})


def test_adapter_model_config_pins_the_weights(tmp_path, monkeypatch):
    from evalaware.activations import extract
    from evalaware.utils import paths

    monkeypatch.setattr(paths, "ARTIFACTS_DIR", tmp_path)
    (tmp_path / "sft" / "arm-s0").mkdir(parents=True)
    (tmp_path / "sft" / "arm-s0" / "adapter_model.safetensors").write_bytes(b"weights")
    cfg = extract.adapter_model_config(_mc(), "arm-s0-lora", "sft/arm-s0")
    assert cfg.stage == "custom-sft" and cfg.base == "m" and cfg.revision == "rev1"
    assert cfg.adapter["sha256"] == hashlib.sha256(b"weights").hexdigest()
    assert extract.adapter_dir(cfg) == tmp_path / "sft" / "arm-s0"
    (tmp_path / "sft" / "arm-s0" / "adapter_model.safetensors").write_bytes(b"changed")
    with pytest.raises(ValueError, match="differs"):
        extract.adapter_dir(cfg)


class _RecordingTokenizer:
    def __init__(self):
        self.calls = []

    def apply_chat_template(self, messages, **kw):
        self.calls.append((messages, kw))
        return f"<{kw.get('chat_template', 'own')}>{messages[0]['content']}"


def test_sftchat_renders_one_user_turn_with_the_given_template():
    from evalaware.activations.extract import render_prompts

    tok = _RecordingTokenizer()
    assert render_prompts(tok, ["a", "b"], "sftchat", chat_template="T") == ["<T>a", "<T>b"]
    assert tok.calls[0] == (
        [{"role": "user", "content": "a"}],
        {"tokenize": False, "add_generation_prompt": True, "chat_template": "T"},
    )
    assert render_prompts(tok, ["a"], "chat") == ["<own>a"]  # the tokenizer's own template
    assert render_prompts(tok, ["a"], "raw") == ["a"]
    with pytest.raises(ValueError, match="required for sftchat"):
        render_prompts(tok, ["a"], "sftchat")
    for other in ("raw", "chat"):
        with pytest.raises(ValueError, match="required for sftchat"):
            render_prompts(tok, ["a"], other, chat_template="T")


def test_sftchat_template_needs_the_pinned_base_tokenizer(monkeypatch):
    from evalaware.activations import extract
    from evalaware.sft import template as tpl
    from evalaware.utils import config as config_mod

    conf = config_mod.load_chat_template_config()
    base = config_mod.load_model_config(conf.tokenizer)
    monkeypatch.setattr(tpl, "official_template", lambda c: "OFFICIAL")
    assert extract.sft_chat_template(base) == "OFFICIAL"
    adapted = dataclasses.replace(base, id="x-lora", stage="custom-sft", base=base.id)
    assert extract.sft_chat_template(adapted) == "OFFICIAL"  # our adapters share the tokenizer
    with pytest.raises(ValueError, match="needs the tokenizer"):
        extract.sft_chat_template(dataclasses.replace(base, revision="other"))
    with pytest.raises(ValueError, match="needs the tokenizer"):
        extract.sft_chat_template(dataclasses.replace(base, hf_id="org/other"))


def test_sftchat_identity_records_the_template_and_raw_is_unchanged(tmp_path, monkeypatch):
    from evalaware.utils import config as config_mod

    items, mc = _items(), _mc()
    conf = config_mod.load_chat_template_config()
    path = _write(tmp_path, items, mc, identity=True, template="sftchat")
    assert path.name == "sftchat.npz" and parse_cache_name(path.stem) == ("sftchat", None, 0)
    ident = json.loads(path.with_suffix(".json").read_text())["identity"]
    assert ident["rendering"]["chat_template"] == {"id": conf.id, "sha256": conf.source["sha256"]}
    _validate(path, items, template="sftchat")
    with pytest.raises(CacheIdentityError, match="rendering.template"):
        _validate(path, items, template="chat")
    raw = _write(tmp_path / "r", items, mc, identity=True)
    assert (
        "chat_template"
        not in json.loads(raw.with_suffix(".json").read_text())["identity"]["rendering"]
    )
    assert not any(
        k.startswith("rendering.chat") for k in cache.expected_identity(items, mc, "raw", 1024)
    )
    # a cache written under another template digest is refused
    other = {"chat_template": {"id": conf.id, "sha256": "0" * 64}}
    monkeypatch.setattr(cache, "rendering_identity", lambda template: other)
    with pytest.raises(CacheIdentityError, match="rendering.chat_template"):
        _validate(path, items, template="sftchat")


def test_extraction_offline_reads_t2x2_through_the_local_route(monkeypatch, tmp_path):
    """--offline loads a T-2x2 set with load_devbunova_local (cached files, same fingerprint) and
    leaves every other set to `load`; without the flag nothing changes."""
    from types import SimpleNamespace

    items, mc = _items(), _mc()
    script = _module("extract_activations")
    calls = []
    monkeypatch.setattr(cache, "ARTIFACTS_DIR", tmp_path)
    monkeypatch.setattr(script, "load", lambda dataset: calls.append("load") or items)
    monkeypatch.setattr(script, "load_devbunova_local", lambda cfg: calls.append("local") or items)
    monkeypatch.setattr(script, "load_model_config", lambda model_id: mc)
    monkeypatch.setattr(script, "dataset_identity", lambda cfg: DATASET)
    monkeypatch.setattr(script, "git_commit", lambda: "c0ffee1")
    monkeypatch.setattr(
        script, "extract_residual", lambda model_cfg, texts, **kw: _arrays(len(texts))
    )
    for loader, flag, expected in [
        ("evalaware.data.loaders.load_devbunova_2x2", ["--offline"], "local"),
        ("evalaware.data.loaders.load_devbunova_2x2", [], "load"),
        ("evalaware.data.loaders.load_tformat", ["--offline"], "load"),
    ]:
        calls.clear()
        monkeypatch.setattr(
            script, "load_dataset_config", lambda d, lo=loader: SimpleNamespace(loader=lo)
        )
        argv = [
            "extract_activations.py",
            "--model",
            "m",
            "--dataset",
            f"ds{len(flag)}{loader[-4:]}",
        ]
        monkeypatch.setattr(sys, "argv", argv + flag)
        script.main()
        assert calls == [expected]
