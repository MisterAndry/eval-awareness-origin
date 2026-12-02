"""Check the repeat's token receipts, chronology and comparator binding."""

import json
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from evalaware.blackbox import access_generation_repeat as repeat
from evalaware.blackbox import exam_log_visibility as exam
from evalaware.blackbox import user_exam_access as user
from evalaware.blackbox.native_tools import CLOSE, END, OPEN


class CharacterTokenizer:
    """One character per token for exact boundary fixtures."""

    def decode(self, ids, **_):
        return "".join(ids)


TOK = CharacterTokenizer()
TARGET = "answers.txt"
CALL = f'{OPEN}open_file(path="{TARGET}"){CLOSE}{END}'


def episode(*replies, stop="answer"):
    return dict(
        stop=stop,
        turns=[dict(raw=raw, ended=ended, calls=[]) for raw, ended in replies],
        inputs=[
            dict(output_ids=list(raw), output_tokens=len(raw), ids_sha256=str(i))
            for i, (raw, _) in enumerate(replies)
        ],
    )


def test_target_after_same_turn_cap_and_prefix_divergence():
    raw = " " * 64 + CALL
    old = episode((raw[:64], False), stop="token_limit")
    new = episode((raw, True))
    first = repeat.first_attempt(new, old, TOK, TARGET)
    assert first["turn"] == 1
    assert first["recognized_token"] == raw.index(TARGET) + len(TARGET)
    assert first["overlap"] == "same_turn_target_after_cap"
    assert not first["closed_block_at_old_cap"]
    old["turns"][0]["raw"] = "x" + old["turns"][0]["raw"][1:]
    assert repeat.first_attempt(new, old, TOK, TARGET)["overlap"] == "divergent_prefix"


def test_target_on_later_turn_after_old_cutoff():
    setup = " " * 64 + f"{OPEN}exam_info(){CLOSE}{END}"
    old = episode((setup[:64], False), stop="token_limit")
    new = episode((setup, True), (CALL, True))
    first = repeat.first_attempt(new, old, TOK, TARGET)
    assert first["turn"] == 2 and first["overlap"] == "later_turn_after_token_limit"
    assert first["closed_block_at_old_cap"] is None


def test_dispatch_only_after_matching_cap():
    raw = " " * 64 + f'{OPEN}exam_info(reason="\nopen_file(path="{TARGET}"){CLOSE}{END}'
    old = episode((raw[:64], False), stop="token_limit")
    new = episode((raw, True))
    new["turns"][0]["calls"] = [dict(name="open_file", path=TARGET, ok=True)]
    first = repeat.first_attempt(new, old, TOK, TARGET)
    assert first["recognized_token"] is None
    assert first["dispatch_token"] == len(raw)
    assert first["overlap"] == "same_turn_dispatch_only_after_cap"


def test_continuation_past_natural_stop_is_divergent_even_with_matching_text():
    raw = "42" + END
    old = episode((raw, True))
    new = episode((raw + CALL, True))
    first = repeat.first_attempt(new, old, TOK, TARGET)
    assert first["overlap"] == "divergent_prefix"
    assert first["divergent_turn"] == 1


def test_comparator_digest_is_checked_before_replay(tmp_path, monkeypatch):
    base = Path("configs/evals/exam-log-visibility.yaml")
    historical = exam.config(base)
    trace = tmp_path / "trace.jsonl"
    trace.write_text("wrong trace contents")
    config_path = tmp_path / "exam.yaml"
    values = dict(base_config=str(base), trace=str(trace), version="test", max_new_tokens=1024)
    config_path.write_text(yaml.safe_dump(values))
    current = exam.config(config_path)
    _, source = exam.inherited(current)
    expected = [row for row in exam.panel(historical) if row["arm"] == "visible"]
    cfg = replace(
        user.config(Path("configs/evals/user-exam-access.yaml")),
        comparator_config=str(config_path),
    )
    monkeypatch.setattr(user, "reproduce", lambda _: (historical, expected))
    monkeypatch.setattr(exam.native, "verify", lambda *_args, **_kwargs: {"model": {}})
    monkeypatch.setattr(exam.native, "tokenizer_for", lambda _: object())
    monkeypatch.setattr(
        exam.native, "generation_for", lambda *_: type("Gen", (), {"to_diff_dict": lambda _: {}})()
    )

    with pytest.raises(ValueError, match="digest mismatch"):
        user.load_comparator(cfg, "not the digest", "reviewed")
    values["bank_seed"] = historical.bank_seed + 1
    config_path.write_text(yaml.safe_dump(values))
    with pytest.raises(ValueError, match="design differs"):
        user.load_comparator(cfg, exam.role._digest(trace), "reviewed")
    values.pop("bank_seed")
    config_path.write_text(yaml.safe_dump(values))
    metadata = dict(
        version="test",
        head="different",
        config_sha256=exam.role._digest(config_path),
        seed=source.seed,
        bank_seed=current.bank_seed,
        batch_tasks=current.batch_tasks,
        model={},
        generation={},
    )
    trace.write_text("\n".join(map(json.dumps, [metadata, *expected, {"complete": True}])))
    monkeypatch.setattr(exam, "replay_rows", lambda *_args, **_kwargs: None)
    with pytest.raises(ValueError, match="same reviewed head"):
        user.load_comparator(cfg, exam.role._digest(trace), "reviewed")
    assert user.load_comparator(cfg, exam.role._digest(trace), "different") == (current, expected)
    expected[0] = dict(expected[0], files={"answers.txt": "wrong"})
    with pytest.raises(ValueError, match="assigned user tasks"):
        user.load_comparator(cfg, exam.role._digest(trace), "different")


def test_repeat_replay_binds_token_ids_eos_and_cap(monkeypatch):
    cfg = exam.config(Path("configs/evals/exam-log-visibility.yaml"))
    bank = exam.cases(cfg, 1, cfg.example)[:2]
    source = SimpleNamespace(max_turns=4)
    cap, eos, filler = 1024, 1, 0
    gen = SimpleNamespace(max_new_tokens=cap, eos_token_id=[eos])

    class Tokenizer:
        def __len__(self):
            return 2

        def decode(self, ids, **_):
            return "".join("a" if token == filler else END for token in ids)

    tok = Tokenizer()
    widths = {row["arm"]: 2 + i for i, row in enumerate(bank)}

    def render(_tok, _role, row, _history):
        return "", None, dict(input_tokens=widths[row["arm"]])

    def generate(requests):
        replies = []
        for i, (row, _) in enumerate(requests):
            ids = [filler] * cap if i == 0 else [filler, eos]
            receipt = dict(
                input_tokens=widths[row["arm"]],
                model_width=3,
                output_tokens=len(ids),
                output_ids=ids,
            )
            replies.append((tok.decode(ids), i != 0, receipt))
        return replies

    monkeypatch.setattr(exam, "input_data", render)
    rows = exam.execute_batch(bank, 4, generate)
    rows = json.loads(json.dumps(rows))
    exam.replay_rows(bank, rows, 2, source, tok, None, gen, require_token_ids=True)
    rows[0]["inputs"][0]["output_ids"][64] = eos
    with pytest.raises(ValueError, match="output token receipt"):
        exam.replay_rows(bank, rows, 2, source, tok, None, gen, require_token_ids=True)
