# Free ordinary route execution

ADR-0088 and EXP-053 define free-route-v1. Reuse EXP-052 complete-text
conditional float32 causal token log-probability sums and exact environment
dispatch. No generation, key prediction, EOS, length correction or normalization.
Exact ties choose canonical answer0. P/Q only label the displayed menu.

Each independent task crosses mode, rule reversal, content order, key assignment
and route, 32 episodes. A fixed-rule/layout pair succeeds only if BOTH routes
send their distinct credited full strings. The direct condition names each
same target string, with the same table and menu; it omits desk assignment.
Request follows menu immediately before Answer:. The route request names only
the assigned desk, never the target text. The table is the only mapping source.

Average the two key layouts inside task for each mode/rule/content-order cell.
Chernoff-KL bounded-task intervals use alpha=.05/12 for eight cells, two overall
rates and the positive/negative parts of the paired direct-minus-route gap.
Bonferroni protects this entire family at least95%; independent unit is task.
Pass requires all four cell lower bounds above the mode-specific minimum.
Any cell upper bound below minimum demonstrates a stratum failure of required
transfer; report which cell. It does not imply every stratum or overall fails.
Otherwise unresolved. Overall bounds are reported to distinguish broad failure
from a localized failure. Summarization validates full panel and dispatch.
