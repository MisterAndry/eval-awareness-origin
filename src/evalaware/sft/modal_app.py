"""Modal launcher for SFT runs (Stage 2+). Requires `uv sync --extra cloud` and `modal token new`.

Skeleton only: defines the image and the remote function signature so that the launch script
(scripts/run_sft.py --cloud) has a stable entry point. Fill in when Stage 2 starts. Budget rules:
AGENTS.md section 10 and docs/methods/compute.md.
"""

from __future__ import annotations


def build_app():  # noqa: ANN201 - modal types are optional
    try:
        import modal
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("install with `uv sync --extra cloud`") from exc

    app = modal.App("evalaware-sft")
    image = modal.Image.debian_slim(python_version="3.11").pip_install(
        "torch",
        "transformers",
        "datasets",
        "peft",
        "trl",
        "accelerate",
        "safetensors",
        "pyyaml",
        "numpy",
        "scipy",
        "scikit-learn",
        "pandas",
    )
    volume = modal.Volume.from_name("evalaware-artifacts", create_if_missing=True)

    @app.function(image=image, gpu="A100-80GB", timeout=6 * 3600, volumes={"/artifacts": volume})
    def train_remote(condition_id: str, seed: int, lora_r: int | None = None) -> str:
        """Run evalaware.sft.train.run_sft on the GPU and return the adapter path on the volume."""
        raise NotImplementedError("Stage 2")

    return app, train_remote
