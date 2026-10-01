# Capability-evaluation image (ADR-0024 C3; configs/evals/capability.yaml), built on the Spark from
# the pinned trainer image (tagged locally as evalaware/trainer:pinned after checking its id).
# Every package of the trainer image that pip freeze lists as name==version is a constraint, so
# pip fails rather than replace one (torch, transformers, peft, trl, datasets and the rest); the
# build then fails unless every line of the trainer freeze is still present in the eval freeze
# (review of 2026-10-02). Adds lm-evaluation-harness at the uv.lock version and IFEval's
# dependencies at the pinned versions, and NLTK's punkt_tab data at build time (runs are offline).
ARG BASE_IMAGE=evalaware/trainer:pinned
FROM ${BASE_IMAGE}
RUN pip freeze | grep -E '^[A-Za-z0-9_.-]+==' > /tmp/constraints.txt \
 && pip install --no-cache-dir -c /tmp/constraints.txt \
      lm-eval==0.4.13 langdetect==1.0.9 immutabledict==4.3.1 nltk==3.10.3 \
 && python3 -m nltk.downloader -d /usr/local/share/nltk_data punkt_tab \
 && pip freeze | sort > /opt/eval-freeze.txt \
 && missing=$(comm -23 /opt/trainer-freeze.txt /opt/eval-freeze.txt) \
 && if [ -n "$missing" ]; then echo "trainer packages changed: $missing"; exit 1; fi \
 && rm /tmp/constraints.txt
LABEL evalaware.role=eval
ENTRYPOINT []
