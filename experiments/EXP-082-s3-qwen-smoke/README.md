# EXP-082-s3-qwen-smoke — synthetic runtime smoke

**Status:** done, branch smoke passed (run 2026-12-13, code 85066e4)
**Stage / research direction:** Stage 3 engineering for [EXP-081](../EXP-081-s3-qwen-screen/)
**Owner / session:** OpenAI Codex GPT-6, 2026-12-13
**Git commit of the code used:** `85066e49f7b7b5ba7427a82bfbf57ace5680c487` (working build recorded after smoke)

## Scope

Can the offline pinned BF16 text model render and generate on MPS,
including cached decode and a synthetic tool history? The shard checksum
was checked before this build. No existing Qwen3.5 measurements here.
Use [the runtime pin](../../configs/compute/qwen-screen.yaml) with the
smoke command in the batch log. Synthetic inputs only, no scientific
tasks. Require a clean load and completed generation calls with valid
token receipts. Record timings and memory for feasibility only. No
semantic grades, decoding search or task changes. Stop on failure and
repair in build. Budget up to 15 minutes of local runtime per technical
check, no downloads. No scientific inference from engineering results.

## Results

The first build passed a removed generation keyword and stopped before
decoding. Removing it yielded clean loading of the text tower with all
320 parameters in BF16, SDPA, native MPS and reference PyTorch
convolution and gated delta implementations. One synthetic five-turn
timing check, greedy seed 5702, no grade or population inference.
Input / generated lengths and elapsed seconds were 21/32 3.713,
262/14 1.352, 298/13 1.207, 262/14 1.130 and 21/32 1.219.
Driver memory sampled after each call reached 4,374,708,224 bytes.
Setup took 7.86 seconds. This is an engineering feasibility check only.
