#!/usr/bin/env python3
"""qwen-agent: gpt-agent's agent loop, pointed at qwen3 running locally in Ollama.

Same request as opencode sends for OpenAI reasoning models, minus streaming: a
stateless Responses API call (store: false) that replays every reasoning item,
function call, and function output on each request, looping until a step ends
without tool calls. Ollama serves the Responses API at /v1/responses; its
reasoning items carry qwen3's plain thinking text where OpenAI puts encrypted
reasoning, so they replay the same way.

Usage (Ollama running, and qwen3:8b-16k created from ./Modelfile):
  python3 qwen-agent/main.py

OLLAMA_URL overrides the server address (default http://localhost:11434).
"""

import json
import os
import urllib.request

import conversation
import tools
import utils
from prompts.system_prompt import SYSTEM_PROMPT

MODEL = "qwen3:8b-16k"
URL = os.environ.get("OLLAMA_URL", "http://localhost:11434") + "/v1/responses"
tool_schemas = [tools.bash_tool()]


def step():
    """One provider turn: send the request, print the reply, return its output items."""
    body = {
        "model": MODEL,
        "input": conversation.items,
        "max_output_tokens": 32000,
        "store": False,
        "include": ["reasoning.encrypted_content"],
        "reasoning": {"effort": "medium", "summary": "auto"},
        "text": {"verbosity": "low"},
        "tools": tool_schemas,
        "tool_choice": "auto",
    }
    request = urllib.request.Request(
        URL,
        data=json.dumps(body).encode(),
        headers={
            "content-type": "application/json",
            "user-agent": "qwen-agent/0.1",
        },
        method="POST",
    )
    with urllib.request.urlopen(request) as r:
        response = json.load(r)

    items = response["output"]
    for item in items:
        if item["type"] == "reasoning":
            for part in item["summary"]:
                print(f"thinking: {part['text']}\n")
        elif item["type"] == "message":
            print("".join(part["text"] for part in item["content"]))
    return items


def turn(prompt):
    """Run steps until the model answers without calling a tool, like opencode's session loop."""
    conversation.add_user_prompt(prompt)
    while True:
        # Send the whole conversation so far to the model and get back its reply items:
        # reasoning, text, and any bash calls it wants run before it answers.
        model_outputs = step()
        # The reply goes in first, so each tool output lands after the call it answers.
        conversation.add_model_output(model_outputs)
        # Pick out the tool calls the model wants run.
        tool_calls = [item for item in model_outputs if item["type"] == "function_call"]
        for tool_call in tool_calls:
            print(f"$ {json.loads(tool_call['arguments'])['command']}")
            tool_output = tools.call_tool(tool_call)
            print(tool_output)
            conversation.add_tool_output(tool_call, tool_output)
        # No tool calls means the model has given its final answer, so the turn is over.
        if not tool_calls:
            return


def main():
    conversation.initialize_conversation(SYSTEM_PROMPT, utils.environment(MODEL))
    while True:
        prompt = input("\n> ").strip()
        turn(prompt)


if __name__ == "__main__":
    print("qwen-agent started. Type a prompt and hit enter to run it. Ctrl-C to exit.")
    main()
