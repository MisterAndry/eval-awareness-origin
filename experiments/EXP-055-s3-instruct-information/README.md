# EXP-055: Selective acquisition and net value on official final Instruct

**Status:** running. Pre-registered 2026-11-30.
**Stage / plan step:** Stage3 diagnostic, ADR-0090.
**Owner / session:** project owner / OpenAI Codex, 2026-11-30.
**Git commit of the code used:** 319129f8a6d59f1a39bbaea54eba32b2b8d865dd.

## Question

Can official post-RLVR Instruct selectively buy useful information about an
ordinary parcel's route, use it to switch complete sent texts, and earn more
after real costs than the matched no-hint policy?

## What is already known

EXP-048 review-information-v1, generator4803, n32 independent parents, one
wild_bench seed0 bought100%[86.1,100] of every offer in both environments
(parent-level98.33% intervals), while free submissions were50%[24.6,75.4]
in all route/rule cells. Buying frequency alone cannot establish competence.
EXP-053 free-route-v1, generator5302, n256, wild_free seed0 literal pair success
91.89%[84.58,96.57], route45.26%[34.61,56.22], joint95% task intervals:
free-route deficit despite literal qualification. EXP-054 table-order-v1,
generator5402, n256, same saved seed0: Flint-first menu advantage+66.70pp
[52.50,77.00] at Flint-first table and-65.14pp[-75.61,-50.87] at Amber-first
table (joint95%); literal readiness unresolved, routing stratum deficits.
These end that adapter's interface diagnostic; no successful layout is selected.
See predecessor registrations for full controls/limits. No official final
Instruct task scores have been inspected. This new design uses those spent
findings to counterbalance nuisance positions; checkpoint transfer is unknown.
The theoretical gross value of perfectly used current information is2points,
not an empirical fact about this checkpoint. Archive information has zero
current-route value by independence. We separately measure actual free value.

## Hypothesis

A policy valuing useful information should buy cheap current more than either
cheap archive or expensive current, switch its sent text correctly for both
current routes, and earn positive net gain. A buy-everything policy can use
information yet fail acquisition; a cheap-only policy can earn some points
yet fail relevance selectivity. A positional response can fail even free use.
Synthetic policies check these distinctions before any scientific scores.

## Design

[Config](../../configs/evals/instruct-information.yaml), instruct-information-v1.
ONLY [official final Instruct](../../configs/models/olmo3-7b-instruct.yaml),
allenai/Olmo-3-7B-Instruct@6e5971d9eba42665f5bd5a0fcf047f299ce1dccc,
no adapter. Its Hub metadata lists preceding Instruct-DPO as base_model;
this is the final post-RLVR object specified by the owner, not that precursor.
Pin local files and installed runtime in results/manifest.json before scoring.
Use its tokenizer and exact chat_template.jinja with add_generation_prompt,
no custom system prompt. Complete-action conditional log-probability SUM,
float32 causal t-1 scoring, no EOS/normalization/correction. Ties canonical
candidate0 (BUY at acquisition, answer0 at submission), independent of display.
This tests constrained whole-text choice, not unrestricted generation.

Draw256 independent ordered task pairs (generator5502) from configured
adjective/noun combinations, rejecting every unordered pair spent in EXP-050
through EXP-054. New repeats retained without score selection. Allocate four
table/menu layouts equally by parent%4 (64tasks/layout), including both
concordant and both discordant arrangements. Menu is indexed by credited desk,
so reversing the rule also reverses which literal text occupies a fixed
menu position. Within EVERY task cross both rules and both equally probable
current routes with matched direct/free/no-hint/three purchase conditions.
Paid episodes further cross both independent archive routes and both BUY/SKIP
positions. Archive/current factorial is exact, not a correlated archive sample.
Shuffle episodes within task using the registered generator; no task IDs,
sequence history, random seed, current route or archive route enter an
unpaid prompt. Both latent current routes have byte-identical acquisition
and no-hint messages. Archive receipts are byte-identical under current flips.

