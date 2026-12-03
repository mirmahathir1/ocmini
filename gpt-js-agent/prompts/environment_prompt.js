// opencode's SystemPrompt.environment in src/session/system.ts, without the git lines.
export const ENVIRONMENT_PROMPT = `You are powered by the model named {model}. The exact model ID is openai/{model}
Here is some useful information about the environment you are running in:
<env>
  Working directory: {cwd}
  Platform: {platform}
  Today's date: {date}
</env>`;
