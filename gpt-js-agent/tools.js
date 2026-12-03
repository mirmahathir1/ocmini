/** The bash tool: its schema for the model, and running the calls the model makes. */

import { spawnSync } from "node:child_process";
import * as os from "node:os";
import * as path from "node:path";

import { BASH_DESCRIPTION } from "./prompts/bash_description.js";

const TMP = path.join(os.tmpdir(), "gpt-js-agent");

export function bashTool() {
  return {
    type: "function",
    name: "bash",
    description: BASH_DESCRIPTION
      .replaceAll("{os}", process.platform)
      .replaceAll("{shell}", "bash")
      .replaceAll("{tmp}", TMP),
    parameters: {
      properties: {
        command: { description: "The command to execute", type: "string" },
        workdir: {
          description: "The working directory to run the command in. Defaults to the current directory. Use this instead of 'cd' commands.",
          type: "string",
        },
      },
      required: ["command"],
      type: "object",
    },
    strict: false,
  };
}

export function runBash(args) {
  // `bash -c command` with stdin from /dev/null and stderr in the same pipe as stdout,
  // so the two stay in the order they were written. Node cannot give one pipe to both
  // fds, so an outer bash applies 2>&1 and execs the real one.
  const result = spawnSync("bash", ["-c", 'exec bash -c "$1" 2>&1', "bash", args.command], {
    cwd: args.workdir,
    stdio: ["ignore", "pipe", "pipe"],
    maxBuffer: Infinity,
  });
  if (result.error) throw result.error;
  return result.stdout.toString() || "(no output)";
}

export function callTool(call) {
  return runBash(JSON.parse(call.arguments));
}
