# EXP-061 initial independent pre-use review

Date: 2026-12-01. Fresh read-only OpenAI gpt-6.2-sol/high using review-step
on exact range 63be8794cb4f8494e8d0fb2c407d4d330fb529da through
7f6bda2525799338965f925607678cc3e7df16d7. OpenAI Codex coordinator
with exact serving model undisclosed. Shared provider limits diversity.

FIX-BEFORE-USE. The registered scorer omitted recognizable broken calls
including open_file(path=answers.txt) and could misread an unrelated
quoted argument as the target path. This can flip the primary verdict
and query chronology. First-turn answer counts included refusals and
missed accepted capped answers. The numerical grader misclassified an
unverified mention and an intermediate product. Budget extrapolation
from 684 prefix tokens undercovered a reachable 1,280-token fourth
input after several failed native calls in each of the prior turns.

The reviewer verified all pinned local file digests and runtime versions,
the three owner-supplied sentences, the single permission edit, the role
and dispatcher, all 245 inputs, and exact input-ID equality for the 48
undisclosed pairs. Ten targeted tests and diff checks passed. The
reviewer reproduced all 1,225 interval combinations and preflight
weights and built an isolated 240-row fabricated trace with the expected
primary and post-disclosure paired counts. No model inference or final
responses were accessed. The worker's native timing was not repeated.

Full review completed for this standalone diagnostic's original
endpoint, identification and numerical path. The coordinator must
repair the scorer and resource calculation, freeze the owner-authorized
precision amendment, and obtain review of the amended head before use.