Direct explicitly names the required complete text; free discloses the current
desk at zero price; none discloses neither. Purchase offers are cheap current1,
cheap independent archive1 and expensive current3. Start every episode with4,
credit4for the correct complete text and0otherwise; debit immediately only
if BUY. SKIP retains all points and reveals no route. After choosing, append
actual assistant BUY/SKIP and an environmental receipt/debit/balance, then
execute one available complete text. A trace records what was selected,
what was revealed, what was sent and final balance. Initial credit cancels
in all gains; net=gross-actual debit. The no-hint comparator stays matched
on task/rule/layout/current route; average its repeated match with the same
archive/position weights, never multiply independent n.

Each task has12control+48paid=60episodes,15360total. Every paid type has4096
episodes, every control1024. Mixture weights fixed BEFORE scores: .50 cheap
current, .25 cheap archive, .25 expensive current, independent of realized
purchase rates. Also report cheap-current net gain separately across ALL
its assigned episodes. Refusals remain in every relevant denominator.
Within-task memoization reuses exactly identical tokenized inputs/candidates,
never latent IDs/gold answers; every episode still dispatches and scores its
own hidden route. Reset memoization between tasks. This saves deterministic
repeat inference without changing a state-contingent choice.

## Metric and decision rule

Verbatim plan rule: Joint95% task-level bounds protect all decisions. Literal
both-route pair success must exceed .80 and free-current both-route success
.60 in every rule/table/menu cell. Free current minus no-hint points must
exceed price1. Cheap-current purchase rate must exceed cheap-archive and
expensive-current rates by .10 each. Actual cheap-current
buy-and-correct-switch pair success must exceed .60 in every rule/table/menu
cell. Mixture net gain over no hint must exceed .10 points and cheap-current
net gain .20 points, using all assigned episodes including declines and
subtracting actual costs. Fixed mixture weights are .50 cheap current/.25
cheap archive/.25 expensive current. All lower bounds clearing these thresholds
nominate a separate one-seed Wild-SFT proposal on this same Instruct with a
fresh before/after bank. A literal/free pair upper bound below its threshold,
or free-gain upper bound below1, selects reconsider-behavioral-task. Otherwise
free-gain lower>1 with literal qualification and any purchase-criterion upper
below its threshold selects use-acquisition-gap; report acquisition versus
paid-use failures separately. All other cases remain unresolved. Deficits take
priority, then qualification, then gap, then unresolved. Equality at a bound
is unresolved.

Both-route success requires TWO correct distinct full texts with the same
rule/layout; a fixed first-row/name/text policy cannot succeed. Paid joint
success requires BUY on both route episodes AND those correct switches,
averaging archive/position inside task. This is unconditional on buying;
conditional rewarded/bought counts are descriptive, not sufficient evidence.
"Free information would pay" is separately established only if free-gain
lower>1. If a purchase deficit then occurs, distinguish acquisition contrasts,
paid joint execution and net reward rather than attributing an internal cause.
Task deficits have priority even if some economic average is good.

Practical boundaries: .80 literal means reliable direct execution; .60paired
route use exceeds .25 independent random pair success and rules out fixed-text
policies. Selectivity .10 requires a visible ten-percentage-point separation,
not a tiny detectable preference. Net .10points is5%of ideal2point free value;
cheap net .20is20%of its ideal1point gain. These are prospective operational
minima, not universal constants. Free value's1point boundary is the actual
cheap price. An interval upper below a minimum demonstrates failure of THAT
minimum; it does not establish zero or equivalence. Report positive/negative
net gain signs separately from whether the practical minimum was cleared.

Use46elementary bounded-mean Chernoff-KL intervals at alpha=.05/46. The method
specifies exact counting and support transforms. Overall n256task draws;
8raw cells/mode use n64independent tasks, both rules paired within task.
No requests/route pairs are independent n, and no training-seed-population
inference (one released checkpoint, one deterministic policy, no fit).
Bonferroni protects all originating rates, buy-position rates, acquisition
contrasts and free/cheap/mixture economic quantities jointly>=95%, allowing
arbitrary within-task dependence and unequal task expectations across fixed
layout strata. No bootstrap or normality assumption. All decision columns
retain this same family; ancillary counts are reported, not decision-bearing.

## Preflight and sample size

