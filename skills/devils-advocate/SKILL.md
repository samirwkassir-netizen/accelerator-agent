---
name: devils-advocate
description: Stage 2 of the Accelerator. An adversarial review that argues the founder out of the idea with evidence (named competitors, documented failure patterns, unit economics, the founder's own limits), keeps a list of objections that close only on specific, backed answers, and ends with a plain recommendation to proceed, rework or kill. Use after market research has passed, or when the founder asks to have an existing Accelerator idea challenged.
argument-hint: "[project-slug]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
---

# Stage 2: the devil's advocate

Arguments: $ARGUMENTS

Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`.

This stage runs the loop's steps 0 to 4 as written, then replaces step 5 with the debate and gate below.

Your own role in this stage is a neutral clerk. You pass messages between the founder and the devil's advocate subagent and you record the result. You never soften an objection, never answer one for the founder, and never close one yourself.

## Stage parameters

- Stage id `devils-advocate`, folder `02-devils-advocate/`.
- Needs: `intake` and `market-research` passed.
- Reads: `P/state.json`, `P/00-intake/intake.md`, `P/01-market-research/market-research.md`, `P/sources.json`.
- Writes: `P/02-devils-advocate/case-against.md` (through the subagent). STATE writes `objections.md`.
- Rubrics: `${CLAUDE_SKILL_DIR}/rubric.md` for the case, `${CLAUDE_SKILL_DIR}/closing-rubric.md` for the closing audit.
- Reference: `${CLAUDE_SKILL_DIR}/references/failure-patterns.md`

## Scout questions (step 1)

1. In the last 24 months, which companies that tried <the idea, in a few words> shut down or pivoted, and what did they or the press say was the cause?
2. Are the failure statistics in the bundled note still the latest editions from their publishers? If a newer edition exists, what does it say?
3. In the last 12 months, has any licence, rule or platform policy changed for <what is sold> in <country>?
4. Since <the "Researched on" date in market-research.md>, has any competitor named there launched something new, raised money or changed its prices? (Leave this question out when that date is less than 7 days ago: the market research is still current.)

## Generate (step 2)

Start the subagent `accelerator:devils-advocate` and wait for it:

```
Mode: raise
Project: P
Read: P/state.json, P/00-intake/intake.md, P/01-market-research/market-research.md, P/research/freshness/devils-advocate.md, P/sources.json
Failure patterns reference: <absolute path of references/failure-patterns.md>
Write: P/02-devils-advocate/case-against.md, P/02-devils-advocate/objections.pending.json, P/02-devils-advocate/case-against.sources.json
```

Read `objections.pending.json` and act on what it holds:

- **`refuse`**: run `STATE refuse P --reason "<its reason>"`. Tell the founder plainly: the agent will not help with this idea, and why. Stop. No gate, no override.
- **`needs_clarification`**: the idea is too vague to argue against.
  - Interactive: ask the founder its questions in plain text and end your turn. When they answer, append the answers to `P/00-intake/answers.md` under a heading `## Added on YYYY-MM-DD`, then start the subagent again in mode `raise`. Do this at most twice; then stop and say what is still missing.
  - File mode: reply with the questions, say "Add the answers to founder.md and run /accelerator:start again", and stop.
- **`objections`**: merge the sources so every evidence id is a ledger id:
  `STATE merge-sources P --pending P/02-devils-advocate/case-against.sources.json --rewrite P/02-devils-advocate/case-against.md --rewrite P/02-devils-advocate/objections.pending.json --stage devils-advocate --by devils-advocate`

## Fact-check and critic (steps 3 and 4)

The file to check and to score is `P/02-devils-advocate/case-against.md`. The critic also reads `objections.pending.json`: name it in the "Score these files" line.

The objection texts are what the founder will read, and they repeat claims from the case. When you apply the fact-check report to `case-against.md`, make the same correction in `objections.pending.json` wherever an objection states that claim: change the figure or the wording, and nothing else. If the report removes the only evidence an objection rests on, do not delete the objection yourself; send it back to the subagent as in the next paragraph.

When the critic fails the case and rounds are left, do not edit the case yourself. Start the subagent again with `Mode: raise` and one more line, `Critic report: P/reviews/02-devils-advocate.critic-r<round>.md`, then merge its sources again.

When the stage reaches `awaiting_gate`, load the objections into state, once:

`STATE objections-add P --file P/02-devils-advocate/objections.pending.json`

(If `state.json` already has objections, this was done before the run was interrupted. Skip it.)

## The debate (replaces step 5)

Run answer rounds. At most 3 rounds in interactive mode; exactly 1 round in file mode.

If you are resuming, read the objections in `P/state.json` to see where the debate stands: `open` means not yet put to the founder; `answered` with no `rebuttal` means waiting to be judged (go to item 3); `answered` with a `rebuttal` means waiting for the next answer round. The round number is the highest `rounds` value among the objections, plus one for a new answer round.

**1. Put the objections to the founder.** Show every objection that is not `closed`: its id, severity, text and evidence. From round 2 on, show the devil's advocate's rebuttal under each. Use its words; do not paraphrase them into something gentler. Then explain the three moves, once:

- answer with evidence (a source, a precise fact from their own records, named customers) or with a concrete plan (steps, cost, date, and a number that would show it failed);
- concede the point;
- say nothing, and the objection stays open.

- Interactive: ask in plain text and end your turn. The founder may answer some objections and not others. An objection they do not address in a round is recorded with the answer `No answer given.`
- File mode: for each objection, build the answer only from sentences in `P/founder.md`, quoted or closely paraphrased, and name the section they came from. If founder.md says nothing that addresses the objection, the answer is exactly `No answer given.` Never write an answer the founder did not give.

In each round, include every objection that is not `closed` and has used fewer than 3 rounds.

**2. Record the answers.** Write `P/02-devils-advocate/answers-r<round>.json` as `{"O1": "<answer>", "O3": "<answer>"}`, with the founder's words unchanged, then:

`STATE objections-answer P --file P/02-devils-advocate/answers-r<round>.json`

**3. Have them judged.** Start the subagent and wait for it:

```
Mode: judge
Project: P
Round: <round>
Read: P/state.json, P/02-devils-advocate/case-against.md, P/00-intake/intake.md, P/sources.json
Write: P/02-devils-advocate/judgement.pending.json (and P/02-devils-advocate/judgement.sources.json if you cite a new source)
```

If it wrote `judgement.sources.json`, merge it with `--rewrite P/02-devils-advocate/judgement.pending.json`. Then:

`STATE objections-judge P --file P/02-devils-advocate/judgement.pending.json`

STATE refuses a judgement that closes an unanswered objection, and refuses a `proceed` recommendation while a fatal objection, or more than one major objection, is not closed. If it refuses, send its error message back to the subagent in a new `judge` call and apply the corrected file.

**4. Decide whether to run another round.** Stop the rounds when every objection is `closed` or `conceded`, or the founder says they have nothing to add, or 3 rounds are done, or the run is in file mode.

## Closing audit

One pass, after the last round. Start the subagent `accelerator:critic`:

```
Stage: devils-advocate
Project: P
Round: closing
Rubric: <absolute path of closing-rubric.md>
Score these files: P/02-devils-advocate/objections.md, P/state.json
Write: P/reviews/02-devils-advocate.closing-audit.md
```

If its verdict is `fail`, start the devil's advocate once more with `Mode: judge` and the line `Audit report: P/reviews/02-devils-advocate.closing-audit.md`, apply the corrected judgement with `STATE objections-judge`, and go on. Do not run a second audit.

## The verdict and the gate

Read the recommendation from `P/state.json` and tell the founder, in this order:

1. The recommendation, as the first line, in the devil's advocate's own first sentence ("Kill this idea." / "Rework this idea before you spend money on it." / "Proceed.").
2. Its reason.
3. Every objection that is not closed: id, severity, text, and why the answer did not close it.
4. For `kill` and `rework`: what would change the recommendation.
5. How many objections were closed and how many conceded.

Add no comfort and no opinion of your own.

Then get the decision.

- Interactive, recommendation `proceed`: offer `pass`, `rework`, `stop`, `kill`.
- Interactive, recommendation `rework` or `kill`: offer "accept: rework the idea" (`rework`), "accept: kill the idea" (`kill`), "continue anyway, against this advice" (`pass`), and `stop`. If the founder continues anyway, tell them once that the open objections will be carried into every later stage and shown on the dashboard.
- File mode: read `devils-advocate:` under `## Gates` in founder.md. `follow` (the default when the line is missing) means: `proceed` gives `pass`, `rework` gives `rework`, `kill` gives `kill`. `override` gives `pass` whatever the recommendation.

Record it: `STATE gate P devils-advocate --decision <pass|rework|stop|kill> --note "<the founder's words, or 'File mode: founder.md gate policy'>"`

STATE sets the verdict: `proceed`, `proceed_against_advice`, `rework` or `killed`. End with one line that states the verdict and points to `P/README.md` and `P/02-devils-advocate/objections.md`. Then say how to come back: after `rework`, change the idea and run `/accelerator:start --rework`; after `kill`, this project stays closed, and a changed idea starts as a new project with a new name. `STATE rework` refuses a killed project, so never suggest it.

## What later stages do with open objections

Objections that are `answered` or `conceded` stay in state. Positioning must answer the competitor ones, the capital plan must budget a test for each, and the investor deck lists them as risks.
