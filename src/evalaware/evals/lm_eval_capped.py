"""lm-eval's CLI under the capability process-memory ceiling (`capability.limit_process_memory`).

Usage (built by `capability.lm_eval_argv`): python3 -m evalaware.evals.lm_eval_capped <lm-eval args>
The ceiling is applied before lm-eval imports or loads anything; the arguments, tasks and
outputs are lm-eval's own.
"""

from __future__ import annotations

from evalaware.evals.capability import limit_process_memory


def main() -> None:
    fraction = limit_process_memory()
    print(f"process memory fraction: {fraction}", flush=True)
    from lm_eval.__main__ import cli_evaluate

    cli_evaluate()


if __name__ == "__main__":
    main()