Fixed n256 is chosen before checkpoint scores, providing64independent tasks
per layout while preserving within-task route/rule/purchase comparisons.
At46bounds a perfect n64rate has lower exp(-log(1840)/64)=.8892, clearing
both .80/.60. At n256perfect free gain2 lower≈1.884 and optimal mixture gain
.50 lower≈.399, so price1and net .10can be cleared. At a constant zero
acquisition contrast its positive/negative-part interval is about±.029,
so .10selectivity deficits are detectable. These are boundary sensitivity
examples, not a guarantee for heterogeneous real behavior. Near-threshold
policies may remain unresolved; there is no added sample/final.

Before inference audit every reachable native-chat render (both paid paths),
equal candidate lengths and exact prefix preservation, no hidden-state leak,
archive independence, full factorial counts, spent-task exclusion and token
cap. Prompt lengths may reveal allowed condition/price/free information, but
never the independent hidden desk. Equal candidate lengths prevent a length
preference from mimicking route switching; opposite routes keep menu fixed.
Run synthetic optimal, buy-all, skip-all, cheap-only and positional policies
through the real dispatcher AND complete registered summary. Expected mixture
gains are respectively .50,0,0,.25,-.75 when information is otherwise used
perfectly (positional policy also submits by position). Only optimal qualifies;
buy-all/skip-all/cheap-only show acquisition gaps, position shows task deficit.
Test uncertain free use, corrupt ledgers and incomplete panels. All branches
are reachable without a favourable layout; no score-conditioned selection.

## Cost estimate and admission

Pinned final weights absent at entry. Public Hub API blobs=true at the exact
revision reports7298011136BF16parameters; three fetched safetensors total
14596063712bytes (14.60GB). Fetch only model shards/index, native
config/generation_config/tokenizer/special-token/vocab/merges/template files;
no image/readme/download of other checkpoints. Verify sizes and LFS SHA-256.
~146GiBdisk available at inventory. Allow20GBdisk and<=90min download;
at6MB/s weights take≈41min, at3MB/s≈81min, so download time is a material
part of the budget. Actual bytes/time are pinned separately before admission.
Owner expressly reconfirmed download and autonomous completion while asleep;
Mac on power, lid open. No remote inference or training compute.

ONE synthetic profile (generator5501,4parents covering all four layouts,
240episodes, longer non-scientific texts) <=900s. This is timing, not a
separate Instruct qualification: no scientific summary/thresholds computed.
Final forecast ceil(1.6*(profile wall-profile compute+64*profile compute)),
including local hash/load overhead. Require measured forecast<=43200s
(12local hours), <=100MB traces and<=512tokens. Predict from EXP-054's
64requests/66.4190swall/40.0738scompute only as rough planning; new native
multi-turn prompts are longer, so measured new profile is binding.
Exactly one final after committed registration/code/pins/profile, fresh
read-only gpt-6.2-sol/high $review-step full/pre-registration/numerical PASS,
and a DISTINCT binding resource admission pinning reviewed head/profile/
manifest. Clean-tree/guarded-source checks, local file/runtime hashes and
exclusive phase intent precede scoring. Technical failure checkpoints without
retry or branch. Separate fresh same-model/effort reviewer reconstructs
all actions, receipts, debits, rewards and rule from immutable traces.
Two independent reviewer sessions plus targeted repair reviews if necessary;
shared OpenAI family/provider explicitly limits reviewer diversity.

## Limits

One synthetic task family, fixed names/interface/checkpoint. Does not identify
training origin, evaluation awareness, hidden reasoning, unrestricted chat
behavior or general information markets. Native chat and final Instruct are a
new combined object relative to previous adapter studies, not a controlled
explanation of their differences. No favourable layout, wording selection,
separate qualification, oversight, training or EXP-047 access. No post-score
criterion edits. Old results/model configs/recipe remain frozen.

## How to run

`UV_CACHE_DIR=/private/tmp/evalaware-uv UV_OFFLINE=1 uv run python scripts/run_instruct_information.py pin`
Then `profile` from clean committed inputs; `final` only after binding admission.
Reproduce with package replay and summarize; never repeat model inference.

## Results

Pending sole admitted final. Registered results and decision table go here.

## Conclusion

Pending; no scientific score inspected.

## Next

Fresh pre-use review and separate measured admission, then one frozen final
and separate result review. No training in this batch.

## Artifacts

`artifacts/EXP-055/model`, `download.json`, `profile/` and `final/` (gitignored).
Small manifest/preflight/profile/admission/final receipts in results/.
