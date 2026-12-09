# Architecture

The Accelerator Agent is a Claude Code plugin. Its one-minute pitch, used word for word in the README and in both manifest files:

> You bring a startup idea. The agent tests it like a tough but fair investor. If the idea holds up, it builds everything you need to launch and raise money: market research, a plan for your budget, where to get funding, a forecast and valuation, an animated investor deck, and a launch kit.

The plugin is named `accelerator`, so every command is `/accelerator:<stage-id>`. The marketplace is named `accelerator-agent`, so the install id is `accelerator@accelerator-agent`. The public repo is `samirwkassir-netizen/accelerator-agent`. The licence is MIT, copyright 2026 Samir Kassir.

This document explains how it is built and why. The sources for the design rules are in [docs/design/anthropic-guidance-notes.md](docs/design/anthropic-guidance-notes.md).

## The shape in one paragraph

The work is a fixed path: nine stages, always in the same order. So the plugin is a **workflow**, not a free-roaming agent. One orchestrating command runs the stages one at a time. Every stage runs the same five-step quality loop. Each step that needs judgement is done by one subagent with one job and the narrowest tools that job allows. Everything the run knows is in files in the founder's project folder; nothing depends on what the model remembers. One small Python script owns every change to the state and refuses to let the steps run out of order.

## Stages

```mermaid
flowchart LR
    I["0 intake"] --> M["1 market research"] --> D{"2 devil's advocate"}
    D -- "proceed, or founder overrides" --> P["3 positioning"] --> C["4 capital plan"] --> F["5 financing map"] --> V["6 forecast and valuation"] --> K["7 investor deck"] --> L["8 launch kit"]
    D -- "rework" --> I
    D -- "kill or refuse" --> X(["run stops"])
    I -- "illegal or harmful" --> X
```

| # | Stage id | Skill and command | Who writes the output | Main output |
|---|---|---|---|---|
| 0 | `intake` | `/accelerator:intake` | the main conversation, from the founder's answers | `00-intake/intake.md` |
| 1 | `market-research` | `/accelerator:market-research` | subagent `market-researcher` | `01-market-research/market-research.md` |
| 2 | `devils-advocate` | `/accelerator:devils-advocate` | subagent `devils-advocate` | `02-devils-advocate/case-against.md`, `objections.md` |
| 3 | `positioning` | `/accelerator:positioning` | the main conversation | `03-positioning/positioning.md` |
| 4 | `capital-plan` | `/accelerator:capital-plan` | the main conversation | `04-capital-plan/capital-plan.md`, `budget.csv` |
| 5 | `financing-map` | `/accelerator:financing-map` | subagent `funding-researcher`, then the main conversation | `05-financing-map/financing-map.md`, `options.md` |
| 6 | `forecast-valuation` | `/accelerator:forecast-valuation` | the main conversation writes the inputs; `build_model.py` computes | `06-forecast-valuation/model.xlsx`, `model-summary.json`, `valuation-explained.md` |
| 7 | `investor-deck` | `/accelerator:investor-deck` | the main conversation writes `deck.json`; `build_deck.py` builds | `07-investor-deck/deck.html` |
| 8 | `launch-kit` | `/accelerator:launch-kit` | the main conversation; `check_kit.py` checks | `08-launch-kit/landing/index.html` and the kit |

In Claude Code, a plugin skill is also a command, so each stage is one folder under `skills/` and can be run and shown on its own. `/accelerator:start` runs them in order and `/accelerator:status` reports where a run stands.

## The loop every stage runs

```mermaid
flowchart TD
    S["1 Scout: what has changed? Writes research/freshness/ID.md"] --> G["2 Generate: the stage writes its output"]
    G --> FC["3 Fact-check: every claim against its source"]
    FC --> CK{{"state.py check: every citation resolves"}}
    CK --> CR["4 Critic: score against rubric.md"]
    CR --> RC{{"state.py record-critic"}}
    RC -- "pass" --> GT["5 Gate: the founder decides"]
    RC -- "fail, rounds left" --> RV["Revise: required changes only"] --> FC
    RC -- "fail, round 3" --> GT
    GT -- "pass" --> N(["next stage"])
    GT -- "revise" --> G
    GT -- "stop or kill" --> E(["run stops"])
```

