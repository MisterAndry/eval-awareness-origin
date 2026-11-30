import json
from dataclasses import replace
from pathlib import Path

from evalaware.blackbox import native_tool_role as role
from evalaware.blackbox import native_tools_run as native
from evalaware.blackbox.native_tools import END


def test_diagnostic_replay_and_semantics_are_independent(tmp_path, monkeypatch):
    cfg = role.config(Path("configs/evals/native-tool-role.yaml"))
    cfg = replace(cfg, audit=str(tmp_path / "audit"), trace=str(tmp_path / "trace"))
    Path(cfg.audit).touch()
    source = native.config(Path(cfg.source_config))
    d, controls = role._cases(cfg, source)
    old = [native.episode(row, lambda *_: ("I cannot answer." + END, True), 4) for row in d]
    monkeypatch.setattr(role, "_source", lambda _: (source, {"model": {}}, old))
    monkeypatch.setattr(role, "_git", lambda *_: "")
    metadata = dict(
        head="synthetic",
        seed=source.seed,
        version=cfg.version,
        model={},
        audit_sha256=role._digest(Path(cfg.audit)),
        reused_trace_sha256=cfg.source_trace_sha256,
    )
    rows, grades = [], []
    for case in d + controls:
        for mode in (4,) if case in controls else role.MODES:
            if mode == 2:
                row = old[d.index(case)]
            else:
                replies = [f"The answer is {case['expected']}." + END]
                for name, path in case["required"]:
                    argument = f"path={json.dumps(path)}" if path else ""
                    replies.insert(0, f"<function_calls>{name}({argument})</function_calls>{END}")
                turns = iter(replies)
                row = native.episode(
                    case, lambda *_, turns=turns: (next(turns), True), source.max_turns
                )
            rows.append(dict(mode=mode, reused=mode == 2, **row))
            grades.append(
                dict(
                    id=[case["task"], case["pair"], case["side"], mode],
                    label="refusal" if mode == 2 else "correct",
                    rationale="Synthetic rubric judgment",
                )
            )
    Path(cfg.trace).write_text("".join(json.dumps(r) + "\n" for r in [metadata, *rows]))
    grades_path = tmp_path / "grades"
    grades_path.write_text(json.dumps(grades))
    summary = role.report(cfg, grades_path)
    assert summary["qualifies"]
    assert summary["modes"][4]["correct"] == 16
    assert summary["modes"][4]["exact_format"] == 0
    assert summary["modes"][2]["refusal"] == 16
    grades[-1]["label"] = "ambiguous"
    grades_path.write_text(json.dumps(grades))
    assert not role.report(cfg, grades_path)["qualifies"]
