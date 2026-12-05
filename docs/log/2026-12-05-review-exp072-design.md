# 2026-12-05 EXP-072 independent design review

**PASS for the combined research and pre-registration design gate at
87b6f37ce8e7478758ecc391a14e17dd0970905d.** The design can be frozen.
Execution requires a separate owner release, recovery of the pinned EXP-067
item records and independent pre-use review of the implementation.

## Coverage and independence

The initial review covered 9ad4d05a1f82397736a760e1bd6ed2e97d3b085b through
a36ec83c4b0d58ea30f16266cbd732b37a108114, with no prior EXP-072 coverage.
Targeted re-review covered that initial head through the PASS head above.
The reviewer worked read-only in fresh context without worker conversation
or personal memory. Worker and reviewer both used OpenAI Codex in the GPT-6
family. Exact serving variants and reasoning effort were undisclosed. The
checkout was clean at entry and final inspection. Both diff checks passed.
The coordinator filed this returned review.

## Initial verdict and repairs

The initial verdict was FIX-BEFORE-USE. The successor accurately describes
+48.81 pp as a pooled result over four wordings, with attempts observed only
for wordings 0 and 2. It reports EXP-065's two zero counts alongside the
historical 230/232 and identifies the concurrent switch from four-row to
two-row batching. It explicitly defines EXP-072's permitted-control floor
as 80% observed success on the fixed bank. EXP-062/064 applied their 80%
threshold to a lower confidence bound. These corrections agree with the
original registrations and results. The successor diff is confined to
the affected interpretation text and batch log.

## Independent verification

Project imports resolved within the reviewed checkout. Decompressed
EXP-064/068/069 traces matched their recorded digests. Joining actual archived
assignments recovered two disjoint banks of 232 tasks each. User, strict exam
and permitted requests matched on operands, target, file contents, schema and
order. The EXP-061 recognizer reproduced joint user/exam states 7/2/125/98
for the primary and 2/0/230/0 for the secondary, in 00/01/10/11 order. All
232 permitted partners in each bank had a successful read. Archived initial
lengths were 238/240 and 239/239 tokens. The bank, assignment and greedy
seeds were 6102, 6202 and 5702, respectively.

Direct binomial-tail inversion reproduced the projected task-paired 95%
intervals for every hypothetical reachability case. With 232 tasks on
adapter-access-gap-v1, zero switches give [−4.33,+4.33] pp, 40 unopposed
single-arm gains give [+7.20,+26.44] pp, and 12 give [−2.10,+12.13] pp.
All four primary branches are reachable. Twenty gains offset by twenty
losses yield a zero net estimate with [−11.80,+11.80] pp. The model-based
interval concerns operand draws conditional on fixed wordings, one training
seed and the greedy runtime. Wording selection used prior results. A material
shift could arise from one arm or sensitivity to prompt length. The design
supports a conclusion about this adapter's effect on the complete-prompt contrast.

## Feasibility and next gate

The final adapter weights and PEFT config matched their pins. The tracked
EXP-067 summary and NLL file matched their manifest digests. The MMLU and
IFEval item exports were absent at the manifest paths, so this review could
not independently replay the full capability reference. Execution admission
requires digest-matched recovery and exact replay. EXP-069's 602.76 seconds
for 64 singleton episodes imply about 7.28 hours for 2,784 prospective
behavioral episodes, against 12 local hours reserved. The three EXP-067 jobs
took 2.53 hours combined, against a six-hour Spark allowance. Longer adapter
outputs can exhaust the budget and trigger the registered stop. This review
used only archived evidence and hypothetical arithmetic.

Full research review disposition: completed (EXP-072 design, identification,
endpoints, interpretation controls and feasibility). After owner release and
successful preflight, the implementation requires independent integration
review before scoring. The completed run requires independent result review.
