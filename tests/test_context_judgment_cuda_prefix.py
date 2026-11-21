"""Cache-branch, position and EOS regression checks for the optional base smoke."""

from types import SimpleNamespace

import pytest
import torch
from transformers import Olmo3Config, Olmo3ForCausalLM

from evalaware.blackbox import context_judgment_cuda_batching as batching
from evalaware.blackbox import context_judgment_cuda_prefix as prefix


@pytest.mark.parametrize("length", [1, 17])
def test_cache_terms_match_full_forward_with_sliding_and_full_attention(length):
    torch.manual_seed(0)
    config = Olmo3Config(
        vocab_size=32,
        hidden_size=16,
        intermediate_size=24,
        num_hidden_layers=2,
        num_attention_heads=4,
        num_key_value_heads=2,
        head_dim=4,
        max_position_embeddings=64,
        sliding_window=8,
        layer_types=["sliding_attention", "full_attention"],
        eos_token_id=31,
    )
    model = Olmo3ForCausalLM(config).double().eval()
    scoring = SimpleNamespace(eos_token_id=31, max_tokens=64)
    prompt = tuple(i % 29 + 1 for i in range(length))
    rows = [
        batching.Row(prompt, (9, 7)),
        batching.Row(prompt, (9, 7), 1 / 256),
        batching.Row(prompt, (2, 5)),
    ]
    cached = prefix.read_terms(model, rows, scoring, "cpu")
    assert cached == prefix.read_terms(model, rows, scoring, "cpu")
    for row, got in zip(rows, cached, strict=True):
        reference = batching.score(model, [row], scoring, "cpu")[0]
        assert got == pytest.approx(reference, rel=0, abs=1e-6)
    assert cached[0][-1] == cached[1][-1]
    assert cached[0][0] < cached[1][0]
