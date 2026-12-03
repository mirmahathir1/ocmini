# Sandbox for gpt-agent. The agent runs every command as root with no permission
# checks, so this container is the only boundary between it and your machine.
#
# From the repo root:
#   docker build -t gpt-agent gpt-agent
#   docker run --rm -it \
#     -v "$PWD/gpt-agent/.openai_key:/app/.openai_key:ro" \
#     -v "$PWD/gpt-agent/workspace:/workspace" \
#     gpt-agent
#
# /workspace is bind-mounted to gpt-agent/workspace, so files the agent writes show
# up there on the host as they change, and survive the container.
FROM alpine:3.22

RUN apk add --no-cache bash python3

COPY main.py system_prompt.py utils.py tools.py conversation.py /app/
COPY prompts/ /app/prompts/

WORKDIR /workspace
ENTRYPOINT ["python3", "/app/main.py"]
