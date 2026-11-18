# EXP-047 ADR-0064 audit-only continuation stopped at transport

**Technical stop.** The single reviewed audit-only release ran at exact HEAD
`af0f8a0fe3a11a6028db0d008ec8424eacd67710` following the targeted pre-use
PASS at `d0fbf5436c1e4fad94dabb81ee3e92b68ae4f358`. Material release SHA-256
`b5051c62696e47f3619b5992ccfead605060e9fe56b93f5b385d4a2ec799e0ce`.
The durable worker returned exit 0 and a domain `technical-stop` in
872.722115 elapsed seconds. The CLI child failed on its second fallback call.

The worker reused the exact original author, full bank and both completed
Terra reader tracks through all 16 accepted journals. It verified the frozen
464-item fallback union and charged 18 historical material contexts. It
made two new Sol 6.2/medium fallback calls and no new author or primary
reader call. The separately recorded descriptive diagnostic remained separate.

The first clarified packet completed its journal and passed all 59 assigned
items under the original shape, labels, exact quote, sufficient evidence and
unresolved-issue checks. Zero rejected items were observed in that packet.
The same 59 source items in the original fallback packet had 32 guard
rejections. The clarification was drafted after the earlier observed stop.
This one-packet comparison is descriptive and does not isolate a prompt
effect or establish a pass across the full 464-item union.

The second call failed with `stream disconnected before completion: idle
timeout waiting for SSE` and terminal `turn.failed`. It has no completed
role process receipt, final response or reported usage. The exact domain
reason is `role transport failed; attempt spent`. The registered route
stopped at the first failed transport. No retry, third packet, custodian,
seal, dry run, resource smoke, development or scientific final occurred.

| Safe artifact | SHA-256 |
| --- | --- |
| First fallback journal | `07ff4eb89e9a480df59cce6493a235c5fa62c72f56ce7569aaec5c7f17698c2c` |
| Second fallback journal | `1e8299189f0b7ac0621906407573e57b68d353cb69d97f9a2a87fc8f9eec94bc` |
| Domain stop | `cc3e76c68d7dfbb3ba659c8b0d6a6f6e0d79f91e031c8b4a631e321ab4c05227` |
| Worker stdout | `e458b49f4efd46fb1c45ede71925a5075aa7a210533fe2d3c6c5fe19d9ae687b` |
| Supervisor exit | `a6121dab5922eb27da052d08ade341a8ed0d5301927c2cce20454769affb3773` |

The completed new turn reports 30291 input and 8546 output tokens. Any
second-call token use is unknown. The new worker charged 245.76 measured
user+system CPU seconds in the process tree, in addition to the conservative
historical debit of 1182.233588 seconds. Preserve the old final-material
custody, the separate unsealed continuation custody and its durable spent
marker. Actual-outcome review is required to close this technical stop.