The loop is written once, in `skills/stage-loop/SKILL.md`. Each stage skill holds only what is specific to it: what it reads, its scout questions, who generates, what it writes, its rubric and what the gate summary must show. A loop bug is fixed in one place. All nine stage skills open with the same paragraph that loads the loop, and all nine record their rounds, scores and gate through `state.py`.

Every rubric uses one format, because one critic reads them all: criteria named C1, C2 and so on, each scored 2 (pass), 1 (partly) or 0 (fail), with the automatic fails listed under the criterion they belong to. A stage passes when there is no automatic fail, no criterion at 0, and the total is at least 80% of the maximum.

Three stages add a gate condition on top of the founder's decision, and the loop allows for it: the founder explains the three valuations back in their own words (stage 6), rehearses the deck out loud once (stage 7), and says yes to "can you put this page online today?" and "do you know what you are posting this week?" (stage 8). In file mode these cannot be asked, and the gate note says so.

Two stages bend the loop, and say so in their skills:

- **Intake** asks its questions before the scout runs, because the scout needs to know the country and the idea. It also screens for illegal or harmful ideas and for ideas too vague to judge before it creates any file or runs any search.
- **The devil's advocate** replaces the plain gate with a debate: the founder answers each objection, the subagent judges the answers, for up to three rounds, and a closing audit checks that nothing was closed too easily.

## Which pattern each part uses

The names are from Anthropic's "Building effective agents".

| Part | Pattern | Why this one |
|---|---|---|
| The nine stages in order | Prompt chaining | The path is known in advance and each stage feeds the next. A fixed chain is cheaper to run and easier to trust than letting a model choose the order. |
| `state.py check`, `record-critic`, `gate` | Gates (programmatic checks between chained steps) | The order "fact-check, then critic, then founder" is a promise to the founder. Code keeps a promise more reliably than a prompt. |
| Generate, critic, revise | Evaluator-optimizer | Each stage has a written rubric, so the criteria are clear, and a second pass against a rubric measurably improves a first draft. Capped at 3 rounds. |
| `/accelerator:start` calling subagents | Orchestrator and workers | Research, attack, checking and scoring are separate jobs that each need a clean context and different tools. |
| Intake's screen (refuse, clarify, or continue) | Routing | Three kinds of input need three different responses, and the classes are easy to tell apart. |
| Fact-checker and critic as separate subagents | Sectioning (one concern each) | One checks whether claims are true, the other whether the work is good. Separate reviewers do each better than one reviewer doing both. |
| The devil's advocate | A worker with an adversarial brief | The model that helps a founder should not also be the one that tests the idea. A separate subagent with the opposite goal avoids a polite, agreeable review. |
| The scout | Augmented LLM (retrieval before generation) | The bundled notes go stale. A search before each stage keeps the output current even if the repo is not updated. |

What is deliberately not used: no autonomous agent choosing its own path, no parallel fan-out of stages, no framework, no hidden memory, no voting. Each would add cost and unpredictability the work does not need.

Nothing runs outside the founder's own Claude Code session. The scout, the fact-checker and the critic are subagents of the Claude the founder is already using. The plugin holds no API key, calls no outside service to score anything, and installs nothing.

## The subagents

All live in `agents/`. Each has one job, a fixed delegation message, a fixed output file, a short final message and a turn limit. The main conversation is the only one that talks to the founder (Claude Code does not give subagents the question tool).

| Subagent | Job | Tools | May | May not |
|---|---|---|---|---|
| `scout` | Find what is current for one stage and country, and what changed in the last 12 months (rules, guidance, tools) | WebSearch, WebFetch, Read, Write | Search, open pages, write the freshness note and its pending sources | Write the stage output, give advice, state anything from memory |
| `market-researcher` | Research problem, customers, competitors, bottom-up market size | WebSearch, WebFetch, Read, Glob, Grep, Write | Search, open pages, write the research report | Recommend for or against the idea, use an uncited number |
| `devils-advocate` | Argue against the idea; judge the founder's answers | WebSearch, WebFetch, Read, Glob, Grep, Write | Raise evidence-backed objections, refuse illegal ideas, recommend kill | Praise, raise an objection without evidence, close an objection on a vague answer, change state |
| `funding-researcher` | Find real funders and verify each on its own site | WebSearch, WebFetch, Read, Glob, Grep, Write | Search, open provider pages, write the options table | List a funder it could not verify, rank or recommend |
| `fact-checker` | Check each claim against its cited source, and each model figure against `model-summary.json` | Read, Glob, Grep, WebFetch, WebSearch, Write | Open sources, write a claim-by-claim report | Edit the output, add sources, judge quality |
| `critic` | Score against the rubric, list required changes | Read, Glob, Grep, Write | Read files, write the score report | Use the web, edit the output, pass on intent |

