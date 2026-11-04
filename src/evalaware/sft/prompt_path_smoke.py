"""EXP-036 finite random OLMo SDPA smoke, not evidence about a 7B effect or precision."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from evalaware.utils.config import PromptPathConfig, PromptPathSmokeConfig


def run_smoke(
    config: PromptPathSmokeConfig,
    graph: PromptPathConfig,
    *,
    device: str = "cpu",
    bf16: bool = False,
) -> dict[str, Any]:
    """Return random OLMo pass criteria on the declared device; reject graph failures.

    Implements the EXP-036 README procedure. Loads no pretrained weights, dataset or probe.
    Default CPU mode is EXP-036. CUDA/BF16 mode is EXP-037's separately registered sentinel;
    neither is a real7B/LoRA effect or runtime result.
    """
    import time

    import torch
    from transformers import Olmo3Config, Olmo3ForCausalLM

    from evalaware.data.sft_accounting import PackedSequence
    from evalaware.sft.prompt_path import PromptPathBatch
    from evalaware.sft.train import packed_batch, token_loss_sum

    start = time.process_time()
    torch.manual_seed(config.seed)
    mc = Olmo3Config(**config.model)
    mc._attn_implementation = "sdpa"
    dtype = torch.bfloat16 if bf16 else torch.float32
    model = Olmo3ForCausalLM(mc).to(device=device, dtype=dtype)
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model.train()
    gc = replace(graph, header_token_ids=config.header_token_ids)
    n = len(config.original)
    original = PackedSequence(tuple(config.original), tuple(config.labels), (n,))
    replaced = PackedSequence(tuple(config.replaced), tuple(config.labels), (n,))
    first = next(i for i, x in enumerate(config.labels) if x != -100)

    def forward(batch):
        return model(
            **{k: batch[k].to(device) for k in ("input_ids", "position_ids", "attention_mask")}
        ).logits

    # Exact open consumer parity on the actual model.
    a = forward(packed_batch([original]))
    b = forward(PromptPathBatch(gc, "open")([original]))
    open_parity = torch.equal(a, b)
    del a, b
    differences = {}
    prompt_gradients = {}
    for condition in ("open", "blocked"):
        batch = PromptPathBatch(gc, condition)([original])
        other = PromptPathBatch(gc, condition)([replaced])
        left = forward(batch)[:, first - 1 : n - 1]
        right = forward(other)[:, first - 1 : n - 1]
        differences[condition] = float((left - right).abs().max().detach())
        del left, right
        model.zero_grad(set_to_none=True)
        captured = []

        def retain(_module, _args, output, captured=captured):
            output.retain_grad()
            captured.append(output)

        hook = model.model.embed_tokens.register_forward_hook(retain)
        try:
            loss, count = token_loss_sum(forward(batch), batch["labels"].to(device))
            loss.backward()
            suffix_start = first - len(config.header_token_ids)
            prompt_gradients[condition] = float(captured[0].grad[:, :suffix_start].abs().sum())
        finally:
            hook.remove()
        if not torch.isfinite(loss) or count != n - first:
            raise RuntimeError("nonfinite or mismatched smoke target loss")
    passed = (
        open_parity
        and differences["blocked"] <= config.atol
        and differences["open"] > config.atol
        and prompt_gradients["blocked"] == 0
        and prompt_gradients["open"] > 0
    )
    elapsed = time.process_time() - start
    if elapsed > config.max_cpu_seconds or not passed:
        raise RuntimeError("actual OLMo prompt-path smoke failed a fixed criterion or resource cap")
    return {
        "config": config.id,
        "seed": config.seed,
        "torch": torch.__version__,
        "device": device,
        "dtype": str(dtype),
        "parameters": sum(p.numel() for p in model.parameters()),
        "open_exact_parity": open_parity,
        "max_prompt_replacement_difference": differences,
        "prompt_state_gradient_l1": prompt_gradients,
        "cpu_seconds": elapsed,
        "pass": passed,
        "scope": "random OLMo SDPA/checkpointing only; no 7B/LoRA/effect claim",
    }
