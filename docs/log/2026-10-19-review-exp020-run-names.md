## Who

Codex (OpenAI GPT-6 family), high-effort review; fresh, independent and cross-family relative to the author, Claude Code Opus 5.5.

## Gate

Targeted review under AGENTS.md §5 before restarting EXP-020’s coordinator in B-2026-10-14, including the required audit of other launch-time preconditions after the second escaped planning defect.

## Coverage

Reviewed `b2d4a4814dba7c49293643b9ab69687b53ce2334..4e9aea36ebeafb4c43e87e17a9248b2f4ef4b797`: one commit, `4e9aea3`, changing six files.

Read all changed files; the required batch-log entries and EXP-020 README; coordinator, Spark runner, trainer and capability entry points; Stage 2 naming/admission code; relevant path/configuration helpers, tests, research-plan sections and ADR-0021/0024/0025; EXP-019’s ledger and receipts; EXP-020/021 receipts; declared versions; local input manifests, accounting and stopped ledger.

Executed:

- The prescribed offline import check: `evalaware.__file__` resolves inside REPO.
- The prescribed pytest invocation for `test_sft_coordinator.py`, `test_sft_spark_run.py` and `test_stage2.py`: **162 passed**.
- Scratch-only checks using the real coordinator/runner functions with fake Spark access, plus read-only digest and record checks.
- Git range, ancestry, cleanliness and whitespace checks.

REPO remained clean. All generated files are under SCRATCH.

## Verification

- **Names and arguments:** reproduced all **76 distinct names**: 10 training variants and 22 variants for each capability measure, covering both training attempts and both capability attempts. Every coordinator expectation matched the real runner’s argument parsing and naming. Empty `--tag ""` worked for adapter capability attempts.
- **Receipts and admission:** fake launches produced **152 distinct S3 receipts/manifests**; reusing each receipt name was refused. All 10 synthetic training records passed `admit_plan_job`; all 66 synthetic capability manifests passed `admit_run`. Training/evaluation version separation and complete-sample admission checks passed the repository tests.
- **Runner handoff:** all 66 capability variants passed `capability_runs`; **1,122 wrong-slot mappings** were refused. Four complete retry combinations produced **92 correct, idempotent links**, with correct retry reasons. Polling and fetch paths consistently use the recorded attempt name (`scripts/coordinate_exp019.py:138`, `:273`; `src/evalaware/sft/coordinator.py:615`).
- **EXP-019:** all **36 naming combinations** matched the parent implementation. Its default plan and admission dispatch remain unchanged.
- **Collisions:** no generated name matched EXP-019’s 12 ledger runs, its parity run, EXP-021’s six smoke attempt names, or EXP-020’s existing receipt identifiers. Environment/image-build records introduce no conflicting name. No two generated variants collide.
- **Collision regression:** the new test passed again with all generated EXP-020 receipt names added to a scratch fixture. It remains valid as EXP-020 writes receipts because its historical collision set includes only the specifically preserved refused EXP-020 name (`tests/test_sft_coordinator.py:923`).
- **Versions and inputs:** both declarations name ancestor `447cb70221fc6776a64fea95a0c41f5b83800227`; the evaluation contract and lock digest pass. Since that version, source changes are confined to the local coordinator. `wild_free` is **73,197,827 bytes**, SHA-256 `5fcfda9d…`; held-out NLL is **2,204,697 bytes**, SHA-256 `83863575…`. Both match their pins. The A1 digest matches both arms configurations. All **175 capability files** are present locally; dataset digests verify. Each training seed’s accounting declares **244 steps**.
- **Launch prerequisites:** training and NLL select trainer image `e12229e8…`; MMLU/IFEval select eval image `f6a278f5…`. NLL retains its 24 GiB ceiling; MMLU/IFEval use 44 GiB. S3 requires 40/40/56/56 GiB respectively, with the recorded process and disk guards. Staging records cover the declared code, strengthened arm, template and restored capability inputs.
- **Fetch and restart:** four fake fetch cases preserve attempt names, include recorded training outputs and lm-eval samples, and defer checkpoints until after the chain. No canonical local input path is occupied; no retry record exists. The actual stopped ledger contains exactly one refused attempt, with no pending termination or flush. In scratch, `init` refused an existing ledger; preserving it under the stated archive name allowed initialization of **23 empty jobs at 0.75 environment hours**.
- **Records and boundaries:** the flush receipt confirms 27.49 → 67.14 GiB, unchanged process/container counts, HTTP 200 and no problems. The refusal receipt and stopped ledger support the 12:50Z account. STATUS, TODO and the 13:40Z handoff correctly leave restart pending review. The logged naming/fetch deviation adequately supplements the frozen README; post-chain fetches must use each admitted attempt’s actual name, including `retry1` where applicable. No recipe, threshold, metric, C, scientific rule, training/evaluation input or executed Spark code changes in this range.

## Findings

**None. No material defect remains within the reviewed scope.** No required fix was identified.

## Limits

No network, SSH, machine command, model-weight loading or model service was used. No `.env` file or WildChat content was inspected; WildChat files were checked through byte counts and digests.

Current remote staging, image availability and resource state remain supported by the recorded evidence rather than a fresh machine inspection. Synthetic execution establishes orchestration and admission compatibility; it does not establish training or evaluation success. Mac power, connectivity, permissions and runtime resource guards remain operational prerequisites.

## Outcome

The fix resolves the recorded collision and preserves canonical runner inputs and scientific boundaries. The documented archive-and-initialize restart can proceed after this review is recorded.

**Disposition: pass for `4e9aea36ebeafb4c43e87e17a9248b2f4ef4b797`**
Full review: not due (targeted orchestration repair and launch-precondition audit; no changed scientific gate, endpoint or cross-experiment contradiction)
