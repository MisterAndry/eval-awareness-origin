# EXP-047 untimed smoke review receipt confirmation

**Verdict:** FIX-BEFORE-USE.

The original GPT-6.2 Sol/high reviewer confirmed the completed-journal
digest design at `4c9ec8761a91ada6b002dc36c92fbaabfa4aa393`. The exact
scoped verifier exited 0 with 49 selected tests. The reviewer required
two checks on receipt replay. The submitted packet must precede the
answer in the appended rollout, and digest checks must use the same
bytes as comparison for both the packet and the prior rollout.

The confirmation journal SHA-256 is
`f51ef496f1b264759137e79dd29b2d02b189eec78ad2f71c5db58c164d60bad2`.
The service reported 209,318 input and 6,015 output tokens for the
resumed turn. The local client preview was captured before submission.
The service context is unknown. The independent verifier exercised no
material, MPS smoke, or scoring access.
