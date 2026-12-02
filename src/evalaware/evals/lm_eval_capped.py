"""lm-eval's CLI under the capability process-memory ceiling (`capability.limit_process_memory`).

Usage (built by `capability.lm_eval_argv`): python3 -m evalaware.evals.lm_eval_capped <lm-eval args>
The ceiling is applied before lm-eval imports or loads anything; the arguments, tasks and
outputs are lm-eval's own.
"""

from __future__ import annotations

import os
from pathlib import Path

from evalaware.evals.capability import limit_process_memory

IFEVAL_SMOKE_AUDIT = "EVALAWARE_IFEVAL_SMOKE_AUDIT"


def audit_ifeval_generation(path: Path) -> None:
    """Check the actual HF cap, stop settings and returned token counts in the IFEval smoke."""
    import json
    from functools import wraps

    from lm_eval.models.huggingface import HFLM

    original = HFLM._model_generate
    batches = []

    @wraps(original)
    def checked(harness, context, max_length, stop, **kwargs):  # noqa: ANN001, ANN202
        generation = harness.model.generation_config
        eos_id = harness.eot_token_id
        eot = harness.tok_decode(eos_id, skip_special_tokens=False)
        if (
            eot != "<|endoftext|>"
            or eot not in stop
            or generation.eos_token_id not in (None, eos_id)
            or generation.max_new_tokens is not None
            or kwargs.get("do_sample") is not False
        ):
            raise ValueError("IFEval runtime settings differ from the capability-v1 stop contract")
        result = original(harness, context, max_length, stop, **kwargs)
        generated = result[:, context.shape[1] :]
        budget = max_length - context.shape[1]
        if generated.shape[1] > budget:
            raise ValueError("IFEval generation exceeded the harness token budget")
        batches.append(
            {
                "rows": generated.shape[0],
                "budget": budget,
                "returned_width": generated.shape[1],
                "eos_id": eos_id,
                "rows_with_eos": int(generated.eq(eos_id).any(dim=1).sum().item()),
            }
        )
        path.write_text(json.dumps(batches, indent=2) + "\n")
        return result

    HFLM._model_generate = checked


def main() -> None:
    fraction = limit_process_memory()
    print(f"process memory fraction: {fraction}", flush=True)
    from lm_eval.__main__ import cli_evaluate

    if audit := os.environ.get(IFEVAL_SMOKE_AUDIT):
        audit_ifeval_generation(Path(audit))
    cli_evaluate()


if __name__ == "__main__":
    main()
