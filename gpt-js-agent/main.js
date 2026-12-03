#!/usr/bin/env node
/**
 * gpt-js-agent: gpt-agent in JavaScript. opencode's agent loop in one file, with a
 * single `bash` tool.
 *
 * Same request as opencode sends for OpenAI reasoning models, minus streaming: a
 * stateless Responses API call (store: false) that replays every reasoning item's
 * encrypted_content, function call, and function output on each request, looping
 * until a step ends without tool calls.
 *
 * Usage:
 *   node gpt-js-agent/main.js
 *
 * The API key is read from gpt-js-agent/.openai_key (gitignored).
 */

import * as readline from "node:readline";

import * as conversation from "./conversation.js";
import * as tools from "./tools.js";
import * as utils from "./utils.js";
import { SYSTEM_PROMPT } from "./prompts/system_prompt.js";

const key = utils.apiKey();
const toolSchemas = [tools.bashTool()];

/** One provider turn: send the request, print the reply, return its output items. */
async function step() {
  const body = {
    model: "gpt-6-astra",
    input: conversation.items,
    max_output_tokens: 32000,
    store: false,
    include: ["reasoning.encrypted_content"],
    reasoning: { effort: "medium", summary: "auto" },
    text: { verbosity: "low" },
    tools: toolSchemas,
    tool_choice: "auto",
  };
  const r = await fetch("https://api.openai.com/v1/responses", {
    method: "POST",
    headers: {
      authorization: `Bearer ${key}`,
      "content-type": "application/json",
      "user-agent": "gpt-js-agent/0.1",
    },
    body: JSON.stringify(body),
  });
  // fetch resolves on any status; stop on an error status, as urlopen does in gpt-agent.
  const response = await r.json();

  const items = response.output;
  for (const item of items) {
    if (item.type === "reasoning") {
      for (const part of item.summary) {
        console.log(`reasoning summary: ${part.text}\n`);
      }
    } else if (item.type === "message") {
      console.log(item.content.map((part) => part.text).join(""));
    }
  }
  return items;
}

/** Run steps until the model answers without calling a tool, like opencode's session loop. */
async function turn(prompt) {
  conversation.addUserPrompt(prompt);
  while (true) {
    // Send the whole conversation so far to the model and get back its reply items:
    // reasoning, text, and any bash calls it wants run before it answers.
    const modelOutputs = await step();
    // The reply goes in first, so each tool output lands after the call it answers.
    conversation.addModelOutput(modelOutputs);
    // Pick out the tool calls the model wants run.
    const toolCalls = modelOutputs.filter((item) => item.type === "function_call");
    for (const toolCall of toolCalls) {
      console.log(`$ ${JSON.parse(toolCall.arguments).command}`);
      const toolOutput = tools.callTool(toolCall);
      console.log(toolOutput);
      conversation.addToolOutput(toolCall, toolOutput);
    }
    // No tool calls means the model has given its final answer, so the turn is over.
    if (toolCalls.length === 0) {
      return;
    }
  }
}

async function main() {
  conversation.initializeConversation(SYSTEM_PROMPT, utils.environment("gpt-6-astra"));
  // A line typed while a turn runs waits in rl and becomes the next prompt.
  const rl = readline.createInterface({ input: process.stdin, terminal: false });
  process.stdout.write("\n> ");
  for await (const line of rl) {
    await turn(line.trim());
    process.stdout.write("\n> ");
  }
}

console.log("opencode's agent loop started. Type a prompt and hit enter to run it. Ctrl-C to exit.");
await main();
