---
name: status
description: Show where an Accelerator run stands. Use when the founder asks what is done, what is next, or what the verdict is. Reads the project state and changes nothing.
argument-hint: "[project-slug]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
---

# Status

Arguments: $ARGUMENTS

STATE is this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`

This skill only reads. Do not start a stage, a subagent or a search.

1. Find the project. If the arguments name a slug or a path, use `accelerator/<slug>` under the working folder, or the path. Otherwise list `accelerator/*/state.json` under the working folder.
   - None found: reply "No Accelerator project in this folder. Run /accelerator:start with your idea to begin." and stop.
   - Several found: run steps 2 and 3 for each.
2. Run `STATE validate <project>`. If it prints an error, show the error and stop.
3. Run `STATE next <project>` and read `<project>/README.md`.
4. Reply in at most 12 lines:
   - the idea in one line and the verdict;
   - one line per stage that is not `pending`: number, id, status, critic score;
   - the next stage and step, with the reason STATE gave;
   - objections that are not closed, as ids with severity;
   - the number of sources in the ledger;
   - the path of the dashboard, `<project>/README.md`.
