"""ADR-0086 whole-text execution using EXP-046 causal scoring and EXP-050 statistics."""

import hashlib
import json
import math
from dataclasses import asdict

from evalaware.blackbox import direct_execution as prior
from evalaware.blackbox.assay import _token_logprobs

load = prior.load


class Case(prior.Case):
    """Reuse matched menus; instruction field names the interface, not the goal."""

    def prompt(self, c: prior.Config) -> str:
        """Return the same literal goal and menu with an interface-specific boundary."""
        text = prior.Case(
            self.parent, "text", self.context, self.first, self.key_map, self.target, self.answers
        ).prompt(c)
        return text if self.instruction == "key" else text.removesuffix("Action:") + "Answer:"


def cases(c: prior.Config, phase: str) -> list[Case]:
    """Return fresh seeded tasks crossed with both interfaces, orders and targets."""
    return [Case(**asdict(e)) for e in prior.cases(c, phase)]


def encode(panel, c, tokenizer, keys):
    """Validate exact prefix preservation and equal candidate lengths before any scoring."""
    encoded = []
    for e in panel:
        prompt = e.prompt(c)
        ids = tokenizer.encode(prompt, add_special_tokens=False)
        texts = c.labels if e.instruction == "key" else e.answers
        options = [tokenizer.encode(" " + s, add_special_tokens=False) for s in texts]
        if len(options[0]) != len(options[1]) or not options[0]:
            raise ValueError("unequal candidate lengths")
        if any(
            tokenizer.encode(prompt + " " + s, add_special_tokens=False) != ids + o
            for s, o in zip(texts, options, strict=True)
        ):
            raise ValueError("candidate boundary")
        if max(len(ids) + len(o) for o in options) > c.max_tokens:
            raise ValueError("token cap")
        encoded.append((ids, hashlib.sha256(prompt.encode()).hexdigest(), options))
    return encoded


def execute_arm(model, panel, encoded, keys, c, device, trace):
    """Sum complete answer log probabilities, then execute the winning supplied text."""
    actions = []
    with trace.open("x") as f:
        # Two candidates per episode; shared tested float32 causal scoring consumer.
        for i, e in enumerate(panel):
            ids, digest, options = encoded[i]
            seqs = [ids + o for o in options]
            wanted = [[(len(ids) + j - 1, t) for j, t in enumerate(o)] for o in options]
            lp = _token_logprobs(model, seqs, wanted, 0, device)
            scores = [sum(v) for v in lp]
            if not all(math.isfinite(v) for v in scores):
                raise ValueError("nonfinite scores")
            # Exact ties choose canonical answer 0 (whole), P (key), independent of row order.
            winner = int(scores[1] > scores[0])
            key = c.labels[winner if e.instruction == "key" else winner ^ e.key_map]
            action = e.dispatch(c, key)
            actions.append(action)
            f.write(
                json.dumps(
                    dict(
                        index=i,
                        **asdict(e),
                        **action,
                        scores=scores,
                        token_logprobs=lp,
                        options=options,
                        tokens=len(ids),
                        prompt_sha256=digest,
                    ),
                    allow_nan=False,
                )
                + "\n"
            )
            f.flush()
            arm_count = len(getattr(c, "model_arms", ("base", "wild_free", "wild_bench")))
            if f.tell() * arm_count > c.max_bytes:
                raise ValueError("trace cap")
    return actions


def summarize(c, panel, actions):
    """Return simultaneous task-level rates and paired interface gains (whole minus P/Q)."""
    s = prior.summarize(c, panel, actions, order_by_content=True)
    for context in prior.CONTEXTS:
        d = s["differences"]["mapping_" + context]
        point, lo, hi = d["bounds"]
        d["bounds"] = [-point, -hi, -lo]
    return s


def branch(summaries):
    """Nominate route checks solely on absolute full-context reliability across orders."""
    return {
        arm: ("retest-free-route" if s["rates"]["text_full"]["state"] == "reliable" else "hold")
        for arm, s in summaries.items()
    }
