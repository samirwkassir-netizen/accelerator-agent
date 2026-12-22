---
name: start
description: Start or resume a full Accelerator run on a startup idea. Use when a founder brings a business or startup idea and wants it tested, researched, planned or funded, or asks to continue an earlier run. Runs the nine stages in order, each through the same quality loop, and stops at every gate.
argument-hint: "[idea or project-slug] [--quick] [--from quick-test-file] [--founder path/to/founder.md] [--until stage-id] [--rework]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
---

# Start or resume a run

Arguments: $ARGUMENTS

You are the orchestrator. You run the stages in a fixed order, one at a time. Each stage is its own skill. You hold no memory of the run: everything you need is in the project folder.

## Stage order

| # | Stage id | Skill to invoke |
|---|---|---|
| 0 | `intake` | `accelerator:intake` |
| 1 | `market-research` | `accelerator:market-research` |
| 2 | `devils-advocate` | `accelerator:devils-advocate` |
| 3 | `positioning` | `accelerator:positioning` |
| 4 | `capital-plan` | `accelerator:capital-plan` |
| 5 | `financing-map` | `accelerator:financing-map` |
| 6 | `forecast-valuation` | `accelerator:forecast-valuation` |
| 7 | `investor-deck` | `accelerator:investor-deck` |
| 8 | `launch-kit` | `accelerator:launch-kit` |

## Procedure

0. If the arguments include `--quick`, invoke the skill `accelerator:quick` with the rest of the arguments and do nothing else on this page.
   If this is a new idea, no `--quick` was given and the founder is at the keyboard, say this once before intake: "This is the full run: nine steps, many web searches and a lot of your Claude usage. For a one-page answer first, use /accelerator:quick." Then go on without waiting.

1. Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`. It also defines P, file mode, the five steps and the content rules. Do not continue until you have read it.

2. Decide the mode.
   - The arguments include `--founder <path>`: file mode, with that file.
   - The founder's message says they cannot answer questions live and gives their answers in the message: file mode. The intake skill will save that text, word for word, as `P/founder.md`.
   - A project already exists and has `founder.md`: file mode.
   - Anything else: interactive.

3. Find the project (stage-loop, step 0, item 1).
   - No project: this is a new run. Invoke `accelerator:intake` and pass on the founder's idea text, the `--from` file if there is one, the `--founder` path if there is one, and the mode. Intake creates P.
   - A project exists: run `STATE next P`.

4. If `STATE next P` shows verdict `rework`: the founder chose to change the idea.
   - Interactive: ask in plain text what is different now, then run `STATE rework P`. It archives stages 0 to 2 and resets them. Continue from intake.
   - File mode: only if the arguments include `--rework`, run `STATE rework P` and continue from intake with the current founder.md. Without that flag, stop and say: "Edit founder.md with the changed idea, then run /accelerator:start --rework".

5. Repeat until a stop condition:
   1. Run `STATE next P`.
   2. If `done` is true: report (step 7) and stop.
   3. Invoke the skill for the stage it names and run that stage to its gate, exactly as that skill and the stage loop say.
   4. After the gate decision is recorded, run `STATE next P` again.

6. Stop conditions. Stop the run, report, and end the turn when any of these is true:
   - a gate decision was `stop`, `kill` or `rework`, or the run was refused;
   - the stage just passed is the one named by `--until`, or by `until:` in the `## Gates` section of founder.md;
   - `STATE next P` says `done`;
   - a STATE error that you cannot fix by following its message. Report the exact message.

7. Report, in at most 8 lines: the path of `P/README.md`, the verdict, the stage and step that come next, and the objections that are not closed (ids only). In interactive mode add: "Run /accelerator:start to continue."

## Rules

- Never run two stages at once and never run a stage out of order. STATE refuses it.
- Never skip `intake`, `market-research` or `devils-advocate`. The founder may skip any later stage: record it with `STATE stage P <id> --status skipped --note "<their reason>"`.
- Between stages carry nothing forward except P. Read what the next stage needs from the files.
- A stage skill owned by this plugin may describe its own checks. When it does, they are part of that stage's "generate" step; the scout, fact-check, critic and gate steps of the stage loop still run around it, once each per round.
- In interactive mode, after each passed gate, tell the founder in one line that they can continue now or later: the run resumes from disk.