Why the tool lists look like this:

- **Subagents that read the web have no shell and no Edit tool.** They read untrusted pages, so they get nothing that can run a command. They cannot change `state.json` or `sources.json`. They write new sources to a pending file (`[N1]`, `[N2]` keys), and the main conversation moves them into the ledger with `state.py merge-sources`, which gives stable ids and rewrites the citations.
- **The critic has no web tools.** It scores what is on the page. Whether a claim is true is the fact-checker's job.
- **Write is granted so each subagent can save its own report.** Their prompts name the only files they may write. The tool itself is not limited to those paths; that is a known gap, covered in "Limits of this design".
- **No model is pinned.** Subagents run on the session's model. Cheaper models for the scout or the fact-checker might save money; that has not been measured, so it is not configured.

## State

All state is in the founder's project folder, created in their working directory.

```
accelerator/<idea-slug>/
  state.json                 machine state (schema below)
  README.md                  dashboard for the founder, rebuilt from state after every change
  sources.json               the ledger: every source used
  founder.md                 only in file mode: the founder's answers and gate policy
  00-intake/                 answers.md (the founder's words), intake.md
  01-market-research/        market-research.md
  02-devils-advocate/        case-against.md, objections.md (mirror of state), answers-r<n>.json
  03-positioning/            positioning.md
  04-capital-plan/           capital-plan.md, budget.csv
  05-financing-map/          options.md, financing-map.md
  06-forecast-valuation/     assumptions.json, model.xlsx, model-summary.json, valuation-explained.md
  07-investor-deck/          outline.md, deck.json, deck.html, numbers.md, build-report.txt, deck.pdf, shots/
  08-launch-kit/             landing/index.html, landing/PUBLISH.md, instagram-analysis.md,
                             social-plan.md, content-calendar.csv, content-calendar.md,
                             content-tools.md, tools.md, check-report.txt,
                             higgsfield-prompts.md, and fulfilment.md or chatbot/
  research/freshness/        <stage-id>.md, one per stage, written by the scout
  reviews/                   <NN>-<stage-id>.factcheck.md, <NN>-<stage-id>.critic-r<round>.md
  archive/                   earlier versions of stages 0 to 2 after a rework
```

### `state.json`

```json
{
  "schema_version": 1,
  "idea_slug": "example-idea",
  "created": "2026-12-01T20:00:00Z",
  "updated": "2026-12-01T21:30:00Z",
  "founder": {
    "country": "Lebanon",
    "capital_usd": 5000,
    "hours_per_week": 20,
    "skills": ["design", "sales"],
    "team": ["solo"]
  },
  "idea": { "one_liner": "...", "type": "product | service | software | marketplace" },
  "stages": {
    "<stage-id>": {
      "status": "pending | in_progress | awaiting_gate | passed | skipped | killed",
      "rounds": 0,
      "factcheck_round": 0,
      "critic_score": null,
      "critic_pass": null,
      "gate": { "decision": "pass | revise | stop | rework | kill | null", "at": null, "note": null }
    }
  },
  "objections": [
    {
      "id": "O1",
      "text": "...",
      "kind": "competitor | failure_pattern | unit_economics | founder_constraint | legal | other",
      "evidence": ["S4"],
      "severity": "fatal | major | minor",
      "status": "open | answered | closed | conceded",
      "founder_answer": null,
      "rebuttal": null,
      "closing_reason": null,
      "rounds": 0
    }
  ],
  "recommendation": { "value": "proceed | rework | kill | refuse | null", "reason": null, "would_change_mind": [] },
  "verdict": "undecided | proceed | proceed_against_advice | rework | killed | refused",
  "reworks": 0
}
```

