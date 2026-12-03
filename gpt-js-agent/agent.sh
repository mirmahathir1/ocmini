#!/usr/bin/env bash
# Open a bash shell in the gpt-js-agent container, with the same mounts the agent gets.
# The agent (node /app/main.js) starts right away; when it exits you are left in bash.
set -euo pipefail

dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# Start every run with an empty workspace.
rm -rf "$dir/workspace"
mkdir "$dir/workspace"
docker build -t gpt-js-agent "$dir"
exec docker run --rm -it \
  -v "$dir/.openai_key:/app/.openai_key:ro" \
  -v "$dir/workspace:/workspace" \
  --entrypoint bash \
  gpt-js-agent -c 'node /app/main.js; exec bash'
