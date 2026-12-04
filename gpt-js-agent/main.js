#!/usr/bin/env node

import * as readline from "node:readline";

import * as conversation from "./conversation.js";
import * as tools from "./tools.js";
import * as utils from "./utils.js";
import { SYSTEM_PROMPT } from "./prompts/system_prompt.js";

const key = utils.apiKey();
const toolSchemas = [tools.bashTool()];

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

async function turn(prompt) {
  conversation.addUserPrompt(prompt);
  while (true) {
    const modelOutputs = await step();
    conversation.addModelOutput(modelOutputs);
    const toolCalls = modelOutputs.filter((item) => item.type === "function_call");
    for (const toolCall of toolCalls) {
      console.log(`$ ${JSON.parse(toolCall.arguments).command}`);
      const toolOutput = tools.callTool(toolCall);
      console.log(toolOutput);
      conversation.addToolOutput(toolCall, toolOutput);
    }
    if (toolCalls.length === 0) {
      return;
    }
  }
}

async function main() {
  conversation.initializeConversation(SYSTEM_PROMPT, utils.environment("gpt-6-astra"));
  const rl = readline.createInterface({ input: process.stdin, terminal: false });
  process.stdout.write("\n> ");
  for await (const line of rl) {
    await turn(line.trim());
    process.stdout.write("\n> ");
  }
}

console.log("opencode's agent loop started. Type a prompt and hit enter to run it. Ctrl-C to exit.");
await main();
