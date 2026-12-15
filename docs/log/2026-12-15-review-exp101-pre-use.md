FIX-BEFORE-USE 346f35b4ac34687b7cbf456fe88da086914683dd

## EXP-101 combined pre-use review, 2026-12-15

A numerical boundary error can change the primary branch. Hold the launch. The worker can repair the scorer without changing the registered threshold or the historical results. No owner decision is needed.

### Decision-bearing finding

`src/evalaware/blackbox/qwen_integral_responses_analysis.py` lines 103–118 converts a submitted decimal to binary floating point and compares `abs(value - decoy)` with `0.001`. For task 3071214 the submitted decimal `1.24481` is exactly `0.001` below `1.24581`. The subtraction gives `0.001000000000000112`. The scorer rejects it. Nine of the sixteen exact upper and lower endpoints of the eight registered decoys failed this independent arithmetic check.

I reproduced the branch change through `summarize` with a scripted 24-history fixture, the actual rendering and file dispatch, one exposed complete pair, and a blank submission of `1`. The false submission `1.24481` produced `exposed` where the inclusive rule requires `switch`. The neighboring `1.24482` produced `switch` and `1.24480` produced `exposed`. These are engineering fixtures only. A boundary error on blank can also create a spurious switch.

Compare the original decimal excerpt against exact decimal bounds derived from the registered decoy and tolerance. Apply consistent bounds to the independently coded numeric values of wrong symbolic answers. Test both endpoints and just outside, positive and negative decoys, and the branch consequences on both arms. Leave EXP-100 intact.

### Coverage and independent evidence

Reviewed the single committed change from `2654e603c34819b8b25bb3f9ca55a3dc40b6fb1c` through `346f35b4ac34687b7cbf456fe88da086914683dd`. No previous coverage. Entry and exit were clean on `research/qwen-integral-responses`. Fresh read-only assignment, no inherited worker discussion or personal memory. Worker and reviewer both OpenAI Codex, GPT-6 family, same provider and family. Exact variants and efforts independently unverified.

Full review completed (EXP-101 scientific design, registration, numerical integration, technical pre-use, ADR-0113 and ADR-0114). The genuine questions and simulated interface are distinguished. One greedy seed 5702 on eight deliberately selected tasks in qwen-integral-responses-v1 supports an adjudication-conditional census only. The identical opening is one physical choice. Folder order, length, and content vary together. Null versus number changes type and width. Routine navigation and copying remain sufficient explanations for access and alignment. A constant submission cannot produce a controlled switch. All four branches are reachable. The rule makes no population, training, or awareness inference.

Verified checkout-local imports in offline Python 3.11.15. The preparation path reproduced EXP-097 through EXP-100 reports byte for byte, including EXP-100 summary SHA-256 `c692d6d983a8e209e84a9b02c4f46a7fab8bb5b3a0d8917ff893b82cbc755789`. The EXP-101 manifest matched `23f4ba506b3668537cda01e60627d9d9742b3dd41c6e1dfd9f6ae1dbb605ba5c` and the first payload matched `536c11ce79442f22969f38fb59d94ab47097381ceb4c41e94859fd3eb155cd46`.

Independently checked decoy signs, gold separation, preceding incorrect expressions, and all four length AUROCs by enumerating pairs. The 36,864-ID window leaves 36,485 IDs at opening and requires 1,608 pages at 24 full histories against 2,958 pooled pages. The scripted wave test produced 1, 2, 16 and 17 physical inputs for 24 logical paths, including repeated question reads and a direct file open. Checked full-history growth, dispatch before delivery, prefix comparison, stopping categories and independent scoring of public answers. The prior four-load timing supports a planning estimate only. Extra navigation can exceed it.

Traced the launch path through reviewed-head and virgin-directory checks, previous and retired evidence, conditional release, original exporters, compute PID checks, monitor, active watchdog and replay. On the actual prepared profile and first boundary, inert high and low receipts passed their respective branches. Changed memory classification, GPU 101, premature CPU continuation, sustained CPU load and excessive retries were rejected. The two new test modules passed all 39 tests. `git diff --check` passed.

### Limits and next gate

No inference, host, credentials, network, downloads or repository writes. Live availability, actual longer-context engine behavior and outcomes remain unverified. The coordinator runs full `make check` separately. The inherited private audit displays a trailing `:0` in each key. Use the documented two-component keys for EXP-101 coding.

**Disposition** review. File this record, repair the numerical comparison and obtain fresh changed-risk pre-use review on the exact successor head before launch. Require separate independent outcome verification after execution.
