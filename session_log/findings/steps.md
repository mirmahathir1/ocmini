# What the logger's "turns" actually are: steps

I found that what this log numbers as a "turn" is one step: one model call
by the task agent, together with the tools that call asks for. The agent sends the
current conversation to the model, processes the response, and runs any tools it
requested. If the task needs another model response, the agent runs another step
with the updated conversation and tool results.

That matches how opencode itself uses the words. A **turn** is the agent's whole
response to one user prompt, and a **step** is one model call within it. In
opencode's session runner, one drain of the inbox is one turn, and each pass of
its loop runs one step. The loop keeps going while the model calls local tools,
and it ends the turn on a step that calls none. This session has one user prompt,
so it is **1 turn of 25 steps**. The logger writes those steps as `TURN 1` through
`TURN 25`. The raw log and the excerpts quoted here keep that label, but every
`TURN n` in them means step *n*.

## What happens during a step

The normal cycle is:

1. **Prepare the model input.** The agent gathers the conversation history,
   instructions, available tools, and results of earlier tool calls.
2. **Ask the model what to do next.** The model can produce visible text and tool
   requests as its response streams back.
3. **Process the response and run requested tools.** Tool calls and their results
   are recorded with the current step. A tool can execute while the response
   stream is still being processed.
4. **Record the step's outcome.** The agent decides whether it needs another
   step, should handle compaction, or can end the turn.

When a tool result needs to be shown to the model, it enters the conversation used
by the next step. The tool result is the output of the current step; the model's
reaction to that result happens in a later step.

## Where the code draws the boundary

In [prompt.ts](../../packages/opencode/src/session/prompt.ts), the task loop calls
`SessionLog.turnStart(...)` before creating and running the processor for an
assistant message. It calls `SessionLog.turnEnd(...)` after
`handle.process(...)` returns.

In [log.ts](../../packages/opencode/src/session/log.ts), `turnStart(...)` increments
the session's counter and the overall total. Its accompanying comment defines
these as the agent's model calls and explicitly excludes loop iterations that only
handle compaction or a queued subtask.

Despite the `turn` in its function names, the counter measures steps. Individual
streamed events, individual tools, and auxiliary requests do not each advance it.
Retrying an HTTP request inside a step also does not by itself start another step.

Step numbers are maintained per session. The `main` label identifies the main
session; sub-agent sessions have their own scopes and step numbering. This finding
describes the recorded session and the logger implementation linked above. Both
files were later removed from this repository.

## What the first two steps actually did

In [step_01.html](../session/steps/step_01.html), the build agent's model request is
`REQUEST #2`, with `purpose build`. The model asks to run the `read` tool on:

```text
/Users/mirmahathirmohammad/Documents/ocmini/packages/opencode
```

The tool returns a directory listing. The step ends with:

```text
TURN 1 END ── main · continue · finish tool-calls
```

Here, `finish tool-calls` identifies how the model response ended, and `continue`
records the processor's outcome. The agent needs another step with the directory
listing available in its history.

In [step_02.html](../session/steps/step_02.html), the next build request is
`REQUEST #3`. The model asks the `bash` tool to run:

```sh
pwd && ls -la
```

The command's output becomes another tool result. Step 2 also ends with
`continue · finish tool-calls`, allowing the agent to continue its investigation
in the following step.

The user has not needed to send another message between these steps. All of them
belong to the one turn that answers the original task.

## A turn, a step, a request, and a tool call are different counts

| Item | What it counts | Example from this session |
|---|---|---|
| User prompt | Input submitted by the user. | The instruction to build the CLI starts the task. |
| Turn | The agent's whole response to one user prompt. | This session is one turn. |
| Step | One model call by the task agent, plus the tools it requests. The logger labels it `TURN n`. | Step 1 asks to inspect a directory. |
| Request | An HTTP call sent to the provider, including auxiliary calls and retries. | Request #1 generates the title; request #2 serves build step 1. |
| Tool call | An operation requested by the model and executed by a tool. | Tool #1 runs `read`; tool #2 runs `bash`. |

A step may request no tools, one tool, or several tools. A step that requests no
tools ends the turn, usually with the final answer. Several stream events can
describe pieces of the same response without creating additional steps.

Likewise, the number of HTTP requests can exceed the number of steps. In this
session, the [footer](../session/99_session_end.html) records 25 steps (as
`turns 25`) and 26 requests, including one auxiliary request and no retries. The
extra request is [title generation](title_generation.md), which runs
independently of the counted step sequence.

## How I should read the numbered HTML files

The files group sections of a log that was originally written as one continuous
file. Their names help navigate the run, but the blocks inside them carry the
more precise information:

- `TURN n` and `TURN n END` identify the boundaries of step *n*.
- `purpose build` and `purpose title` distinguish why a model request was made.
- Matching request and response numbers connects an HTTP call across file
  boundaries.
- Tool call identifiers connect a requested operation to its completion and
  output.

For example, the title response in `step_02.html` still carries `turn 1` because
its request started during step 1. Its presence does not make title generation
part of step 2. Understanding the step boundaries and the request identities
separately lets me reconstruct what the agent did without confusing overlapping
background work with the agent's next decision.
