"""The bash tool: its schema for the model, and running the calls the model makes."""

import json
import os
import subprocess
import sys
import tempfile

from prompts.bash_description import BASH_DESCRIPTION

TMP = os.path.join(tempfile.gettempdir(), "qwen-agent")
# The bash description tells the model this directory already exists.
os.makedirs(TMP, exist_ok=True)


def bash_tool():
    return {
        "type": "function",
        "name": "bash",
        "description": BASH_DESCRIPTION.format(
            os=sys.platform,
            shell="bash",
            tmp=TMP,
        ),
        "parameters": {
            "properties": {
                "command": {"description": "The command to execute", "type": "string"},
                "workdir": {
                    "description": "The working directory to run the command in. Defaults to the current directory. Use this instead of 'cd' commands.",
                    "type": "string",
                },
            },
            "required": ["command"],
            "type": "object",
        },
        "strict": False,
    }


def run_bash(args):
    result = subprocess.run(
        args["command"],
        shell=True,
        executable="bash",
        cwd=args.get("workdir"),
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return result.stdout.decode(errors="replace") or "(no output)"


def call_tool(call):
    return run_bash(json.loads(call["arguments"]))
