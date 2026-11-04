"""Single-observation numeric transport remains exact without exposing raw replies."""

import subprocess

import pytest

from evalaware.compute.spark import SparkAccess
from evalaware.sft import coordinator as co
from evalaware.sft.spark_run import poll_once


def _access(text, code=0):
    acc = SparkAccess.__new__(SparkAccess)
    acc._identity_terms_loaded = True
    acc._prologue = ""
    acc._alias = True
    acc._terms = ["1234", "private-host"]
    calls = []

    def raw(script, timeout):
        calls.append(script)
        return subprocess.CompletedProcess([], code, text, "private-host")

    acc._raw = raw
    return acc, calls


def _reply():
    return (
        "present 1\nwrapper 2\nfinalising none\nexit none\nup 1\nnow 1700012345\n"
        "samples 20\nlast_sample 1700012340\nmin_mem 40123456789\n"
        "oom_now 0\noom_start 0\noom_end \n"
    )


def test_actual_transport_parses_exactly_once_before_redacting_only_log_text():
    acc, calls = _access(_reply())
    parsed, display = poll_once(acc, "work/runs/x", "evalaware-train-x")
    assert len(calls) == 1
    assert parsed["last_sample"] == 1700012340
    assert parsed["min_mem"] == 40123456789
    assert "1234" not in display and "<redacted>" in display
    action, _ = co.poll_decision(parsed, launched_epoch=1700010000)
    assert action == "wait"


@pytest.mark.parametrize(
    "change",
    [
        ("min_mem 40123456789", "min_mem 1234"),
        ("oom_now 0", "oom_now 1"),
        ("last_sample 1700012340", "last_sample 1234"),
        ("up 1", "up none"),
    ],
)
def test_adverse_or_unknown_reply_is_never_replaced_by_a_later_read(change):
    acc, calls = _access(_reply().replace(*change))
    parsed, _ = poll_once(acc, "work/runs/x", "evalaware-train-x")
    action, _ = co.poll_decision(parsed, launched_epoch=1700010000)
    assert action != "wait" and len(calls) == 1


@pytest.mark.parametrize(
    "text",
    [
        _reply() + "private-host 5\n",
        _reply() + "up 0\n",
        _reply().replace("up 1", "up private-host"),
        _reply().replace("up 1", "up NaN"),
        _reply().replace("up 1", "up 1e400"),
        _reply() * 100,
        _reply().replace("up 1\n", ""),
    ],
)
def test_invalid_protocol_fails_without_raw_content_in_error(text):
    acc, calls = _access(text)
    with pytest.raises(ValueError) as error:
        poll_once(acc, "work/runs/x", "evalaware-train-x")
    assert str(error.value) == "invalid numeric poll reply; raw stdout withheld"
    assert len(calls) == 1


def test_failed_command_does_not_print_raw_stdout_or_stderr():
    acc, calls = _access("private-host secret payload", code=1)
    with pytest.raises(RuntimeError) as error:
        poll_once(acc, "work/runs/x", "evalaware-train-x")
    assert "private-host" not in str(error.value)
    assert "secret payload" not in str(error.value) and len(calls) == 1
