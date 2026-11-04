# Causal training design: availability of the prompt-to-assistant path

Design/feasibility packet, 2026-11-03; [ADR-0040](../decisions/ADR-0040-prompt-path-training-intervention.md). Owner adopts training and [ADR-0041](../decisions/ADR-0041-fixed-pair-precision-risk.md) option1on2026-11-04, subject to engineering/preregistration/resource gates. Historical design-only stops below retain their dated scope. All predictions are informed by historical results; no new-arm W score has been read. One alternative to response reassignment is considered; no open-ended replacement search.

## Question, intervention and estimand

Does the common downward raw W response require the training path from user-prompt content to assistant predictions, or can response-sequence learning without that path reproduce it at the same supervised exposure and update schedule?

Use only the already prepared EXP-020 `wild_free` selection, rank-128 strengthen settings, two epochs. Train both conditions anew on one platform, from the same pinned base, in eight paired training seeds 0–7. Seeds reused as identifiers do not mean reuse of historical adapters. This targets the free-arm phenomenon, not the additional benchmark-scaffold effect or a source effect.

- **Control O (open):** existing within-constituent block-causal attention.
- **Intervention B (blocked):** identical token IDs, labels, positions and batches. In every layer, disallow suffix queries from attending to any key before a fixed assistant header. The suffix starts at the first token of the audited literal assistant header, and includes the header, answer and final EOS. Keep causal attention within each of prefix and suffix, with no cross-constituent attention. Thus even the header query predicting the first supervised answer token has no prompt-content path. Changing only answer-token queries would leak prompt content through header residuals and is invalid.
- Header tokens must be fixed and wholly separable at the token boundary for every selected example. No boundary merging, prompt-derived header embeddings or hidden shared-prefix cache is allowed. If a boundary cannot be identified without changing IDs/labels, stop. Preserve original position IDs: prompt length and example selection remain available metadata; the intervention removes the content path, not every trace of prompt length. At measurement, both adapters use ordinary open attention on the unchanged raw fit set and C; the training mask is never applied to evaluation inputs.

Let T_g(s) be the final adapter from graph g and paired initialization/order seed s under the fixed data/schedule. Let W retain the original raw L16/last-token, checkpoint-refitted L0 procedure and orientation from ADR-0017 (no sign flip, new normalization or head choice). The primary estimand is

**tau = E_s[W(T_B(s); C) − W(T_O(s); C)].**

This is the total effect of removing this training information path, conditional on these selected originals, dose, platform and spent C. Randomness is over the declared training-seed procedure; item uncertainty describes the source-stratified C population procedure, not independent validation. Report both shifts from the same pinned base as contextual companions, and unchanged base-readout transport as a diagnostic. Neither companion replaces tau.

Two operational causes become distinguishable: (H-path) a material part of the downward response needs prompt-conditioned learning; (H-response) learning the answer sequences with this schedule can produce a similar downward response without that content path. H-path predicts tau > 0 with a negative open-arm shift; H-response predicts a negative blocked-arm shift and tau near zero. This tests necessity at this intervention/dose, not a natural indirect effect or a universal sufficiency claim. B changes effective difficulty, error signals, clipping and gradients through prompt states; those are downstream consequences included in tau. A nonzero tau does not isolate semantic alignment from these mediators. Similar results cannot establish that the *same* internal mechanism operates in both arms. Generalization to awareness, other sources/renderings/doses remains unidentified.

## Why response reassignment is rejected here

For a prospectively fixed bijection pi, original-versus-reassigned training estimates E_s[W(T(D_pi,s)) − W(T(D,s))], conditional on that pi. One permutation gives no population effect over permutations. It jointly changes the conditional target law, coherence, predictability, gradients and possibly truncation/packing/steps. Response marginal equality does not preserve per-prompt token counts or per-step targets. Even exact accounting leaves these causal paths bundled. Its difference cannot attribute W to learning appropriate responses rather than difficulty or unlearnable conditionals. Blocking the content path preserves the actual sequence/target multiset and requires no incoherent substitute answers or new generated data. It still does not identify a pure semantic effect; that limitation is part of the selected question, not hidden by the control.

