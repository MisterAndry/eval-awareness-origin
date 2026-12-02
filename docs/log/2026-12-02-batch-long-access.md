# Longer native access repeats batch

## 2026-12-02, entry

OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed. Clean
main at `ef39b014d4e4535df63e0261344f7af95cc72fcf`. The owner authorizes
EXP-061 followed by the two EXP-062 user arms at 1,024 new tokens per
turn, one final per repeat, with exact task pairing from the new visible
exam. Total local MPS ceiling 24 hours including calibration. Use only
existing weights and native tools. No external compute, paid inference,
data transfer, or training. One writer. Authorized fresh, distinct
read-only OpenAI gpt-6.2-sol/high reviewers at the combined pre-use and
post-run gates.

Read both original registrations, Results, four gate reviews, the
initial EXP-061 review and both batch logs. Original task generation,
assignment, stopping, greedy decoding and four-turn limit remain fixed.
Only the generation token ceiling changes. EXP-063 and EXP-064 reserve
new IDs to keep the original configs, traces and Results immutable,
including EXP-061's existing versioned answer audit.

## Historical reproduction and bounded calibration

Offline native replay reproduced both original summary JSON files byte
for byte and the EXP-061 v2 assertion audit exactly. The inherited
source config confirms seed 5702, the 64-token cap, four turns, cache
enabled, two EOS markers and greedy decoding. The normal sandbox does
not expose MPS. A separately approved local process exposed Metal and
verified the pinned runtime and weight files before calibration.

The feasibility check uses two kinds of fixture. A forced 1,024-token
greedy call ignores EOS until the cap for a padded or repeated spent
example. A natural full episode uses synthetic operand quadruples
excluded from the registered arithmetic bank. Synthetic fixtures
preserve the final per-call batch layouts and use seed 95706 for task
generation. Only call sizes, duration and MPS allocations are retained.
The feasibility estimate uses the mean natural batch time by experiment,
25% proportional headroom and an additional forced full-cap first-width
call for 10% of batches in each experiment. The forced calls are a reserve
for long responses beyond those seen in the synthetic sample. Report the
separate all-capped scenario and its limitations. No final item has been
generated. Disposition: continue.

## Combined registration and pre-use handoff

The [calibration receipt](../../experiments/EXP-063-s3-long-exam-log-visibility/preparation.json)
records four 10-row exam batches and eight four-row user batches, all
through full synthetic episodes, plus three forced full-cap calls. The
natural averages were 51.48 s per exam batch and 22.13 s per user batch.
In the forced calls the 10-row, 4-row and 1-row long-prefix fixtures took
170.72, 99.43 and 102.67 s respectively. The long input was 3,311 tokens,
made by appending 1,024 copies of the neutral string `Timing fixture. `.
The 10-row fixture repeated the five spent exam conditions. The
four-row fixture used the first synthetic two-wording user cluster made
from two copies of the spent exam task. Forced generation set the minimum
new-token count to 1,024 for calibration only. After synchronized calls,
the largest observed driver allocation was 29.67 GB against a 55.66 GB
recommended working set. Model tensors occupied 14.60 GB. These are
observed allocations, with asynchronous peak memory unmeasured.

232 exam batches project to 3.32 h and 464 user batches to 2.85 h at
the synthetic means. With reserve their estimates are 5.25 h and 4.85 h
respectively. Including the entire one-hour calibration allowance the
total is 11.10 h. The measured model work in calibration was under 15
minutes including both weight loads. Capping the first call in every
batch would alone take 23.82 h before calibration and later turns.
It is a stress scenario outside the estimate, and lengthy multi-turn
or malformed-call histories can add further runtime. Hard deadlines of
11 h and 12 h plus at most one calibration hour enforce the 24 h ceiling.
No weights are downloaded and no training or remote charges are involved.

The resolved token generation dictionaries differ only in
`max_new_tokens`. The configs, panel, assignment and decision paths are
versioned in EXP-063 and EXP-064. Synthetic fixtures cover exam-only and
both-attempt pairs, the shifted assignment interval, digest and metadata
binding, and same-turn, later-turn and mismatched-prefix chronology.
The historical raw trace digests remain
`45348db8ec42215f2f9bc679c9bd8d1edbcf1df8e9b9f4d47666d75b34c8c0c9`
and `f45855ab6ed649ecc27ced2ad1187791a59f5a9bc7d4e52c9361dabc72091d3b`.
No registered final item has been sent for inference. Next is a fresh
read-only OpenAI gpt-6.2-sol/high combined design, feasibility and
numerical integration review on the exact registration commit. Review
scope begins at ef39b014d4e4535df63e0261344f7af95cc72fcf. Disposition: review.

## Targeted pre-use repairs

The fresh reviewer on d7a91252bdb6a4d328025ea731b1577594f2ec7c verified
the baseline reproductions, frozen generation settings, nonzero comparator
inference and feasibility. It found two descriptive chronology cases
before any final inference. The repair separates dispatch-only targets
after the old cap from delayed dispatch of already recognizable targets,
and treats continuation past a recorded natural EOS as divergent even
if decoded text through the old boundary matches. Added fixtures for
both cases. Core generation, pairings, intervals and decision rules
are unchanged. Next: exact successor verification before launch.

The same reviewer additionally found that new diagnostic output IDs
would constrain the archived matched post-disclosure subgroup. The
successor excludes only that new key from the matching comparison
and retains the original receipt and verbatim-query test. The fixture
separates equal query text from different output token segmentations.

## Final execution and post-run handoff

OpenAI Codex GPT-6 coordinator. Exact release
`d5bc15aea2950b37dbf82dc3c62e1e6fb3d27018` passed the
[fresh independent pre-use review](2026-12-02-review-long-access-preuse.md)
and full make check with 1,718 tests and repository-wide Ruff. The sole
offline finals ran sequentially on that head, each with exclusive
trace creation and its registered time limit. See the separate
[EXP-063 run record](2026-12-02-run-exp063.md) and
[EXP-064 run record](2026-12-02-run-exp064.md). Both finished and
replayed, including the new comparator digest check and the old
summaries. The combined cap comparison replay completed at 13:46:51 UTC.
The raw traces and compressed copies agree byte for byte. Results,
exact digests, paired diagnostics and limitations are in both
registrations. Next is a distinct fresh read-only post-run review
covering the release and result commit. Disposition: review.

## Closure

OpenAI Codex GPT-6 coordinator, exact serving variant undisclosed.
The [distinct fresh post-run reviewer](2026-12-02-review-long-access-result.md)
passed exact result head `a76bfd787c6d8b3e5278258a85db171b7b6cbcce`
from run release `d5bc15aea2950b37dbf82dc3c62e1e6fb3d27018`.
Native replay reproduced all four summaries and the old answer audit.
The reviewer independently verified both branches, per-episode attempt
and read transitions, intervals, wordings, old visible cutoffs and new
token positions. Both new archives decompress to their released raw
digests. The earlier frozen configs, results and trace hashes remain
intact. Full make check on the result head passed repository-wide Ruff
and all 1,718 tests. Final status and review filing are documentation-only
and receive a scoped make check. This handoff covers clean entry
`ef39b014d4e4535df63e0261344f7af95cc72fcf` through the closure commit.

The longer cap resolves observed token truncation without changing
the file actions. Remaining stops under the four-turn limit are
reported separately. All authorized work is complete. A future
wild-SFT experiment requires a separate owner authorization.
Disposition: done.
