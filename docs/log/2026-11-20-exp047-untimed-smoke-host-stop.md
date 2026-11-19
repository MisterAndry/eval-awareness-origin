# EXP-047 untimed shape-only smoke host-memory stop

The [exact independent pre-use](2026-11-20-review-exp047-untimed-smoke-preuse.md)
admitted the ADR-0080 path on the existing dry receipt and material seal.
The live run at `a489ee3c682e49eaa41eb4d1a162c18862b4d3c6` exited 1
after 2,041.26 seconds. The host guard reported memory pressure, reserve
or swap. This combined error did not retain its trigger sample.

The stopped journal contains 674 complete groups, or 2,022 sequences,
of 6,066 scheduled. This includes the first checkpoint's synthetic
shape groups. The next checkpoint had begun loading. The worker
publishes the timing series only after all checkpoint groups complete.
There is no accepted smoke receipt or recoverable timing series.

- Archive: `artifacts/EXP-047/measured-v5-reference-custody-quota/smoke-untimed-stop-v1/`.
- Attempt SHA-256 `3b2b10157cc89860675a22a8802f291b8190b66d3bac88f7a1d6a910e30fd092`.
- Stop SHA-256 `867dbcba2dbd6119a46ea42f8185f2453fc05bc0b629166f2d831dc2721f7a9f`.
- Supervisor exit SHA-256 `042a5e831e018ba5583f4b3a110b7909fdae7a747576e5c1c4ef6646fd1d6f2e`.

The host returned to normal pressure after the worker exited. An
inert load/unload diagnostic reused the registered loader and all three
local checkpoint pins and called no forwards. It passed under the same
memory guards. The 454 samples recorded minimum host-available bytes
43,293,270,343, peak combined footprint 21,791,611,000 and peak combined
RSS 15,486,205,952. The host reported 48 swapout pages at both ends of
the diagnostic. All three loads reported 15,611,592,704 driver bytes
and all three unloads reached zero allocated tensor bytes. The
diagnostic did not reproduce the stop. Its JSONL digest is
`4f5e98c0579f52f2da5841f12098d9ff468a7f1437f1cfe9420468d90f6079e7`.

Use the owner's retry direction for one unchanged smoke on the now
stable host. Observe the original native counters independently in
scratch, under the original watchdog. Keep the accepted dry and
sealed bank, both smoke archives and all memory cutoffs. Apply the
original forecast only to a complete profile. No development or final
scoring occurred.