Fields that are less obvious, and why they exist:

- `factcheck_round` and `critic_pass` let the script know which loop step comes next without guessing.
- `kind` on an objection says which line of attack it came from. Only `unit_economics` and `founder_constraint` objections may have no outside source, because they argue from the founder's own numbers.
- `rebuttal` holds why an answer did not close an objection. The founder is always told why.
- `recommendation` is the devil's advocate's view; `verdict` is the outcome after the founder decides. Keeping both makes it visible when a founder continues against advice (`proceed_against_advice`).

### `sources.json`

```json
{ "schema_version": 1,
  "sources": [ { "id": "S1", "url": "...", "title": "...", "publisher": "...",
                 "published": "2026-03-05", "retrieved": "2026-12-01",
                 "stage": "market-research", "added_by": "market-researcher" } ] }
```

Ids are stable: the same URL (after removing tracking parameters, fragments and a trailing slash) always gets the same id. Documents cite sources as `[S12]`.

### The state tool

`scripts/state.py` is standard-library Python with a `--self-test`. It is the only writer of `state.json`, `sources.json`, `README.md` and `objections.md`. Its commands:

| Command | What it does | What it refuses |
|---|---|---|
| `init` | Creates the project folder | A bad slug |
| `set-intake` | Saves the founder's facts | Negative money, more than 168 hours a week |
| `add-source`, `merge-sources` | Adds sources with stable ids; rewrites `[N1]` to `[S7]` | A source with no URL, title or publisher |
| `stage` | Starts or skips a stage | Starting a stage before the earlier ones passed; skipping stages 0 to 2 |
| `check` | Citation lint; marks the fact-check applied for the round | A citation not in the ledger, a leftover `[N..]`, a missing fact-check report |
| `record-critic` | Reads the critic's report header and records the round | Running before the fact-check; a fourth round |
| `gate` | Records the founder's decision | A decision before the reviews exist; passing the devil's advocate with unanswered objections or after a refusal |
| `objections-add`, `objections-answer`, `objections-judge` | The objection list and the debate | Closing an unanswered objection; a `proceed` recommendation while a fatal objection, or more than one major objection, is not closed |
| `refuse`, `rework` | Ends a run for an illegal idea; archives stages 0 to 2 for a changed idea | |
| `next` | Prints the next stage and step as JSON | |
| `validate`, `render`, `slug`, `hook` | Schema check; rebuild the dashboard; make a slug; the hook entry point | |

Every write validates the whole state first, is atomic (write to a temporary file, then rename), takes a file lock, and rebuilds the dashboard.

## Scripts, and how a skill calls them

Four scripts do the work that must not be left to a model's arithmetic or memory. Each is standard-library Python 3 (nothing is installed on a founder's machine), and each has a `--self-test`.

| Script | Lives in | What it does |
|---|---|---|
| `state.py` | `scripts/` (shared by every skill) | Owns the state, the ledger and the order of the loop |
| `build_model.py` | `skills/forecast-valuation/scripts/` | Turns `assumptions.json` into `model.xlsx` and `model-summary.json`, then re-opens the workbook and re-checks every formula |
| `build_deck.py` | `skills/investor-deck/scripts/` | Checks `deck.json` and builds the single-file `deck.html`; lists every figure with its source line |
| `check_kit.py` | `skills/launch-kit/scripts/` | Checks the landing page, the calendar, the Instagram analysis, the AI tools sums and the citations; makes the readable calendar |

Skills reach them through the two path variables Claude Code substitutes in a plugin skill's text and in its `allowed-tools` rules:

