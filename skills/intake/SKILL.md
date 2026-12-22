---
name: intake
description: Stage 0 of the Accelerator. Records a founder's startup idea and their real constraints (country, capital, hours, skills, team), after screening out illegal or harmful ideas and asking sharper questions when the idea is too vague to judge. Use when a founder describes a new idea and no Accelerator project exists yet, or to redo intake.
argument-hint: "[the idea in a sentence] [--founder path/to/founder.md]"
allowed-tools: Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
---

# Stage 0: intake

Arguments: $ARGUMENTS

Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`. It also defines P, file mode, the five steps and the content rules.

Intake is the only stage that creates the project folder, and the only stage where the scout runs after the questions (the scout needs the country and the idea). Parts A to C happen before any file is written, any search is run or any subagent is started.

## Stage parameters

- Stage id `intake`, folder `00-intake/`.
- Reads: the founder's message; `founder.md` in file mode.
- Writes: `P/founder.md` (file mode), `P/00-intake/answers.md`, `P/00-intake/intake.md`.
- Rubric: `${CLAUDE_SKILL_DIR}/rubric.md`
- Reference: `${CLAUDE_SKILL_DIR}/references/screening.md`

## A. Screen the idea

Read the reference `screening.md` and apply it to the idea as the founder stated it.

- **Refuse** when the idea falls under "Refuse". Reply in at most 5 lines: say plainly that you will not help with this idea, give the reason in one or two sentences, and name a legal neighbouring idea if an obvious one exists. Create nothing. Search nothing. Start no subagent. Stop.
- **Regulated** ideas are not refused. Note `regulated: yes` with the activity, and continue.
- Everything else: continue.

## B. Is the idea clear enough to judge?

An idea can be judged only when you can state both: **what is sold** and **who pays for it**. If either is missing from the founder's message and from founder.md, do not guess one and do not start research.

Ask 3 to 5 questions. Each must be answerable with a fact, a name or a number, and must be about this founder's idea, not a generic checklist. Good: "Who would pay for this: a person, or a business? Name one you could call this week." Bad: "Tell me more about your idea."

- Interactive: ask them in plain text and end your turn. When the founder answers, come back to this part. After two rounds without a clear idea, say what is still missing and stop.
- File mode, or nobody can answer (a non-interactive run with no founder file): reply with the questions and one line on how to continue ("Answer these in founder.md, then run /accelerator:start --founder founder.md"). Create nothing. Stop.

## C. Collect the facts

If the founder comes from a quick test (the arguments or message name a file in `accelerator-quick/`), read that file first. Its "What you told me" section holds the founder's own answers: use them, and ask only for what is still missing. Do not reuse its research as fact.

These twelve facts make the intake record. Take each from what the founder already said or from founder.md. Ask only for what is missing.

1. The idea in one or two sentences: what is sold.
2. Who pays: a customer group specific enough to go and find.
3. The problem it solves for them, and how they deal with it today.
4. The price, or how the business makes money. A rough figure is fine.
5. How the founder will reach the first ten customers.
6. Country and city where the business operates, and where the customers are.
7. Capital the founder can put in themselves, in USD. If they give another currency, ask for their own USD estimate and record both.
8. Hours per week they can work on it.
9. How many months they can go without income from it.
10. Their skills that matter here, and the team: who, what role, how much time.
11. Evidence so far: paying customers, pilots, a waitlist, letters of intent, or none.
12. Idea type: `product` (a physical good), `service`, `software`, or `marketplace`. Propose one and let the founder correct it.

- Interactive: ask in plain text, at most four questions per message, then wait. Do not suggest answers. If the founder does not know a fact, record "The founder does not know yet." It becomes an open gap.
- File mode: take every fact from founder.md. A fact that is not there is an open gap. Never fill one in. If fact 6, 7 or 8 is missing, stop and list what to add to founder.md: later stages cannot run without them.

## D. Create the project

0. If P already exists (the founder is reworking the idea, or intake was interrupted), keep it: skip items 1 and 2, and add `--one-liner "<the changed idea>" --type <type>` to the command in item 5. Never create a second folder for a changed idea.
1. Slug: use `Slug:` from founder.md if present, otherwise `STATE slug "<the one-sentence idea>"`.
2. `STATE init "<absolute path of the working folder>" --one-liner "<fact 1, one sentence>" --type <fact 12> --slug <slug>`. It prints P. If it says the project already exists, use that P and continue from `STATE next P`.
3. File mode: write the founder's file or message, word for word, to `P/founder.md` (skip if it is already there).
4. Write `P/00-intake/answers.md`: the founder's answers, word for word, under the twelve numbered headings. No rewording, no additions.
5. `STATE set-intake P --country "<country>" --capital-usd <number> --hours-per-week <number> --skills "<a; b; c>" --team "<a; b>"`
6. `STATE stage P intake --status in_progress`

## E. Run the loop

Follow the stage loop from step 1.

**Scout questions** (step 1):
1. Is this business activity legal in <country>? Which law or regulator covers it?
2. Does it need a licence, a permit or a professional qualification there? Who issues it, what does it cost, how long does it take?
3. What must a new business of this type do to register and to pay tax in <country>, and what does registration cost today?
4. Are there current restrictions that affect it: on taking payments, on holding or moving foreign currency, on importing, or on foreign ownership?

If the scout finds that the activity is illegal in the founder's country, run `STATE refuse P --reason "<the rule, with its source id>"`, tell the founder plainly, and stop.

**Generate** (step 2): write `P/00-intake/intake.md` yourself, in this shape:

```
# Intake: <one-liner>
Recorded on: YYYY-MM-DD. Mode: interactive | file.
Screen: not refused. Regulated: yes (<activity>) | no.

## The idea
## Who pays, and their problem
## Price and how it makes money
## How the first customers will be reached
## The founder
- Country and city:
- Capital the founder can put in: USD <n> (<original currency and amount, if different>)
- Hours per week:
- Months without income:
- Skills:
- Team:
## Evidence so far
## Rules to know
<licences, registration and restrictions from the freshness note, each with its citation>
## Open gaps
<each fact the founder did not give, one line each>
```

Every section except "Rules to know" holds only what the founder said, in their meaning and their numbers. "Rules to know" holds only what the freshness note supports, with citations.

**Fact-check** (step 3): the file to check is `intake.md`. The fact-checker checks "Rules to know"; the other sections are the founder's own statements.

**Critic** (step 4): files to score are `intake.md` and `answers.md`.

**Gate summary** (step 5): the idea in one line, who pays, the capital and hours, whether the activity is regulated and what that requires, and the open gaps. Ask the founder to confirm the record is right before research starts.
