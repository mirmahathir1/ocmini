export const items = [];

export function initializeConversation(system, environment) {
  items.length = 0;
  items.push({ role: "developer", content: system + "\n" + environment });
}

export function addUserPrompt(prompt) {
  items.push({ role: "user", content: [{ type: "input_text", text: prompt }] });
}

export function addModelOutput(output) {
  for (const item of output) {
    if (item.type === "reasoning") {
      items.push({ type: "reasoning", encrypted_content: item.encrypted_content, summary: item.summary });
    } else if (item.type === "function_call") {
      items.push({ type: "function_call", call_id: item.call_id, name: item.name, arguments: item.arguments });
    } else {
      const text = item.content.map((part) => part.text).join("");
      items.push({ role: "assistant", content: [{ type: "output_text", text }] });
    }
  }
}

export function addToolOutput(call, output) {
  items.push({ type: "function_call_output", call_id: call.call_id, output });
}
