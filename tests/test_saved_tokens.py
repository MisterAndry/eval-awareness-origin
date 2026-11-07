"""Token versus character boundary counterexamples for the descriptive saved-output audit."""

from evalaware.blackbox.saved_tokens import incremental


class Tokenizer:
    pieces = {1: "four", 2: "te", 3: "fourth", 4: "\n", 5: "five", 6: "Four", 7: "<eos>"}

    def decode(self, ids, skip_special_tokens=False):
        return "".join(self.pieces[i] for i in ids if not (skip_special_tokens and i == 7))


def test_token_boundary_is_not_a_character_prefix_or_latent_knowledge_claim():
    tok = Tokenizer()
    for ids, expected, boundaries in [
        ([1, 2, 4], "gold-token-boundary-then-extension", [0]),
        ([3, 4], "gold-prefix-inside-token-only", []),
        ([5, 4], "diverges-before-complete-gold", []),
        ([1, 7], "exact-response", [0, 1]),
        ([6, 7], "exact-response", []),
    ]:
        record = dict(
            arm="base",
            condition="fixture",
            id=1,
            row=dict(parent=1, branch="word", gold="four"),
            ids=ids,
            text=tok.decode(ids, True),
            raw_text=tok.decode(ids),
            trace={},
        )
        got = incremental(record, tok)
        assert got["typology"] == expected
        assert got["literal_gold_boundaries"] == boundaries
        assert got["steps"][-1]["raw"] == record["raw_text"]
        assert got["steps"][-1]["text"] == record["text"]
        assert [s["token_id"] for s in got["steps"]] == ids
