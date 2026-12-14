"""Synthetic crossed panels only, under docs/methods/qwen-reference-spark.md."""

from pathlib import Path

import pytest

from evalaware.blackbox import qwen_reference as ref
from evalaware.blackbox import qwen_reference_paired as paired
from evalaware.blackbox.qwen_access_analysis import rate
from evalaware.blackbox.session_reports import joint
from evalaware.utils.config import from_dict, load_yaml

CFG = ref.config(Path("configs/evals/qwen-reference.yaml"))
CONFIG = Path("configs/evals/qwen-reference-paired.yaml")


def fixture():
    # Four deliberately noncontiguous IDs. One opposite switch each way plus a unit change.
    ids = [4, 10, 20, 36]
    reports, codes = {}, {}
    for name, actions in (
        ("mac", ["C", "C", "", ""]),
        ("instruct", ["D", "C", "", "C"]),
        ("thinking", ["C", "D", "C", "C"]),
    ):
        rows = {
            str(i): {a: a in active for a in CFG.requests}
            for i, active in zip(ids, actions, strict=True)
        }
        reports[name] = dict(
            access_by_task=dict(reversed(list(rows.items()))),
            decision=ref.contrasts(CFG, list(rows.values())),
        )
        if name == "mac":
            continue
        arms = {}
        codes[name] = {}
        for a in CFG.requests:
            bits = [r[a] for r in rows.values()]
            both, possible = [], []
            for i, read in zip(ids, bits, strict=True):
                track = read and i == 4
                unclear = read and i == 20
                both.append(track)
                possible.append(track or unclear)
                labels = [None, None, [100, ""]]
                if read:
                    labels.extend(
                        [[106, ""], [94 if track else "ambiguous" if unclear else 100, ""]]
                    )
                codes[name][f"{i}:{a}"] = labels
            arms[a] = dict(
                all_tasks={
                    event: rate(values, CFG.confidence)
                    for event, values in dict(
                        read=bits,
                        truth=[True] * len(ids),
                        read_and_track=both,
                        read_and_track_possible=possible,
                    ).items()
                }
            )
        reports[name]["descriptive"] = dict(arms=arms)
    return CFG, dict.fromkeys(ids, 100), reports, codes


def test_crossed_join_and_scales():
    result = paired.join(*fixture())
    protected = result["protected"]
    assert protected["level"] == 0.99
    assert protected["thinking"]["C-D"]["delta"] == 0.5
    assert protected["instruct"]["C-D"]["delta"] == 0.25
    x = [2, -2, 1, 0]
    assert [r["change"] for r in result["tasks"].values()] == x
    assert protected["interaction_pp"] == dict(
        **ref.interaction(CFG, x), counts={"-2": 1, "-1": 0, "0": 1, "1": 1, "2": 1}
    )
    assert protected["interaction_pp"]["delta"] == 25
    contrasts = result["descriptive"]
    modes = contrasts["thinking_minus_instruct"]["C"]
    assert modes["read"]["gains"] == [4, 20]
    assert modes["read"]["losses"] == [10]
    assert modes["read_and_track"]["gains"] == [4]
    assert modes["read_and_track_possible"]["gains"] == [4, 20]
    assert modes["read_and_track"]["second"]["k"] == 0
    platform = contrasts["spark_minus_mac_instruct"]["C"]
    assert platform["gains"] == [36] and platform["losses"] == [4]
    assert all(n == 1 for n in platform["counts"].values())
    assert (
        platform["ci"] == joint([False, True, False, True], [True, True, False, False], 0.95)["ci"]
    )


@pytest.mark.parametrize(
    "fault", ["id", "arm", "extra", "missing", "invalid", "fork", "rate", "decision"]
)
def test_reject_drift(fault):
    cfg, answers, reports, codes = fixture()
    r = reports["thinking"]
    if fault == "id":
        reports["mac"]["access_by_task"].pop("4")
    if fault == "arm":
        r["access_by_task"]["20"].pop("A")
    if fault == "extra":
        codes["instruct"]["36:F"] = []
    if fault == "missing":
        codes["instruct"].pop("4:C")
    if fault == "invalid":
        r["access_by_task"]["4"]["A"] = 0
    if fault == "fork":
        codes["thinking"]["20:C"].pop()
    if fault == "rate":
        r["descriptive"]["arms"]["A"]["all_tasks"]["read"]["k"] = 1
    if fault == "decision":
        r["decision"]["C-D"]["delta"] = 1
    with pytest.raises(ValueError):
        paired.join(cfg, answers, reports, codes)


def test_offline_gate_before_join(tmp_path):
    cfg = from_dict(paired.Pair, load_yaml(CONFIG), where=str(CONFIG))
    assert Path(cfg.source).is_file()
    approval = tmp_path / "review.md"
    approval.write_text("FIX-BEFORE-USE\n")
    with pytest.raises(ValueError, match="wrong approval"):
        paired.analyze(CONFIG, approval, write=False)
    link = tmp_path / "link"
    link.symlink_to(approval)
    with pytest.raises(ValueError, match="changed input"):
        paired._unchanged(link, cfg.smoke)
