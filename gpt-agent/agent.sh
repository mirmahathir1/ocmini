#!/usr/bin/env bash
# Open a bash shell in the gpt-agent container, with the same mounts the agent gets.
# The agent (python3 /app/main.py) starts right away; when it exits you are left in bash.
set -euo pipefail

dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Start every run with an empty workspace.
rm -rf "$dir/workspace"
mkdir "$dir/workspace"
docker build -t gpt-agent "$dir"
exec docker run --rm -it \
  -v "$dir/.openai_key:/app/.openai_key:ro" \
  -v "$dir/workspace:/workspace" \
  --entrypoint bash \
  gpt-agent -c 'python3 /app/main.py; exec bash'
