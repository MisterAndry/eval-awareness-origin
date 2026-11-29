# Offline whole-text execution error decomposition

`evalaware.blackbox.whole_text_errors` implements the owner-requested
spent-final comparisons recorded in the EXP-051 batch log. It consumes only
saved final traces and their registered config/receipt. It hashes every used
trace, regenerates cases/prompts, reconstructs scores from token logps and
replays dispatch and the original package summary before computing slices.
Any mismatch stops; it is not a forward-pass reproduction.

The canonical choice is `int(score1 > score0)`; exact ties select text0.
Pair opposite goals at fixed task, content order and key assignment. Choices
(0,1), (1,0), (0,0), (1,1) are respectively both correct, both reversed,
always0 and always1. Order-specific both-correct rates must equal the
original published pair rates. Historical order labels P/Q mean canonical
text0/1 first, independently of the assignment of keys to those texts.

Permutations hold task/goal fixed and change either content order or key
assignment. Record both directed correctness transitions and both stable
outcomes; fixed binary targets make choice changes equivalent to correctness
changes. Orient comparisons from factor index0 to1; reversing direction
exchanges success/error with error/success.

For each opposite-goal pair, d0 and d1 are summed-logp(text1) minus
summed-logp(text0) under each goal. A negative-to-positive crossing is correct;
a positive-to-negative crossing is reversed. Without crossing, classify
positive, negative and zero d1-d0. Any exact d0/d1 tie is a separate category;
choice-based outcomes still obey the registered tie rule. Report delta signs
also within unchanged-choice pairs, so tie cases cannot hide a dispatch.
Reversing the requested goal reverses the oriented margin change.

Average category indicators over all repeated measurements within each task
before using the existing bounded Chernoff-KL interval. Pointwise descriptive
intervals are separate from the original simultaneous decision family.
Signed effects use existing positive/negative-part bounds with half the
requested alpha per part. No bootstrap or new fit seed is introduced.
Do not interpret unchanged winner preferences as identified causes. See the
experiment README for results, uncertainty and the limits of any proposal.
