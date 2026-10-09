# Trainer image of the second DGX Spark (ADR-0021 addendum of 2026-10-10; owner answer Q1 = 1;
# pinned in dgx-spark-b.yaml after the build). The first Spark's recipe (trainer.Dockerfile) on
# the same pinned serving image, pulled by registry digest and tagged locally as
# evalaware/vllm-serve:pinned (the build checks that the tag resolves to the pinned id). Every
# `name==version` line of the first trainer's committed pip freeze (trainer-freeze.txt, copied
# into the build context) is a constraint, so pip installs the same versions or fails; the build
# also fails unless the resulting freeze equals the committed one line for line.
ARG BASE_IMAGE=evalaware/vllm-serve:pinned
FROM ${BASE_IMAGE}
COPY trainer-freeze.txt /tmp/trainer-freeze.txt
RUN grep -E '^[A-Za-z0-9_.-]+==' /tmp/trainer-freeze.txt > /tmp/constraints.txt \
 && pip install --no-cache-dir -c /tmp/constraints.txt \
      peft==0.21.0 trl==1.13.0 accelerate==1.15.0 datasets==5.0.1 \
 && pip freeze | sort > /opt/trainer-freeze.txt \
 && if ! cmp -s /opt/trainer-freeze.txt /tmp/trainer-freeze.txt; then \
      diff /tmp/trainer-freeze.txt /opt/trainer-freeze.txt; echo "freeze differs"; exit 1; fi \
 && rm /tmp/constraints.txt /tmp/trainer-freeze.txt
LABEL evalaware.role=trainer
ENTRYPOINT []
