# EXP-047 resource pass stopped on Darwin process-memory counters

The [confirmed native telemetry release](2026-11-19-review-exp047-resource-telemetry-preuse.md)
ran at `7d8dbce`. It used the same seal, native host values and the owner's
removal of the per-sample acquisition cutoff. The child began writing the
model-free final synthetic streams. The process-memory check then raised
`invalid Darwin process memory counters`. The attempt reported a technical
stop with supervisor exit 0 after 34.42 wall and 23.08 local CPU seconds.
No ceiling-exceeded event or complete dry receipt was observed.

An inert memory-allocation worker exposed 12 positive current counters
above the reported peak, with a largest difference of one 16,384-byte
page. It also recorded two incomplete samples. These diagnostics establish
that the two legitimate Darwin counters can disagree. The original stop
record did not retain its field values.

Charge the larger of current and reported peak. Require a valid RSS and
at least one positive footprint. Treat a genuinely incomplete sample as
unavailable telemetry, using the watchdog's existing graceful-exit rule.
The owner authorized an increase in the memory limit only if safe. No
memory ceiling was the current trigger, so the 40 GiB process limits and
16 GiB host reserve apply. The original scientific resource gates apply.

The failed scratch is retained as
`resources-reference-custody-quota-telemetry-stop-v3` with stop SHA-256
`c8ff10fef8e7d95783a916f52b5211989da88651185ee444a7778b52bd46fc6b`.
Supervisor exit SHA-256
`e234bc90adb0753a477edbe217b2eabc61b605059fcb33894a761d858f2af143`.
Charge 1,051 rounded seconds across the three unaccepted dry attempts.
