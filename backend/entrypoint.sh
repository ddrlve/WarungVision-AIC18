#!/bin/sh
# Fetches model weights from Hugging Face Hub into /models on first run, so
# `docker-compose up` alone brings up a working backend with no manual weight
# placement step (AIC MVP scope requires zero manual steps beyond docker
# compose up, see CLAUDE.md section 2).
#
# Skips the download if weights are already present, this also allows the
# usual manual/local-dev workflow described in models/README.md to keep
# working unchanged: drop detector.pt and encoder/ into ./models yourself
# and this script never touches the network.
set -e

if [ ! -f "/models/detector.pt" ] || [ ! -d "/models/encoder" ]; then
    if [ -z "$HF_REPO_ID" ]; then
        echo "ERROR: /models/detector.pt and/or /models/encoder are missing, and" >&2
        echo "HF_REPO_ID is not set, so weights cannot be auto-downloaded." >&2
        echo "Set HF_REPO_ID in docker-compose.yml, or place the weights manually" >&2
        echo "as described in models/README.md." >&2
        exit 1
    fi
    echo "Model weights not found in /models, downloading from Hugging Face Hub repo '${HF_REPO_ID}'..."
    huggingface-cli download "$HF_REPO_ID" --local-dir /models
    echo "Download complete."
fi

exec uvicorn app.main:app --host 0.0.0.0 --port 8000
