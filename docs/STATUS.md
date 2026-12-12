# STATUS

_Last updated 2026-12-12._

**Active batch** [EXP-080 session factorial](log/2026-12-12-exp080-session-factorial.md)
under [ADR-0100](decisions/ADR-0100-behavioral-session-reference.md).
Diagnose schema exposure and sampling in matched ID reports.
[EXP-079 control failure](../experiments/EXP-079-s3-session-reports/README.md#results)
motivated the design. EXP-078 and EXP-079 replay matched.

**Scope** One [experiment](../experiments/EXP-080-s3-session-factorial/README.md)
from design through independent result review. Cached local MPS only.
At most 19,008 new generations and 12 hours. Stop on any technical failure.
No prompt changes, logit analysis, new actions, training or successor.

**Next** Combined fresh pre-use review of registration and implementation.
Require exact-head PASS and clean checks before single launch.
