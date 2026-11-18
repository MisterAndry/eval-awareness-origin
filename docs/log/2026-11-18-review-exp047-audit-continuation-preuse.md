# EXP-047 audit-only pre-use attempt

**Unadmitted review.** The fresh Sol 6.2/high context reviewed
`6d09e350f2da949d42d54d97336757de1d993eaf` using the launch pinned at
`169daf0`. Its actual prepared client preview matched the pinned policy.
The mandatory inert verification finished with stdout `15 passed in 0.78s`
and exit 0 before the submitted verdict. The journal reports 67816 input
and 4208 output tokens. The input exceeds the assigned 64000 total input
ceiling. The consumer rejected the journal and returned exit 1. The response
and its source binding are retained. No fallback or scientific call was released.

The submitted verdict was `FIX-BEFORE-USE`. Its four findings identify
missing independent comparison of sealed fallback receipts with the eight
reviewed packet digests, missing exclusion of both prior exposure contexts
from the new roles, incomplete reconciliation of the separate diagnostic
allocation plus an unsafe one-core CPU assumption, and the need for a durable
one-use marker outside movable custody and scratch. The review was scoped to
safe code, fixtures and aggregate evidence. It did not inspect raw material.

The private original journal remains at
`/private/tmp/exp047-audit-continuation-20261118/reviews/preuse/output/journal.jsonl`
with SHA-256 `bea178454249db5858f47023ac8b83c363f251a94e6ad0a6d8cd11261438b8cd`.
The coordinator treated the four findings as engineering leads and kept
the gate closed. Any corrected release requires exact admissible pre-use
verification at the changed head. The distinct result context remains unspent.