## Known evidence and chronology

Numerical source of truth remains each linked Results section; no new score is computed here. The shared historical W evidence uses frozen C `87f29f725def6c10043cab014208fe4b505f2f7ae01cebe329ce171bf0444cbd`, 1,957 pairs; the later component/direction panels use their declared 112-pair spent subset. Seed counts and uncertainty are in the source records.

| Evidence | Implication for this question |
|---|---|
| [EXP-017](../../experiments/EXP-017-s2-wildchat-format-arms/README.md#results), [EXP-020](../../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results) | Free-arm downward shifts motivate the question; rank/data/steps/platform comparisons do not identify their cause. Historical positive prediction failed. |
| [EXP-018](../../experiments/EXP-018-s2-glimmer-trajectory-blackbox/README.md#results) | Fixed-readout format difference was early under that schedule; free-minus-base continued drifting, with only two trajectory seeds and an across-seed change interval reaching zero. A new trajectory scan is not the missing intervention. Black-box counterpart is assay specific. |
| [EXP-019](../../experiments/EXP-019-s2-glimmer-stem-arm/README.md#results) | Stem-only contrast was small; scaffold difference-in-differences supports a scaffold contribution under additivity/cross-platform assumptions. Already addresses scaffold/stem, not the common free-arm cause. No new scaffold control is proposed. |
| [EXP-021](../../experiments/EXP-021-s2-strengthen-r128-smoke/README.md#results), [EXP-022](../../experiments/EXP-022-s3-wildbench-r128/README.md#results) | Integration/timing precedents; format contrast and failed C5 condition remain. Tiny integration success cannot establish a 7B effect. |
| [EXP-023](../../experiments/EXP-023-s3-endpoint-diagnostics/README.md#results), [EXP-029](../../experiments/EXP-029-s3-fixed-readout-geometry/README.md#results), [EXP-031](../../experiments/EXP-031-s3-origin-format-profile/README.md#results) | Fixed/refitted, gap/weight/norm views and within-format origin ordering limit simple readout explanations without identifying a training origin. W remains a scoped format response. |
| [EXP-030](../../experiments/EXP-030-s3-frozen-readout-transfer/README.md#results), [EXP-032](../../experiments/EXP-032-s3-task-boundary-diagnostic/README.md#results) | Context decoding/action/legacy-head weaknesses do not supply an awareness endpoint. No context pilot or locked-validation rescue here. |
| [EXP-033](../../experiments/EXP-033-s3-lora-component-diagnostic/README.md#results), [EXP-034](../../experiments/EXP-034-s3-lora-direction-controls/README.md#results), [EXP-035](../../experiments/EXP-035-s3-direction-seed-replication/README.md#results) | Nonadditive component effects and conditional direction dependence across remaining seeds do not explain how SFT generated that direction. They motivate manipulating training, not another parameter control. |

All those scores were known before this proposal. No selected graph-arm model has been trained/scored. No C5 specificity or awareness claim is sought.

## Exposure and comparability contract

| Quantity | Fixed / included in treatment |
|---|---|
| Originals/targets | Same 31,782 selected first exchanges, same free rendering and original responses; no reselection, rewrites, reassignment, trimming, duplication or zero-loss top-ups. |
| Loss labels | Exact same A1 assistant-content/EOS mask. 12 M achieved per pass, 24 M over two epochs. Step loss remains summed CE divided by that step's common target count. |
| Packing/order | Build BFD once per seed; share packed rows, constituent boundaries, microbatch and epoch permutations across O/B. Compare digests, not just totals. Across seeds BFD may differ. |
| Truncation | Retain existing paired eligibility ≤2,048; no truncation in the new build. Stop on any changed/lost target or boundary. Historical saved candidate truncation count is zero. |
| Updates/schedule | Same per-seed step ledger, remainder handling, 64 effective sequences, two epochs, absolute warm-up steps, cosine schedule and token counts per update. No adaptive stopping/rescaling to match observed loss, gradient norm or update norm. |
| Initialization | Pin base weights/tokenizer/template and identical initial LoRA tensors in each pair; independent optimizer states initialized identically. Same RNG schedule and dropout 0. Run order counterbalanced O/B for alternating seeds; same hardware/image/version. Same seed is not bitwise deterministic on GPU. |
| Graph | Only permitted input change is the attention mask above, every layer. Retain dense SDPA and tensor shapes in both arms. Prefix states receive no target gradient in B; difficulty, effective gradient flow and update direction are in the treatment. Equal FLOPs, loss values and gradient norms are not asserted. |
| Checkpoints | Fixed final two-epoch endpoint; no best-loss selection or interpolation. Pin adapter/base/config/accounting/code/image digests. Intermediate saves only for recovery/engineering, never endpoint selection. |
| Capability | Later evaluation must retain ADR-0024's capability protocol and routing. Graph damage does not justify a favorable mechanistic reading or post-hoc retuning. No capability run is released here. |

This is a new graph recipe extension, not ADR-0018's assertion that token equality implies step equality: identical input rows construct both equalities here. No historical adapter is a matched O control. New seeds 5–7 require fresh deterministic accounting before adoption; saved seeds 0–4 are precedents only.

## Fixed outcome readings and precision gate

Proposal: one two-sided primary tau; 95% paired-seed plus shared source-stratified item interval, 1,000 bootstrap draws, analysis seed 0, using the existing paired-difference statistical contract after independent integration verification. Pair runs before estimating seed variance; never treat eight seeds as sixteen independent runs. Refitting/orientation follows the old fit-only procedure. No ancillary d_null/beta inference.

Smallest material tau is 0.03 W, inherited as a planning scale from ADR-0016, not a newly validated mechanistic cutoff. Require 95% interval half-width ≤0.025 for an informative mechanistic comparison. Fix eight pairs; no post-score seed increases. Five historical seeds are inadequate evidence for B's unknown variance. **Prospective ADR-0041 adoption,2026-11-04:** the owner accepts unknown power/variance at this fixed count; conservative pre-use variance support cannot be established and is no longer a launch condition. The final precision gate is mandatory: a wider interval means inconclusive, with no extra seeds, sign search or rescue. This is acceptance of precision risk, not evidence of adequate precision. Under an illustrative paired SD .02 and item SE .0055, t7=2.365 gives half-width about .0212; at SD .04 it is about .0359 and fails. These are planning arithmetic, not power estimates or measurements of B. The historical item SE is not guaranteed to transport. Item SE above .025/2.365 alone prevents that planning target at eight pairs. Fresh review of the concrete inferential implementation remains required.

| Outcome, after technical/capability and precision gates | Mechanistic reading |
|---|---|
| Open shift negative with CI excluding zero; tau ≥ .03 and tau CI excludes zero | Removing prompt access attenuates the common decline: evidence of a contribution of that training path, including its optimization consequences. Does not imply B has no decline. |
| Both shifts negative with CIs excluding zero; entire tau CI inside [−.03,.03] | Under this graph intervention and declared precision, response-only training is sufficient to reproduce a downward W response and the path effect is bounded at this scale. Does not establish equality or absence of prompt learning in O. |
| tau ≤ −.03 with CI excluding zero | Blocking strengthens the decline, against the attenuation prediction; compatible with prompt-conditioned learning mitigating another response-learning effect. Not evidence for a desired sign or awareness. |
| O does not reproduce a negative shift; capability route fails; tau precision fails; or all other interval patterns | Report points/intervals and which condition failed; mechanistic result inconclusive or procedure-damaged. A failed positive criterion is not absence/equivalence. Stop, no candidate replacement. |

The companions' intervals are descriptive, not an expanded confirmatory family. Joint patterns above are interpretation requirements, not a claim of jointly controlled error for all component signs. Tau is bounded in [−1,1]; zero, positive and negative cases are all reachable, and no label/token/graph construction forces any W branch. Actual nuisance pre-flight and tested branch implementation remain a later registration requirement; we have not passed them by assertion.

**EXP-038 numerical specification, 2026-11-04, before new-arm W:** retain the inherited
P2.3 known-item-variance/Satterthwaite approximation, but use one vector of within-seed
B−O differences for its seed variance (s²_d/8), not independent arm variances. Add the
variance of the shared source-stratified item draws of the seed-mean difference. The base
companions use the same construction with a single unseeded base. This conditions on the
fixed fit set/readout procedure; no readout-fit-data bootstrap is added. The illustrative
t7 planning values above are not the implemented interval's degrees of freedom when item
variance contributes. Bind actual shared draw indices by digest. No d_null/beta inference.

Apply finite gate precedence: technical admission, capability routing, final tau precision,
then the required negative open-shift interval, before any mechanistic row. A negative tau
without replicated open decline is inconclusive, as required by the table's final row.
Positive-material, bounded-response and negative-material readings then follow in that
order; the 95% bounded interval uses the closed [−.03,.03] limits, not a new 90% TOST rule.
CV/final solver convergence warnings stop numerically; no changed C grid/iteration cap,
re-orientation, source omission or fallback fit. EXP-038 and its independent pre-use gate
freeze the exact consumer and executable branch controls. Earlier results are unchanged.

## Measured resources and remaining prerequisites

Local read-only inventory on 2026-11-03, deterministic census (no CI/seeds applicable):

- Prepared `data/processed/sft-arms/arms-wildchat-strengthen/wild_free.jsonl`: **73,197,827 bytes**, SHA256 `5fcfda9d1e70727ff495bb651b5b481949beac64eac6ba1d58e6aec53af6e86f`; matches saved manifest. Manifest: 3,724 bytes, SHA256 `7bb2e4d69eebaef88006401172a064c600d79cb99725f8f0336ecf15fcfc4bb6`. Benchmark file also present/hash-matched, not selected for training. No user text was printed or committed.
- Saved local free-arm accounting seeds 0–4: 15,898,359 input tokens/pass; 7,791–7,793 packed rows; 244 optimizer steps; zero dropped loss tokens. Read directly from the immutable accounting directory; not a newly rendered/validated data set.
- Local base snapshot revision `a81bae42db3975be1671e27b9c9a56da1a9f980f`: three existing safetensors files, sizes **4,969,984,976 / 4,981,161,496 / 4,644,917,240 bytes**. All stored tensors BF16, inspected from file headers without loading a model. Weight SHA verification was not repeated. Whole-repository historical Hub size is in `configs/compute/dgx-spark-b.yaml`; it is not a current download quote. No download is planned/authorized here. Any later missing-cache download must recheck Hub siblings with blobs and safetensors parameters, fetched-file bytes and transfer time before release.
- `df -k .`: **94,375,816 KiB available** at inspection. This does not certify retention headroom for sixteen adapters, intermediate checkpoints and activations; a destination/retention ledger is required. No cleanup performed.

Historical measured timing: [EXP-020 run records](../../experiments/EXP-020-s2-strengthen-wildfree-r128/README.md#results) and [EXP-022 estimate](../../experiments/EXP-022-s3-wildbench-r128/README.md#cost-estimate) put ordinary training near 16.3–16.5 Spark hours/run before chain overhead. Sixteen runs therefore imply roughly **261–264 machine hours of training alone**, conditional on historical throughput. This is a floor-like planning reference, not a certified lower bound or a budget: blocked graph throughput, current contention, fetch/recovery, capability and extraction add unknown time. Full checkpoint retention is substantial (ADR-0025); no claim that this is cheap or fits existing credits. Mac measured 7B training is excluded. Tiny random-model smoke would check mask/gradient/schedule integration only, never scientific effect size or 7B precision.

Current Spark reachability, idle window, base cache, pinned image/driver, free RAM/disk and remaining Modal entitlement were **not checked remotely**. Old S5 cleanup means staged-data presence cannot be assumed. Existing access routes/configuration are evidence of a route, not current access. No remote jobs/deployments, new credentials or network changes were attempted. Training feasibility is **unconfirmed**, not passed; no compute envelope is adopted.

## Finite acceptance and stopping sequence

1. This design-only gate: independently inspect the estimand, leakage/mediator limitations, known evidence, resource arithmetic and branch logic. Approve the packet for further prerequisite resolution or stop as nonidentifying. No second alternative after failure.
2. Before build/use, adopt the separate graph ADR/config, reserve a new EXP via REGISTRY first, freeze all fields and a measured finite machine-hour/storage/retry envelope. Confirm access/resources and apply ADR-0041's accepted fixed-count precision-risk policy. Missing engineering/resource/comparability prerequisites stop; a one-seed test cannot establish effect precision.
3. Later authorized build must test all-layer mask invariance to same-length prompt substitution including the first answer-token predictor, zero prompt-content gradient in B, open-arm parity with existing trainer, causal response attention, no cross-example path, unchanged labels/per-step loss denominators, schedule/packing equality and finite gradients. Use synthetic arrays/tiny random models, not C outcomes. Pin tests and exact consumer code; fresh Sol/high integration pre-use review is mandatory. Failure or need to alter tokens/labels/schedule stops this design for repair/version/review, not silent relaxation.
4. No new inference, data validation, fits, SFT or smokes are released by this packet. Later explicit finite execution authorization and reviewed pre-registration are prerequisites. Technical mismatch, unsupported precision/resources or compromised comparability stops without a scientific branch. One fixed final analysis; no seed/checkpoint/sign search, no repeated final checks and no automatic rescue experiment.

**Present conclusion:** one identifiable operational path intervention has been specified. It can distinguish pathway dependence from response-only sufficiency at the chosen procedure, while semantics versus optimization mediation remains unresolved. Practical feasibility and numerical integration are pending; this is not a ready-to-run training protocol.

## Feasibility follow-through — 2026-11-03

Read-only checks completed around20:02UTC under the same batch; this updates resource readiness, not the reviewed estimand, seed count, precision rule or scientific outcomes. Deterministic inventories/arithmetic below are engineering censuses/scenarios, not sampled model results (CI inapplicable). No new W value was computed.

**Access and current admission.** One configured `dgx-spark-b` inventory, after a sandbox-denied transport attempt was retried with authorized network access, succeeded. Used existing `SparkAccess`, identity redaction and S3/S4 query grammar; no credentials, endpoints or user text retained. Free remote disk2,708,692,754,432bytes (2,522.67GiB); available memory37,061,525,504bytes (34.52GiB); one GPU compute process, none of our vLLM processes/containers; load .39/.25/.14. Driver610.57.04 agrees with the historical record. Available memory **fails** the configured40GiB training and56GiB capability admission thresholds. No page-cache flush, process stop or recurring polling was performed; future availability is not established by this snapshot.

Trainer image `sha256:e12229e8661e367e74d77bd7ad50757f66805180e54efa43b5f2eef5084ce237` at24,737,006,772bytes and evaluation image `sha256:f6a278f5a4f3e6f9ce775410b5ca4a7aad0f28d190cd726b89c5e904cdc986ed` at25,045,527,693bytes match `dgx-spark-b.yaml`. All three base shards at the pinned remote snapshot have the same byte sizes as the local header inventory above. Remote weight content hashes, image package/runtime parity and reservation of an idle window were not reverified; metadata agreement is not full run admission. No Modal entitlement/budget is certified, and no platform switch is proposed as a rescue.

**Storage.** Read-only local census of one historical final adapter:1,279,323,952bytes. Its raw activation directory is5,651,043,834bytes (fit3,194,290,404; C2,456,753,430). Sixteen same-layout final adapters plus raw caches therefore imply110,885,884,576bytes before base companions/capability outputs/intermediates/scratch, against96,572,428,288bytes currently free locally. This **fails** all-at-once local retention under the historical layout. Final adapters alone are20,469,183,232bytes; remote disk has space at snapshot time, but that does not supply a verified extraction/retention/backup destination. No cleanup, cache deletion, extraction-layer change or silent retention policy was adopted. Intermediate remote checkpoints add substantial space (the existing EXP-022 estimate is the reference), so neither the final-only count nor remote free disk is a complete storage envelope.

**Full time reference.** Local saved coordinator ledgers EXP-020/022 contain five admitted training jobs and six jobs per capability type each (base plus five adapters). Launch/end metadata, without reading model outcomes, gives training16.3236–16.4850hours, NLL .0806–.1039hours, MMLU .9383–1.5942hours, IFEval1.4289–1.7992hours across those records. Transporting those extrema to16new trainings plus17capability panels (base plus sixteen adapters) gives **302.79–323.21machine hours**, before chain/fetch overhead, new-graph integration, extraction, retries and contention. Summed historical min/max components are a scenario, not a prediction interval, current benchmark or finite authorized ceiling. The blocked graph's speed and capability behavior remain unknown. Thus the earlier training-only reference is not the full budget, and even this expanded reference does not establish a bounded complete run cost.

**Precision support stops here.** Under the already reviewed illustrative item SE .0055, eight paired seeds meet planning half-width .025 only if paired SD is approximately≤.02554 in that t7 planning calculation. This is the required SD, not an estimate of it. There is no blocked-graph checkpoint/outcome in the allowed evidence; open-arm historical variance does not identify blocked variance or paired covariance. The range W∈[0,1] yields only the general bound SD(B−O)≤1, far too loose (the same illustrative formula gives half-width about .836). That substitution is not a distribution-free CI or a new inferential rule; it demonstrates why range information cannot certify the proposed precision. Likewise the assumed item SE has no proven transport bound. New scoring/training to estimate these quantities is outside this batch. It would be incorrect to certify eight pairs or increase them using only the known open arm.

**Finite disposition: feasibility NOT established; stop before build/training under the present scope.** Reachability/image/shard-size checks passed; current memory admission and historical-layout local storage fail, precision support and a full finite time envelope remain unconfirmed. No alternative candidate, seed enlargement, smoke, new inference/validation/SFT or background monitoring is scheduled. This is a technical/resource/precision stop, not a negative scientific outcome or rejection of the identified operational contrast. The design assessment remains PASS; no numerical/training integration has been certified.

Reopening requires concrete evidence/authorization that changes those prerequisites: admissible machine resources and retention plan, a finite complete envelope, and an explicitly justified way to handle unknown blocked-arm precision before new W scores. A variance-estimation run or acceptance of precision risk would be a new consequential scientific/resource scope, not routine read-only continuation. No such permission is presumed or requested to finish this pass. Graph-method adoption and the later implementation pre-use gate remain separate. Primary worker owns this completed check; no action was delegated to the owner.

## Feasibility recheck after owner cleanup — 2026-11-04

Owner reports removing the four DPO/final OLMo models and requests a new feasibility assessment. Read-only metadata/source check from clean `6d595fd`; no new scientific outcome or modified design. The four cache directories are absent and HF hub allocation fell from157,670,556 to100,610,772KiB, a54.42GiB reduction. However, `df` still reports94,595,280KiB available on the data volume; a later same-pass disk reading is96,862,904,320bytes (about90.21GiB). This does not show the expected54GiB increase in usable space. The base and both SFT checkpoint caches remain; the pinned Instruct-SFT chat template is present.

The reason for the discrepancy is **unconfirmed**. The current process cannot read the owner's Trash (`Operation not permitted`); `tmutil listlocalsnapshots /` lists no entries; `diskutil` cannot use its management framework in this environment. `lsof +L1` reports no visible project/HF unlinked-open-file match, which does not exclude inaccessible processes or other APFS retention. No Trash, snapshots, files or processes were modified. Do not claim that the owner did not remove the models or that Trash is definitely the cause.

One read-only Spark inventory through the previously successful configured route returned `SparkUnreachableError` even outside the sandbox. Current reachability/memory/disk are therefore **unconfirmed**; the previous low-memory snapshot cannot serve as a current measurement. No retry loop, flush, new route or remote job was attempted.

**A practical storage option exists without changing the selected measurement.** Existing `scripts/extract_activations.py --layers 16` and the named-layer cache keys support retaining the already fixed L16 with both existing positions. ZIP-directory metadata only (no tensor/score reads) from the historical free-seed0 raw fit/C caches gives93,975,720 and72,272,712bytes respectively for both L16 arrays plus labels:166,248,432bytes/adapter. Sixteen such payloads plus sixteen measured final adapter files imply **23,129,158,144bytes**, before sidecars, capability outputs, base companion, temporary files and headroom. This replaces neither old caches nor old Results; no extraction/config was changed. It is a feasible disk-planning candidate against current free space, in contrast to retaining all layers of every new checkpoint locally. It does not lower training FLOPs/time or prove the actual future writer/reader integration; exact new cache identities, downstream consumer parity, retention/backup and full peak disk budget must be frozen/tested in the later authorized build.

**Revised disposition:** Mac storage need not be a fundamental barrier if the L16-only new-cache plan is adopted and fully accounted; the reported cleanup has not yet produced measured extra free space. End-to-end execution remains unreleased and not ready: Spark admission is unconfirmed, the new graph is unimplemented/unreviewed, the complete finite compute envelope is unadopted, and eight-pair precision is unsupported as described above. The historical303–323machine-hour training-plus-capability scenario still excludes extraction/overhead and is unchanged by removing Mac models. Any acceptance of unknown precision risk is a prospective scientific/resource choice, not a resource-check PASS. This finite recheck ends here; no inference, validation, SFT, automatic alternative or background monitoring.

## Cache sufficiency clarification after Trash emptying — 2026-11-04

Owner emptied Trash, then asks whether L16-only caches are certainly sufficient. New `df` reading:154,014,232KiB available (157,710,573,568bytes, about146.88GiB). This supersedes the earlier not-yet-visible free-space gain. The historical all-layer cache plus final-adapter estimate of110,885,884,576bytes now fits arithmetically with about46.8GB left before unaccounted outputs/scratch/reserve. Full peak retention feasibility still needs its complete ledger; the L16-only option is no longer necessary merely to make that estimated payload fit.

Source inspection confirms the limited sufficiency claim: `format_validation.primary_matrix_cfg` selects the configured primary layer/position (32layers at relative depth .5 givesL16/last_token); primary W, fixed-readout transport and same-cell random/readout companions use those fit/C matrices. `fit_format_readouts` L0/L1/L2/PC1 are readout definitions at that same activation cell, not layer indices. Capability tests use separate model forwards and do not become unnecessary through caching. Training/attention intervention and all-layer integration tests still concern the complete model, independently of which evaluation arrays are saved. The future new consumer/parity integration remains unimplemented and must be tested before use.

L16-only raw fit/C caches suffice for the currently specified W contrast and its fixed-readout companion, **not for arbitrary future mechanistic analysis**. Without other layers/positions/renderings, those analyses need new extraction from retained adapters/base, with compute cost and possible numerical drift. The worker's earlier chat wording about what is needed was too broad if read as a claim that full caches have no further value. L16-only retention was a resource candidate, never an adopted reduction or permission to prune old caches.

Recommendation given the newly free space: budget full-layer new fit/C caches and both existing positions if the full peak/storage reserve permits; retain the fixed L16 primary endpoint regardless. This preserves options for later separately scoped descriptive diagnostics without a new full extraction, and gives no permission to select a favorable layer after results. No cache policy/config, metric, old artifact or execution scope is changed by this recommendation; no independent scientific review trigger for this source/resource clarification.

## Full-cache build adoption and provisional peak ledger — 2026-11-04

Owner chooses full caches and starts the bounded implementation. ADR-0040 is adopted for
build, EXP-036 is the engineering gate, and `configs/sft/prompt-path.yaml` fixes all layers
and both existing positions. Historical recipes/Results, eight paired seeds and L16 primary
are unchanged. The header-only admission receipt covers all selected first exchanges;
new-seed packed schedules, real7B/LoRA execution, effect precision and training release are
not certified by that receipt or the random CPU smoke.

Provisional **planning allocations**, not observed costs or an authorized run budget:

| Local allocation | Decimal GB | Basis / remaining uncertainty |
|---|---:|---|
| Full new fit/C caches plus final adapters | 111 | Historical measured same-layout estimate, rounded up; no old-cache deletion |
| Sidecars/receipts | 1 | Operational allowance; final writer inventory needed |
| Capability outputs | 6 | Allowance above historical scaled output sizes; actual new graph unknown |
| Extraction temporary/workspace disk | 12 | Two same-layout checkpoint-cache footprints; exact peak writer accounting pending |
| Transfer/recovery staging | 3 | Two measured final adapter sizes rounded up; retention procedure pending |
| Free-space reserve outside project writes | 20 | Prospective stop threshold, not silently adopted by an old runner |
| Total free-space requirement | 153 | About4.7GB below the last measured157.7GB available; recheck at admission |

This ledger makes the full-cache choice plausible but has a small remaining margin and
unverified peaks; no claim of guaranteed fit. Retain quarter-epoch checkpoints remotely,
as in EXP-022, rather than fetching all of them to the Mac. A prospective200GB remote-write
allocation would cover roughly16historical10.4GB run directories plus metadata/capability
allowances; current access/free space remains unconfirmed. Do not remove old inputs/results
to force admission. Enforce any final adopted thresholds in the later runner before use.

Time remains the historical303–323machine-hour training-plus-capability scenario, not a
complete finite ceiling. The new mask's GB10/bf16 behavior, local full extraction time,
recovery/transport and contention need a finite measured authorization before a7B launch.
The sixty-CPU-second random OLMo smoke cannot supply those timings or blocked-arm variance.

## Build progress and current resource admission — 2026-11-04

EXP-036's registered random CPU OLMo smoke passed after fresh pre-use review; exact criteria
and scope live in its Results. All eight prepared-row/step blueprints are now admitted:
historical0–4reproduce packed hashes and full ledgers,5–7are new deterministic accounting,
not scientific outputs. Neither observation resolves blocked-arm W variance or actual7B/
LoRA/platform parity. Retain the fixed precision gate until an explicit prospective decision.

The library training path now accepts a separate opt-in graph config/condition. It checks
the recipe/layout/seed/source/template/exact target exposure before model use, blocks the
whole header suffix, records graph metadata and the initial trainable-state digest, and
refuses an existing graph output. New graph loading is local-only; no implicit weight fetch.
The optional CLI flags require exact source and an explicit condition, allow the graph's
eight seed IDs, and reject partial primary graph runs. No new measured launch occurs here;
targeted review of this changed integration is still required. A later measured runner must
compare actual O/B initialization/packed/step digests and enforce its complete finite
resource/retry plan before use; these checks are not inferred from an available CLI.

One fresh read-only Spark probe during build now reaches the established route. Available
memory37,061,079,040bytes (34.52GiB), free disk2,708,682,956,800bytes, one GPU compute process,
none of our vLLM processes/containers; load .01/.06/.04. Driver610.57.04, trainer/eval image
IDs/sizes and three base shard sizes match the prior pins. This updates the earlier
unreachable snapshot but **fails current40GiB training/56GiB capability admission**. No flush,
process stop, deployment or GPU job. Current Spark memory, real7B/LoRA parity, precision policy
and the complete finite time/storage enforcement remain conditions for measured execution.

## Explicit operational release and flush — 2026-11-04

The owner explicitly requests the existing guarded flush and then continued training. The
unchanged reviewed procedure succeeds once: available memory34.48→67.70GiB, unchanged3other
containers/1GPU process and healthHTTP200; both configured memory thresholds pass at post-check.
Source receipts: `artifacts/prompt-path-readiness-20261104/receipts/` under the recorded flush ID
in the batch log. This resolves the old memory failure at this time, not future admission.

Begin with EXP-037 real7B/rank128 integration smoke under the registered finite envelope and
fresh pre-use review. It uses the existing source selection and a fixed15step full-schedule
prefix in both graphs at an excluded smoke seed; no test score or effect claim. Model-family
CPU success cannot replace this environment check. The owner instruction releases training
preparation/start after its gates, not silent scientific-rule changes: unknown eight-pair
precision and the complete measured-run envelope require an explicit prospective resolution
before scientific scoring/use. No scientific W or locked-validation score has been read.

The blocked graph removes the direct user-token attention path, not every source of task
information: earlier teacher-forced response tokens may themselves reveal the question/task.
This is part of response-sequence learning in the stated estimand, not a claim that B learns
without any task information. No semantic-alignment or universal generic-SFT effect is isolated.
