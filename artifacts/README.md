# artifacts/ (gitignored)

Heavy outputs. Each experiment README says exactly which paths here (or which Modal volume) hold its artifacts.

```
artifacts/
├── activations/<model-id>/<dataset-id>/<template>[-limitN-seedS].npz (+ .json)   shared cache, scripts/extract_activations.py
├── sft/<condition>-seed<k>/          LoRA adapters and resolved configs (local debug runs only)
└── <EXP-ID>/                         anything else an experiment produces
```

Override the location with `EVALAWARE_ARTIFACTS_DIR` in `.env`. Modal runs store adapters in the volume `evalaware-artifacts`.
