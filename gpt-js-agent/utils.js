import * as fs from "node:fs";
import * as path from "node:path";

import { ENVIRONMENT_PROMPT } from "./prompts/environment_prompt.js";

export function apiKey() {
  return fs.readFileSync(path.join(import.meta.dirname, ".openai_key"), "utf8").trim();
}

export function environment(model) {
  return ENVIRONMENT_PROMPT
    .replaceAll("{model}", model)
    .replaceAll("{cwd}", process.cwd())
    .replaceAll("{platform}", process.platform)
    .replaceAll("{date}", new Date().toDateString());
}
