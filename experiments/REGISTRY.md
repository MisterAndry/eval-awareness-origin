# Experiment registry

One row per experiment, newest at the bottom. Status: `planned` → `running` → `done` | `abandoned`. Reserve an ID here **before** creating the folder (AGENTS.md §6). Key result is one line with n/seeds/CI once done.

| ID | Stage | Question | Status | Key result | Folder (once created) |
|---|---|---|---|---|---|
| EXP-001-s1-pipeline-smoke-qwen3-1.7b | 1 (smoke) | Does the probe pipeline run end to end on Qwen3-1.7B base vs post-trained with T-2x2, with controls at chance? | done | smoke pass (not evidence): controls 0.42–0.56 in all 58 cells × 2 models; limit 2000, n_test 399, 1 run; TF-IDF 0.953 and probe ≈ 0.99 expose T-2x2 source artifacts | [EXP-001](EXP-001-s1-pipeline-smoke-qwen3-1.7b/) |
| EXP-002-s1-olmo3-7b-stage-ladder | 1 | Replicate Heidari et al.: base already separates, SFT jump, cos(base,SFT) ≈ 0.72, cos(SFT,DPO) ≥ 0.998? | planned | | |
| EXP-003-s1-qwen3-base-vs-post | 1 | Residual eval-awareness for Qwen3 1.7B/4B/8B base vs post-trained; size trend | planned | | |
| EXP-004-s1-qwen25-base-vs-instruct | 1 | Cross-family check on Qwen2.5 0.5B/1.5B/7B | planned | | |
| EXP-005-s1-scale-qwen3-14b | 1 | Anything different at 14B? | planned | | |
| EXP-006-s1-rewild-vs-tulu-pretrained | 1 | Free preview of the source effect: WildChat-SFT vs Tulu-3-SFT models on the same base (prerequisite: add the Tulu-3 sibling's model config) | planned | | |
| EXP-007-s1-blackbox-needham | 1 | Needham's black-box questions on 7–8B post-trained models; probe-minus-behaviour gap | planned | | |
| EXP-008-s1-secondary-sets | 1 | Best models on T-needham and T-sad for comparability with published numbers | planned | | |
| EXP-009-s1-t2x2-artifact-audit | 1 | Does label-blind normalisation remove T-2x2 source artifacts (surface baseline ≤ 0.85), or must the primary quantity become cross-format transfer? | done | branch 3 (neither fix): full set n_test 1 145, 1 run; TF-IDF 0.973 → 0.969 after cleaning; residual +0.023 to +0.028 (CI > 0) base ≈ post; clean transfer at chance; ADR-0005 | [EXP-009](EXP-009-s1-t2x2-artifact-audit/) |
| EXP-010-s1-theldout-validation | 1 | Is T-heldout (version `ea2f816e…`) fit for purpose: zero-shot best surface baseline (trained on T-2x2) ≤ 0.70, semantic (sentence-embedding) baseline reported and < 0.85, controls at chance on Qwen3-1.7B base/post, paraphrase-only surface baseline not ≥ 0.05 below the full set? | done | **branch 4**: n = 2 210 (paraphrase-only 718), 1 extraction per model, seed 0, set `ea2f816e…`. S_full TF-IDF 0.698 [0.675, 0.718] (pass); controls pass; Sem 0.659 (pass); D_para 0.060 ≥ 0.05 (fail). Fit-clean: S_full 0.702 (disagreement). Draft ADR-0007 | [EXP-010](EXP-010-s1-theldout-validation/) |
| EXP-011-s1-theldout-v2-validation | 1 | Is T-heldout v2 (symmetric rewrite direction, native free-form eval sources; ADR-0007) fit for purpose with fit set `devbunova-2x2-clean`: S_full ≤ 0.70 (marginal pass if its CI crosses 0.70), controls at chance, Sem < 0.85, no source whose best-surface lower bound exceeds 0.70? | planned (pre-registered 2026-09-18; set `5de33831…`, 3 114 items, 1 557 per label; not run) | | [EXP-011](EXP-011-s1-theldout-v2-validation/) |
