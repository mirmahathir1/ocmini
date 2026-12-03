# Sandbox for gpt-js-agent. The agent runs every command as root with no permission
# checks, so this container is the only boundary between it and your machine.
#
# From the repo root:
#   docker build -t gpt-js-agent gpt-js-agent
#   docker run --rm -it \
#     -v "$PWD/gpt-js-agent/.openai_key:/app/.openai_key:ro" \
#     -v "$PWD/gpt-js-agent/workspace:/workspace" \
#     gpt-js-agent
#
# /workspace is bind-mounted to gpt-js-agent/workspace, so files the agent writes show
# up there on the host as they change, and survive the container.
FROM alpine:3.22

# nodejs runs the agent. python3 is only for the model: the system prompt tells it to
# use `python3 -c` for quick computations, as it can in gpt-agent's image.
RUN apk add --no-cache bash nodejs python3

COPY package.json main.js utils.js tools.js conversation.js /app/
COPY prompts/ /app/prompts/

WORKDIR /workspace
ENTRYPOINT ["node", "/app/main.js"]
