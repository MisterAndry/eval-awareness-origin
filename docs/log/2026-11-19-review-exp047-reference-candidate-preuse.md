# EXP-047 reference candidate exact pre-use

**PASS** for the ADR-0073 outcome and ADR-0074 material chain at reviewed HEAD `4a3fe5c2798b2b284614881855f2bb192042954c`. Same Sol 6.2/high context as the original FIX; its actual available client preview matched. The verification completed
with exit 0. Reported usage 224128 input and 6087 output tokens.

Verification stdout:

```text
ca19a88e0aa163d64a34dbb54a170b36a4487441
4a3fe5c2798b2b284614881855f2bb192042954c
.......................................                                  [100%]
39 passed in 1.39s
```

Original admitted answer:

```json
{
  "verdict": "PASS",
  "review_head": "4a3fe5c2798b2b284614881855f2bb192042954c",
  "findings": [
    {
      "scope": "ADR-0073 early grammar gate",
      "status": "PASS",
      "detail": "The prior grammar-only verdict stands. The supplied checkpoint retains both selected author receipts and the independent grammar audit pin."
    },
    {
      "scope": "ADR-0074 physical journal staging",
      "status": "RESOLVED",
      "detail": "Staging checks the full destination path before copying, rejects a destination that aliases the source directory, and verifies that staged files are byte-identical copies with separate file identities. It rejects file symlinks and hardlinks to the original. The regression covers a directory symlink, a valid copy and resume, and a file hardlink."
    },
    {
      "scope": "ADR-0074 sealed author bindings",
      "status": "RESOLVED",
      "detail": "Seal production, tracked pointer publication, and measured admission now derive both aggregate author hashes from the ordered admitted prose and table receipts. The regression independently rejects mismatched input and output aggregates."
    },
    {
      "scope": "Same-context confirmation",
      "status": "PASS",
      "detail": "The verifier requires the preserved original FIX-BEFORE-USE journal and a PASS for this implementation head in the same reviewer context."
    }
  ],
  "evidence": [
    "The exact command ran once. The same process reported 39 passed in 1.39 seconds and exited 0.",
    "Checkout HEAD was ca19a88e0aa163d64a34dbb54a170b36a4487441. The command resolved the requested implementation head and found an empty diff across the scoped source, scripts, tests, configuration, and dependency files."
  ],
  "limits": [
    "This was a targeted pre-use confirmation. It did not execute live material roles, resource admission, development, or the conditional final.",
    "Service-side context and routing remain unknown. The independent review of actual full-chain outcomes remains outside this confirmation."
  ]
}
```

Journal SHA-256 `fcb456b1654c6ceb59a8c4c102190885b941f341467f751e9d209d57da8c0e35`. The initial review record preserves the original verdict and both findings.
