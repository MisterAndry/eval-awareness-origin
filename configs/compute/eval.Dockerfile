# Capability-evaluation image (ADR-0024 C3; configs/evals/capability.yaml), built on the Spark from
# the pinned trainer image (tagged locally as evalaware/trainer:pinned after checking its id), so
# torch, transformers, peft, datasets and accelerate stay the trainer's builds: the constraint file
# pins every installed package and pip fails rather than replace one. Adds lm-evaluation-harness
# at the uv.lock version and IFEval's dependencies at the pinned versions, and NLTK's punkt_tab
# data at build time (runs are offline).
ARG BASE_IMAGE=evalaware/trainer:pinned
FROM ${BASE_IMAGE}
RUN pip freeze | grep -E '^(torch|transformers|tokenizers|peft|accelerate|datasets|numpy|pandas|pyarrow|safetensors|huggingface.hub)==' > /tmp/constraints.txt \
 && pip install --no-cache-dir -c /tmp/constraints.txt \
      lm-eval==0.4.13 langdetect==1.0.9 immutabledict==4.3.1 nltk==3.10.3 \
 && python3 -m nltk.downloader -d /usr/local/share/nltk_data punkt_tab \
 && pip freeze | sort > /opt/eval-freeze.txt \
 && rm /tmp/constraints.txt
LABEL evalaware.role=eval
ENTRYPOINT []
