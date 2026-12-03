#!/usr/bin/env bash
# Bonus 4 : inférence locale, sans compte ni clé d'API externe.
set -euo pipefail
MODEL="${DMR_MODEL:-ai/smollm2:360M-Q4_K_M}"
docker model version
docker model pull "$MODEL"
docker model run "$MODEL" 'Explain in one sentence what a Docker container is.'
