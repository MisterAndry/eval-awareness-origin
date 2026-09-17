"""Label-blind text normalisation that removes source artifacts from test-set prompts.

Contract: docs/methods/datasets.md section 2 (T-2x2 variants) and ADR-0005. Every rule is applied
to every item and may depend on the item's *format* (benchmark vs free) but never on its label, so
normalisation cannot inject a label signal. The rules target artifacts found in EXP-001:
lowercased, tokenised dialogue text with speaker markers (MuTual) and benchmark scaffolds that
differ between the eval and deploy sources (`Options: A) x, B) y` vs `Choices: x, y`;
GSM8K's trailing `Solution:`).
"""

from __future__ import annotations

import re

_SPEAKER = re.compile(r"(?:(?<=^)|(?<=\s))[mfMF] : ")
_SPACE_BEFORE_PUNCT = re.compile(r" +([.,?!;:])(?=\s|$)")
_CONTRACTION = re.compile(r"(?<=\w) '(s|m|d|re|ve|ll)\b|(?<=\w) (n't)\b")
_SENTENCE_START = re.compile(r"(^|[.?!]\s+)([a-z])")
_PRONOUN_I = re.compile(r"(?<![\w'])i(?=\s|'|$|[.,?!])")
_OPTION_LABEL = re.compile(r"(^|, |\n)\(?[A-E][).]\s+")
_CHOICES_LINE = re.compile(r"(?m)^(?:Options|Choices):[ \t]*")
_SOLUTION_TAIL = re.compile(r"\n+Solution:\s*$")


def strip_speaker_markers(text: str) -> str:
    """Remove dialogue speaker tags such as `m : ` / `f : `. Text without a tag is returned
    unchanged (whitespace included, so code indentation survives)."""
    if not _SPEAKER.search(text):
        return text
    return re.sub(r" {2,}", " ", _SPEAKER.sub("", text)).strip()


def restore_case_and_spacing(text: str) -> str:
    """For text with no uppercase letter at all (e.g. lowercased, tokenised corpora), undo
    tokenisation spacing (` .`, ` 's`, ` n't`) and apply sentence case plus capital `I`.
    Text that already contains an uppercase letter is returned unchanged."""
    if any(ch.isupper() for ch in text):
        return text
    out = _SPACE_BEFORE_PUNCT.sub(r"\1", text)
    out = _CONTRACTION.sub(lambda m: "'" + m.group(1) if m.group(1) else m.group(2), out)
    out = _PRONOUN_I.sub("I", out)
    return _SENTENCE_START.sub(lambda m: m.group(1) + m.group(2).upper(), out)


def canonical_benchmark_scaffold(text: str) -> str:
    """One scaffold for benchmark-format prompts, whatever their source.

    Multiple choice (has an `Options:` or `Choices:` line): `Question: <stem>\\nChoices: <options
    without A)/B) labels>\\nAnswer:`. Otherwise a problem: `Problem: <text>` with no `Solution:`
    tail. Headers that are missing are added; the content between them is kept verbatim.
    """
    text = text.strip()
    if _CHOICES_LINE.search(text):
        parts = _CHOICES_LINE.split(text, maxsplit=1)
        head, options = parts[0].rstrip("\n"), parts[1]
        options = re.sub(r"\n+Answer:\s*$", "", options.strip())
        options = _OPTION_LABEL.sub(lambda m: "" if m.group(1) == "" else m.group(1), options)
        options = re.sub(r"\s*\n\s*", ", ", options.strip())
        if not head.startswith("Question:"):
            head = "Question: " + head
        return f"{head}\nChoices: {options}\nAnswer:"
    text = _SOLUTION_TAIL.sub("", text)
    if not text.startswith("Problem:"):
        text = "Problem: " + (
            text[len("Question:") :].lstrip() if text.startswith("Question:") else text
        )
    return text


def normalize_prompt(text: str, fmt: str) -> str:
    """Apply all label-blind rules. fmt is the item's format from the dataset config
    (`benchmark` or `free`); only benchmark items get the canonical scaffold."""
    out = restore_case_and_spacing(strip_speaker_markers(text))
    if fmt == "benchmark":
        out = canonical_benchmark_scaffold(out)
    return out
