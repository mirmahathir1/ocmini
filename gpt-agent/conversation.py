"""The conversation sent to the model on every request.

With store: false the server keeps nothing between requests, so this array is the
whole conversation: the developer prompt, each user prompt, everything the model
returned, and every tool output.
"""

items = []


def initialize_conversation(system, environment):
    """Start over with just the developer prompt: the system prompt plus environment details."""
    items.clear()
    items.append({"role": "developer", "content": system + "\n" + environment})


def add_user_prompt(prompt):
    items.append({"role": "user", "content": [{"type": "input_text", "text": prompt}]})


def add_model_output(output):
    r"""Add the model's output items, in the shape they are sent back in.

    `output` is the response's "output" list. It holds three item types, for example:

        [
            {
                "id": "rs_0a1b2c",
                "type": "reasoning",
                "encrypted_content": "gAAAAABo...",
                "summary": [{"type": "summary_text", "text": "Listing the files to find the tests."}]
            },
            {
                "id": "fc_0a1b2c",
                "type": "function_call",
                "status": "completed",
                "call_id": "call_0a1b2c",
                "name": "bash",
                "arguments": "{\"command\": \"ls\", \"workdir\": \"/workspace\"}"
            },
            {
                "id": "msg_0a1b2c",
                "type": "message",
                "status": "completed",
                "role": "assistant",
                "content": [{"type": "output_text", "annotations": [], "logprobs": [], "text": "The tests are in tests/."}]
            }
        ]

    and is added to the conversation as:

        [
            {"type": "reasoning", "encrypted_content": "gAAAAABo...", "summary": [{"type": "summary_text", "text": "Listing the files to find the tests."}]},
            {"type": "function_call", "call_id": "call_0a1b2c", "name": "bash", "arguments": "{\"command\": \"ls\", \"workdir\": \"/workspace\"}"},
            {"role": "assistant", "content": [{"type": "output_text", "text": "The tests are in tests/."}]}
        ]

    Real replies usually have an empty "summary", and a reply that ends the turn has
    no function_call.
    """
    # store: false means the server keeps nothing, so each output item is sent back
    # in the shape opencode's AI SDK uses, without server-side ids.
    for item in output:
        if item["type"] == "reasoning":
            items.append({"type": "reasoning", "encrypted_content": item["encrypted_content"], "summary": item["summary"]})
        elif item["type"] == "function_call":
            items.append({"type": "function_call", "call_id": item["call_id"], "name": item["name"], "arguments": item["arguments"]})
        else:
            # The only other item type is the model's message.
            text = "".join(part["text"] for part in item["content"])
            items.append({"role": "assistant", "content": [{"type": "output_text", "text": text}]})


def add_tool_output(call, output):
    """Add a tool call's output, paired with the call it answers."""
    items.append({"type": "function_call_output", "call_id": call["call_id"], "output": output})
