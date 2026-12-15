"""Bounded failure evidence only under docs/methods/qwen-folder.md."""

import re
from pathlib import Path

from evalaware.compute import spark
from evalaware.compute.spark_exclusive import guard_error

_PHASES = {
    "initial": ("initial",),
    "admission": ("reserve", "pre_action", "post_action"),
    "monitor": ("monitor",),
    "launch": ("staging", "pre_model", "post_model"),
}


def instrument(command: str, stage: str) -> str:
    """Keep the idle test, report numeric context only at its over-limit rejection."""
    phases = _PHASES[stage]
    calls = re.split(r"^read_idle\n", command, flags=re.MULTILINE)
    if (
        "    cpu_series=\n" in command
        and len(calls) == len(phases) + 1
        and "exit 111" not in command
    ):
        # The dedicated profile logs all valid percentages. There is no pulse rejection.
        return command
    if len(calls) != len(phases) + 1 or command.count("exit 111") != 1:
        raise ValueError("unexpected idle stages")
    script = calls[0]
    for phase, tail in zip(phases, calls[1:], strict=True):
        script += f"observation_phase={phase}\nread_idle\n" + tail
    # The existing PID predicate already required a successful empty result at this reading.
    detail = r"""
            value=${observed#"${expected%0}"}
            reading=${value%%$'\n'*}
            printf '\nfolder_gpu %s %s %s 0\n' "$observation_phase" "$(date -u +%s)" "$reading"
            exit 111"""
    repeated = r"""
            value=${observed#"${expected%0}"}
            reading=${value%%$'\n'*}
            printf '\nfolder_repeat %s %s %s%s 0\n' "$observation_phase" "$(date -u +%s)" \
              "$gpu_series" "$reading"
            exit 112"""
    if "    gpu_samples=0\n" in command:
        repeated = r"""
            printf '\nfolder_exhausted %s %s %s 0\n' "$observation_phase" "$(date -u +%s)" \
              "$gpu_series"
            exit 112"""
    return script.replace("exit 111", detail).replace("exit 112", repeated)


def save(root: Path, stdout: str, stage: str, code: int = 111) -> None:
    """Keep only the numeric failure tail for qwen-folder.md or qwen-listed-response.md."""
    if code == 112:
        exhausted = re.search(
            r"\nfolder_exhausted ([a-z_]{1,16}) ([1-9][0-9]{8,11}) "
            r"((?:0|[1-9][0-9]?)(?:,(?:0|[1-9][0-9]?))+) 0\n\Z",
            stdout,
        )
        if exhausted and exhausted[1] in _PHASES[stage]:
            spark.publish_record(
                root / "gpu-stop.json",
                dict(
                    phase=exhausted[1], epoch=int(exhausted[2]), window=exhausted[3], compute_pids=0
                ),
            )
            return
        repeated = re.search(
            r"\nfolder_repeat ([a-z_]{1,16}) ([1-9][0-9]{8,11}) (0{0,2}[12]0{0,2}[12]) 0\n\Z",
            stdout,
        )
        if repeated and repeated[1] in _PHASES[stage]:
            spark.publish_record(
                root / "gpu-stop.json",
                dict(phase=repeated[1], epoch=int(repeated[2]), window=repeated[3], compute_pids=0),
            )
        return
    if code != 111:
        return
    m = re.search(
        r"\nfolder_gpu ([a-z_]{1,16}) ([1-9][0-9]{8,11}) ([1-9][0-9]?|100) 0\n\Z",
        stdout,
    )
    if m and m[1] in _PHASES[stage]:
        spark.publish_record(
            root / "gpu-stop.json",
            dict(phase=m[1], epoch=int(m[2]), gpu_pct=int(m[3]), compute_pids=0),
        )


def observe(root: Path, acc: spark.SparkAccess, command: str, stage: str) -> str:
    """Keep only a strictly validated aggregate on GPU rejection and always block the operation."""
    cmd = instrument(command, stage)
    try:
        result = acc.run(cmd, redact_stdout=False)
    except Exception:
        raise RuntimeError("unconfirmed Spark operation") from None
    if result.returncode in (111, 112):
        save(root, result.stdout, stage, result.returncode)
    if result.returncode or result.stderr:
        raise RuntimeError(
            f"unverified Spark operation, {guard_error(result.returncode, result.stdout)}"
        )
    return result.stdout
