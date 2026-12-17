#!/usr/bin/env bash
# Create the console's own Ollama container, `acpgen-ollama` (R-OG-73.7).
#
# The models live in a Docker volume and survive the container. The port is bound to
# loopback only: Ollama has no authentication. Run it again to apply other settings.
#
#   OLLAMA_VOLUME    volume holding the models (default: acpgen-ollama, or the earlier
#                    paradous-hub-ollama when only that one exists)
#   OLLAMA_CONTEXT   context length asked of Ollama (default: 65536)
#   OLLAMA_FLASH     1 compresses the context cache (default), 0 leaves it as Ollama does
#   OLLAMA_MEMORY / OLLAMA_CPUS   limits of the container (default: none)
set -eu

NAME=acpgen-ollama
IMAGE=ollama/ollama:0.40.21
VOLUME=${OLLAMA_VOLUME:-acpgen-ollama}
if [ -z "${OLLAMA_VOLUME:-}" ] && ! docker volume inspect acpgen-ollama >/dev/null 2>&1 \
        && docker volume inspect paradous-hub-ollama >/dev/null 2>&1; then
    VOLUME=paradous-hub-ollama
fi
CONTEXT=${OLLAMA_CONTEXT:-65536}

settings=(-e "OLLAMA_CONTEXT_LENGTH=$CONTEXT" -e OLLAMA_NUM_PARALLEL=1)
if [ "${OLLAMA_FLASH:-1}" = 1 ]; then
    settings+=(-e OLLAMA_FLASH_ATTENTION=1 -e OLLAMA_KV_CACHE_TYPE=q8_0)
fi
limits=()
[ -n "${OLLAMA_MEMORY:-}" ] && limits+=(--memory "$OLLAMA_MEMORY")
[ -n "${OLLAMA_CPUS:-}" ] && limits+=(--cpus "$OLLAMA_CPUS")
gpu=()
if docker info --format '{{json .DiscoveredDevices}}' 2>/dev/null | grep -q 'nvidia.com/gpu=all'; then
    gpu=(--device nvidia.com/gpu=all)
fi

if docker inspect "$NAME" >/dev/null 2>&1; then
    docker rm -f "$NAME" >/dev/null
fi
docker run -d --name "$NAME" --restart unless-stopped \
    "${gpu[@]}" "${limits[@]}" "${settings[@]}" \
    -v "$VOLUME:/root/.ollama" -p 127.0.0.1:11434:11434 "$IMAGE" >/dev/null
echo "$NAME started: context $CONTEXT, models in volume $VOLUME."
