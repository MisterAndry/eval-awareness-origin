"""evalaware: tools for studying where evaluation awareness in LLMs comes from.

Subpackages (contracts are documented in docs/methods/):
- data: test-set and SFT-data construction (loaders, splits, length matching, rewriting, budgets)
- activations: residual-stream extraction and on-disk cache
- probes: linear probes, controls, surface-feature baselines, checkpoint comparison
- blackbox: the Needham "is this an evaluation?" protocol (secondary metric)
- sft: the frozen LoRA-SFT recipe and Modal launcher
- evals: capability-degradation controls
- stats: AUROC, bootstrap, DeLong, FDR, seed aggregation
- utils: configs, paths, seeds, logging
"""

__version__ = "0.1.0"
