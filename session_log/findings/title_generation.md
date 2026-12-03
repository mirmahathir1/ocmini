# Title generation is not part of the agent's steps

I found that generating the session title is a separate, auxiliary model request.
It runs alongside the build agent's work and does not count as one of the agent's
steps. In this session, the title request is labeled `turn 1` (the logger's name for
step 1), but that label records the session's current step when the request started. It does not make title
generation a step in the build agent's execution.

This distinction explains something initially confusing: in the raw log, the title
request sits inside step 1 and its response sits inside step 2. Neither its label nor
its position determines whether it counts as a step. The split pages now keep it out
of both steps, on its own [session title page](../session/02_session_title.html).

## What the title request does

The title agent receives instructions to produce a brief conversation title from
the user's prompt. Its request is identified by `purpose title`, while the build
agent's requests use `purpose build`.

In this run, the title agent returned:

> Building tsum CSV summary CLI

That result becomes the session's title. It is separate from the build agent's
work of inspecting the project, writing the CLI, running commands, and producing
its final answer.

The title implementation in
[prompt.ts](../../packages/opencode/src/session/prompt.ts),
`SessionPrompt.ensureTitle`, sends its own `llm.stream(...)` request with an empty
tool set and writes the resulting text through `sessions.setTitle(...)`. It does
not call `SessionLog.turnStart(...)` or `SessionLog.turnEnd(...)`.

## How it overlaps the first two steps

The timestamps show the overlap directly. These are the local times printed in the
log:

| Time | Event | File |
|---|---|---|
| `21:06:18.592` | Build step 1 starts. | `step_01.html` |
| `21:06:18.636` | Request #1 starts with `purpose title`. | `02_session_title.html` |
| `21:06:19.299` | Request #2 starts with `purpose build`. | `step_01.html` |
| `21:06:21.306` | Build step 1 ends after a directory-read tool call. | `step_01.html` |
| `21:06:21.307` | Build step 2 starts. | `step_02.html` |
| `21:06:21.317` | Request #3 starts with `purpose build`. | `step_02.html` |
| `21:06:21.415` | Response #1 is logged after the title response stream ends. | `02_session_title.html` |

The build agent starts its first request and then its second step while the title
request is still running. It does not wait for title generation to finish before
continuing its task.

The code explains this behavior: the prompt loop launches title generation on its
first iteration using `Effect.forkIn(scope)`, which allows it to run concurrently
with the rest of the loop.

## Why the title response says `turn 1`

When this log was written, `tap(...)` in
[log.ts](../../packages/opencode/src/session/log.ts) captured the session label and
current step when an HTTP request began. It retained those values in the pending
response's metadata.

For request #1, the captured values were `main` and `turn 1`. When the title stream
finished, the logger reused them:

```text
[21:06:21.415 +19.142s] ── RESPONSE #1 ── main · turn 1 · 200 OK · ttfb 761ms
```

The `turn 1` label is therefore an association with the request's starting context.
It is not a statement that the title request advanced the build agent's step
counter, and it did not change to `turn 2` just because the response finished later.

The logger has since changed. Title, compaction and summary calls now say `aux`
instead of a step number. This run's log keeps the old label, because the log text
isn't rewritten.

## Why its response landed in step 2

The original session log is one file. The HTML files are a manual split of that
log, as described in the [session log README](../README.md).

The logger accumulates a response stream and writes its response block when the
stream finishes, errors, or is cancelled. By the time the title response block was
written, step 2 had already started. That places the block in step 2's part of the
raw log.

I should therefore treat the raw log as a recorded timeline. A stretch of it can
contain the completion of background work started during an earlier step. Matching
`REQUEST #1` with `RESPONSE #1` is more reliable than assuming every block belongs
to the step it sits in. The split pages now make that match for you by keeping the
title's entries together on one page.

## The totals confirm the distinction

The [session footer](../session/99_session_end.html) reports:

```text
turns       25   requests 26 (1 aux)   retries 0   429s 0
```

Its `turns 25` counts steps: the 25 build steps produced 25 build requests, all within
the session's single turn. Title generation added one auxiliary request, bringing the
request count to 26 without increasing the step count.
The logger explicitly includes `title` in its `AUX` set and tracks requests
separately from steps.

My finding is that title generation is outside the counted step sequence. In this
run it starts during step 1 and finishes during step 2, but it is neither an extra
step nor part of either step. The separate finding on
[what the logger's turns actually are](steps.md) explains what does advance that sequence.
