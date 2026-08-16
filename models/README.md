# models

Model weights trained on Kaggle. This folder is empty in git (see `.gitignore` at the repo
root); large files are distributed via a download link, not via commit.

## What must be here before running the backend

```
models/
  detector.pt   YOLOv8 weights fine-tuned on SKU-110K (see notebooks/)
  encoder/      encoder embedding checkpoint folder (config + weights, fine-tuned on RPC)
```

## How to get them

1. Run, or download the output of, the training notebooks in `notebooks/`.
2. Download the artifacts from the Kaggle notebook's Output panel.
3. Place `detector.pt` and the `encoder/` folder exactly as shown in the structure above.

This folder is mounted read-only to `/models` inside the backend container via a volume
mount in `docker-compose.yml`. Weights are loaded once at startup and never change during
runtime (see `CLAUDE.md` section 6 at the repo root).
