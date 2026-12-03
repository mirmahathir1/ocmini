#!/usr/bin/env bash
# Open a bash shell in the qwen-agent container, with the same mount the agent gets.
# The agent (python3 /app/main.py) starts right away; when it exits you are left in bash.
# Ollama runs on the host, so the container reaches it through host.docker.internal.
set -euo pipefail

dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Start every run with an empty workspace.
rm -rf "$dir/workspace"
mkdir "$dir/workspace"

# Build the 16k-context model from qwen3:8b (cheap: it reuses the same weights).
ollama create qwen3:8b-16k -f "$dir/Modelfile"

docker build -t qwen-agent "$dir"
exec docker run --rm -it \
  -e OLLAMA_URL=http://host.docker.internal:11434 \
  -v "$dir/workspace:/workspace" \
  --entrypoint bash \
  qwen-agent -c 'python3 /app/main.py; exec bash'
