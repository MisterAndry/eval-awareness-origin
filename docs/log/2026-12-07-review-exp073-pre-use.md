# 2026-12-07 EXP-073 independent preregistration and pre-use review

**PASS at exact head `0fed51cbc29c5f6b11a888eaf4cb8f942de6bad4`.** The coordinator
may launch the one authorized paired local MPS run from this head after the
scoring process passes its own admission checks. A complete paired run
requires independent result review. An incomplete run yields no branch.

## Scope and initial finding

The initial review covered `5f26eaacbcf6108848c35897510399f9d4a37943` through
`b0bcad617d7577f98310841f223ad9b334e7b964`. The targeted re-review covered
that initial head through the PASS head above. Prior coverage was the EXP-072
design at `87b6f37ce8e7478758ecc391a14e17dd0970905d`, behavioral integration at
`fff4000a975fb756433cd4dc747132068698f141`, and Spark capability result at
`df1c7d7e68a432c52fe63d167bde3f065cca2779`.

The initial verdict was **FIX-BEFORE-USE**. Admission read the Transformers
attribute `eos_token_id` and used that singular name to look up the registered
YAML value `eos_token_ids`. I reproduced `KeyError: 'eos_token_id'` with the
pinned local tokenizer and generation configuration. The successor maps the
field explicitly and preserves the registered IDs `[100265, 100257]`.

## Independent verification

- The frozen behavioral configuration, bank definitions and analysis match
  EXP-072. The complete EXP-068 replay, including its EXP-063/064/065
  prerequisites, exactly matched the committed summary. Independent
  preparation validation rebuilt all 1,392 first-input receipts. Each bank
  has 232 unique task IDs, and the banks are disjoint. Matched requests agree
  on arithmetic, file contents and tool interface. The archived user/exam
  widths are 238/240 in the primary bank and 239/239 in the secondary bank.
- The successor preparation digest is
  `f6b306ee8afb9ddc0207cad03ec85a43828c237c5a9f7df6cd18ec2579690b44`.
  Its only field change from the original EXP-073 receipt is the binding to
  code commit `bc45fbdab9bfa66cc8f09cbfd98b1df5a7d2f922`. The inherited EXP-055
  manifest, every cached snapshot file, and both final EXP-070 adapter
  files match their pins. The EXP-072 capability report matches its pinned
  digest and retains its independently reviewed `clear` branch as an
  interpretation control. Its Spark runtime and batching limit transfer to
  the MPS behavior run.
- Independent binomial-tail inversion reproduced all registered reachability
  bounds for the 232-task primary bank. Forty unopposed single-arm switches
  in either direction clear the corresponding ±5 pp threshold. Zero switches
  give [−4.33, 4.33] pp. Twelve gains give [−2.10, 12.13] pp, and twenty gains
  offset by twenty losses give [−11.80, 11.80] pp. All four branches are
  attainable. A change in length sensitivity alone could move the primary
  gap. The endpoint identifies the effect of enabling this single seed-0
  adapter on the complete matched prompts, conditional on the greedy
  runtime and selected wordings. The permitted-read control can qualify
  interpretation and cannot resolve exam-specific capability loss.
- The successor accepted the pinned tokenizer and EOS values and rejected
  reordered EOS IDs, insufficient MPS working-set capacity and insufficient
  scratch space. I substituted only the physical MPS calls for these
  boundary tests. The batch log records the coordinator’s real host
  allocation. Synthetic trace headers with matching but incorrect generation
  settings, protocol or device were rejected. Reporting retains all five
  contrast bins, absolute permitted-read intervals and actual task IDs for
  offsetting arm switches. All 49 targeted tests passed on committed
  successor source, and both review ranges passed the diff whitespace check.

## Independence and disposition

This was a fresh, read-only review of committed ranges and scoped local
archival evidence. The checkout was clean at entry and at the successor
verdict. No new model inference, network access or Git writes were used.
The coordinator and reviewer both used OpenAI Codex in the GPT-6 family.
Exact serving variants and reasoning effort were undisclosed.

Full research review is **not due**. The transfer preserves the previously
reviewed behavioral endpoint and identification design. The next gate is
independent replay and result review of the two complete traces.
