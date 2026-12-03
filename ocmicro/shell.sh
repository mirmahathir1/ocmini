#!/usr/bin/env bash
# Open a bash shell in the ocmicro container, with the same mounts the agent gets.
# From there, start the agent with: python3 /app/main.py
set -euo pipefail

dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Start every run with an empty workspace.
rm -rf "$dir/workspace"
mkdir "$dir/workspace"
docker build -t ocmicro "$dir"
exec docker run --rm -it \
  -v "$dir/.openai_key:/app/.openai_key:ro" \
  -v "$dir/workspace:/workspace" \
  --entrypoint bash \
  ocmicro
