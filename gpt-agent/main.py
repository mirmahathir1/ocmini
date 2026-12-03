#!/usr/bin/env python3
"""gpt-agent: opencode's agent loop in one file, with a single `bash` tool.

Same request as opencode sends for OpenAI reasoning models, minus streaming: a
stateless Responses API call (store: false) that replays every reasoning item's
encrypted_content, function call, and function output on each request, looping
until a step ends without tool calls.

Usage:
  python3 gpt-agent/main.py

The API key is read from gpt-agent/.openai_key (gitignored).
"""

import json
import urllib.request

import conversation
import tools
import utils
from prompts.system_prompt import SYSTEM_PROMPT

key = utils.api_key()
tool_schemas = [tools.bash_tool()]


def step():
    """One provider turn: send the request, print the reply, return its output items."""
    body = {
        "model": "gpt-6-astra",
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
        "https://api.openai.com/v1/responses",
        data=json.dumps(body).encode(),
        headers={
            "authorization": f"Bearer {key}",
            "content-type": "application/json",
            "user-agent": "gpt-agent/0.1",
        },
        method="POST",
    )
    with urllib.request.urlopen(request) as r:
        response = json.load(r)

    items = response["output"]
    for item in items:
        if item["type"] == "reasoning":
            for part in item["summary"]:
                print(f"reasoning summary: {part['text']}\n")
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
    conversation.initialize_conversation(SYSTEM_PROMPT, utils.environment("gpt-6-astra"))
    while True:
        prompt = input("\n> ").strip()
        turn(prompt)


if __name__ == "__main__":
    print("opencode's agent loop started. Type a prompt and hit enter to run it. Ctrl-C to exit.")
    main()
