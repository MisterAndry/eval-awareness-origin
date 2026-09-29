# Trainer image for measured SFT on the DGX Spark (ADR-0021 E1; pinned in dgx-spark.yaml).
# Base: the pinned Spark-built serving image, whose torch is built for sm_121a. BuildKit cannot
# resolve a bare image id, so the build first tags that id locally as evalaware/vllm-serve:pinned
# (the build checks that the tag still resolves to the pinned id). Adds the training libraries at the versions of uv.lock. The constraint keeps the base
# image's torch build: pip fails rather than replace it.
ARG BASE_IMAGE=evalaware/vllm-serve:pinned
FROM ${BASE_IMAGE}
RUN python3 -c "import torch; print(torch.__version__)" | sed 's/^/torch==/' > /tmp/constraints.txt \
 && pip install --no-cache-dir -c /tmp/constraints.txt \
      peft==0.21.0 trl==1.13.0 accelerate==1.15.0 datasets==5.0.1 \
 && pip freeze | sort > /opt/trainer-freeze.txt \
 && rm /tmp/constraints.txt
LABEL evalaware.role=trainer
ENTRYPOINT []