- `${CLAUDE_PLUGIN_ROOT}` for what the whole plugin shares: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`.
- `${CLAUDE_SKILL_DIR}` for what belongs to one skill: its own script, its `rubric.md`, its `references/` and `assets/`.

Each skill's `allowed-tools` lists exactly the commands its text tells Claude to run, written the same way, so the scripts run without a permission prompt and nothing else is pre-approved. A skill with one script writes the rule on one line; a skill with two uses a YAML list.

## One place for the company's numbers

Stage 6 is the only place where the company's own numbers are computed. `build_model.py` writes them twice: as live formulas in `model.xlsx` for the founder, and as text in `model-summary.json` for everything that cannot open a spreadsheet. That file holds each case's results (`scenarios`), every input as the model used it (`inputs`, each labelled `founder`, `source` or `agent_assumption`), the comparables and the script's own warnings.

Three rules follow from it:

- In `valuation-explained.md`, a model result is marked `(model)` and must equal the value in `model-summary.json`. The fact-checker and the critic both check this.
- The deck takes its numbers from two places only: the ledger for published facts, and `model-summary.json` for the company's own figures. The amount it asks for is the investment in the model, in the month the model has it.
- A valuation the model does not support cannot appear later. If the model warns that a round does not fit venture-style returns, the explanation and the deck both say so.

## What may enter this repo

- Nothing without a clear licence. The deck engine is a port of Samir Kassir's own presentation code. The two embedded typefaces are under the SIL Open Font License, and their licence texts are in `skills/investor-deck/assets/fonts/`.
- No personal data about the author beyond his name and site. No photos of him. No logos or brand imagery of other companies.
- Every figure in a bundled reference note was read on its publisher's page on the date the note gives. Samples are labelled as illustrations at the top, and say which of their contents are made up.
- The content rules in `skills/stage-loop/SKILL.md` (plain English, no invented numbers, labelled assumptions, the banned words) apply to this repo's own documents as well as to what the plugin writes.

## How a run resumes

Nothing is remembered between sessions. `/accelerator:start` runs `state.py next`, which reads only the disk and answers with a stage and a step:

| What is on disk | Step |
|---|---|
| Stage is `awaiting_gate` | `gate` |
| No `research/freshness/<stage>.md` | `scout` |
| The stage's main output file does not exist | `generate` |
| Output exists, `factcheck_round` is not ahead of `rounds`, no critic round yet | `fact-check` |
| Same, after a failed critic round | `revise` |
| `factcheck_round` is ahead of `rounds` | `critic` |

So a run that was interrupted anywhere picks up at the step it was on. If it stopped halfway through a revision, the `revise` step is repeated; revisions are "make the listed changes", so repeating one is safe.

## Stop conditions

- **Per stage:** at most 3 critic rounds. If the output still fails, the founder sees exactly what is weak and decides.
- **Per objection:** at most 3 answer rounds. An objection not closed by then stays open.
- **Per subagent:** a `maxTurns` limit and a search budget in its prompt. A subagent that cannot finish reports what it has.
- **Per run:** a gate decision of `stop`, `kill` or `rework`; a refusal; `--until <stage>`; or all stages passed or skipped.
- **Hard guards in code:** no stage starts before the earlier ones pass; nothing after `devils-advocate` starts until that gate is passed; a refused or killed run cannot continue.

## The devil's advocate, in detail

This stage is the product's main promise, so more of it is enforced in code.

1. The subagent works through six lines of attack (a named competitor, documented failure patterns, unit economics from the founder's own numbers, the founder's limits, law and rules, other dependencies). Each objection needs a ledger source or the founder's own numbers; `state.py` rejects one without.
2. The case is fact-checked and scored against a rubric in which flattery is an automatic fail.
3. The founder answers. The main conversation only relays: it never answers for the founder and never softens an objection.
4. The subagent judges. An objection closes only on an answer that is specific, backed (checkable evidence or a concrete plan with cost, date and a failure test) and on point. Otherwise it stays open with a written reason. `state.py` rejects closing an objection that has no answer.
5. The recommendation follows a fixed rule: `kill` if a fatal objection is not closed; `rework` if two or more major ones are not; otherwise `proceed`. `state.py` rejects a `proceed` that breaks the rule. A `kill` or `rework` must list what would change it.
6. A closing audit by the critic checks the closures once more.
7. The founder decides. They may continue against a `kill` or `rework`; the verdict then reads `proceed_against_advice`, the dashboard says so, and the open objections are carried into later stages. A refusal for an illegal or harmful idea cannot be overridden.

## Staying current

This is a core promise: the output stays current even if the repo is not updated. It is kept in four ways.

1. **Every stage starts with the scout, before anything is generated.** All nine stages do, including the three that build files with scripts. `state.py next` answers `scout` for any stage that has no freshness note, so the step cannot be skipped by accident.
2. **The scout always asks what is new.** On top of the stage's own questions, it looks in every stage for rules or platform guidance that changed in the last 12 months and for tools, data sources or programmes that are new, for that stage and that country. It reports them on two fixed lines, `Changed rules:` and `New tools:`.
3. **Bundled notes are a dated fallback, never the final word.** Every file in `skills/<stage>/references/` has a date at the top. Notes about the outside world say "Last checked", carry their source URLs, and say that the scout's note wins. Notes that only describe the plugin's own formats or methods say "Last reviewed" and say that they hold no outside facts.
4. **A failed check is visible.** If the scout cannot reach the web, the stage output opens with a line saying the freshness check failed and which dated notes were used. A single page that could not be read is listed under "What we could not find", and a bundled line used in its place carries its "as of" date.

The launch kit depends on more live pages than any other stage (platform ranking pages, ad minimums, hosting steps, tool prices), so its scout works from a written brief, `skills/launch-kit/references/scout-brief.md`, with a larger search budget.

## Running without a founder at the keyboard (file mode)

For evals and scripted runs, the founder's answers and gate choices come from `founder.md` in the project folder. The format and the commands are in [docs/headless.md](docs/headless.md). In file mode the agent never invents an answer: a fact that is not in the file is recorded as a gap, and an objection the file does not address gets the answer `No answer given.`, which can never close it.

## The one hook

`hooks/hooks.json` registers a single `PostToolUse` hook on `Write` and `Edit`, narrowed with `if` to JSON files inside `accelerator/<slug>/`. It runs `state.py hook`, which validates `state.json` and `sources.json` and, if they are invalid, exits 2 so Claude sees what is wrong and is told to use the state tool.

Why it exists: every instruction says to change state only through `state.py`, but an instruction can be ignored. The hook catches a direct edit that leaves the state invalid. It cannot block the edit (a `PostToolUse` hook runs after the tool), and it does not catch a direct edit that happens to be valid. It exits 0 on anything unexpected so it never interferes with unrelated work. No other hook is used: the ordering rules are enforced inside `state.py`, where they can be tested.

## Evals

`evals/` holds cases in the native `claude plugin eval` format. Each case is a founder's opening message plus graders that check behaviour: which tools were and were not called, which files exist, what `state.json` says, and short judge rubrics for the final reply. See [evals/README.md](evals/README.md).

## Limits of this design

- **Prompts are not guarantees.** The code enforces order and the shape of the state. It cannot enforce that a subagent's research is thorough or that a rubric was applied wisely. The evals measure this; they do not prove it.
- **A subagent's Write tool is not limited to its own files.** Its prompt names the files it may write, and Claude Code's permission prompts still apply in interactive sessions.
- **The fact-checker can only check what it can open.** A paywalled or blocked source is marked `unreachable`, and the claim is kept only with a visible warning.
- **A founder's private facts are taken on their word.** The devil's advocate says so in the closing reason when it accepts one.
- **Cost.** One stage starts three to five subagents, and a failed critic round repeats two of them. A full run uses many times the tokens of a chat. Runs can be stopped at any gate and resumed.
- **Country coverage depends on the web.** Where little is published about a market, the output will say "What we could not find" more often than it gives numbers.
- **A model is not a prediction.** The forecast is arithmetic on stated assumptions. For a company with no sales yet, most inputs are estimates, and the explanation says which. The workbook was opened in Excel during the build; other spreadsheet programs were not tested.
- **The deck's on-screen check needs a browser.** `build_deck.py` uses a local Chrome, Chromium or Edge to look for text that overflows and to make the PDF. Without one, the deck is still built, and the gate summary says the slides were not checked on screen. The embedded fonts cover Latin script only.
- **The launch kit checks what a machine can check.** `check_kit.py` reads the page's structure and the calendar's arithmetic. Whether the page looks good and the hooks sound like the founder is left to the critic and to the founder.
- **Not advice.** The output is research and planning material. It is not legal, tax or financial advice.
