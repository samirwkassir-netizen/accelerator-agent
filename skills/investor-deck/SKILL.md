---
name: investor-deck
description: Stage 7 of the Accelerator. Builds the founder's investor deck as one animated HTML file that opens offline in any browser (not PowerPoint), 10 to 14 slides, with the story order Y Combinator and Sequoia publish and numbers taken only from the fact-checked sources ledger and the forecast model's summary. Use after forecast-valuation has passed, or when the founder asks for a pitch deck, investor deck or slides for an existing Accelerator project.
argument-hint: "[project-slug]"
allowed-tools:
  - Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
  - Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/build_deck.py" *)
---

# Stage 7: investor deck

Arguments: $ARGUMENTS

Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`.

In this file, BUILD always means this command, typed in full with the quotes:

`python3 "${CLAUDE_SKILL_DIR}/scripts/build_deck.py"`

It needs only Python 3 and its standard library. It never needs Node, a package install or the internet.

Then run the loop's steps 0 to 5 with the parameters below. One rule holds through all of them: **a number reaches a slide from two places only, the sources ledger (`P/sources.json`) and the model summary (`P/06-forecast-valuation/model-summary.json`).** You never work out a forecast or a valuation yourself.

## Stage parameters

- Stage id `investor-deck`, folder `07-investor-deck/`.
- Needs: `forecast-valuation` passed. If it was skipped, the deck has no forecast slide and no valuation, and says so in the notes.
- Reads: `P/state.json`, `P/sources.json`, `P/00-intake/intake.md`, `P/01-market-research/market-research.md`, `P/02-devils-advocate/objections.md`, `P/03-positioning/positioning.md`, `P/04-capital-plan/capital-plan.md`, `P/05-financing-map/financing-map.md`, `P/research/freshness/investor-deck.md`, and, if they exist, `P/06-forecast-valuation/model-summary.json` and `valuation-explained.md`.
- Writes: `P/07-investor-deck/outline.md`, `deck.json`, `deck.html`, `numbers.md`, `build-report.txt`, and `deck.pdf` and `shots/` when a browser is found.
- Rubric: `${CLAUDE_SKILL_DIR}/rubric.md`
- References, all in `${CLAUDE_SKILL_DIR}/references/`: `deck-story.md` (slide order and what each slide must answer; a dated fallback that the scout's note overrides), `house-style.md` (words, numbers, motion), `deck-schema.md` (every slide type and its limits).
- Example: `${CLAUDE_SKILL_DIR}/assets/sample-deck.json`, built as `${CLAUDE_SKILL_DIR}/examples/sample-deck.html`. It is a stand-alone illustration with made-up figures.

How to read `model-summary.json`: `scenarios.bear`, `scenarios.base` and `scenarios.bull` hold each case's results (revenue by year, customers, break-even month, cash, and the three valuations). `inputs` lists every input as the model used it (price, costs, team pay, the investment and its month), each with `basis` and `source_id`. `warnings` are the model's own doubts. Rates and shares are fractions: 0.5 means 50 percent.

## Scout questions (step 1)

1. Do these five pages still say what `deck-story.md` says about slide order, what each slide holds, and slide design? Give the address and today's date for each, and list anything that changed. (The five addresses are in the Sources table of that file.)
2. Have Y Combinator or Sequoia published newer guidance on seed decks or pitching since the "last checked" date in `deck-story.md`? Only their own sites count.
3. For a first round in <country> at this size (<amount the financing map points to>), what do the investors and programmes named in `05-financing-map/` ask for in a deck or an application, on their own pages?
4. Is there a rule in <country> about what a company may claim to investors when raising money from individuals (for example a required risk warning), and has it changed in the last 12 months? Use the regulator's own page. If the answer needs a lawyer, say so.
5. Do the investors and programmes in question 3 now ask for a set format or a tool (an online form, a slide limit, a PDF only, a video pitch)? Report each from its own page with the date.

## Generate (step 2)

You write the deck yourself. Read the three reference files first. The scout's notes win over `deck-story.md` where they differ.

### 2.1 Collect the facts

Read the inputs listed above. Write down, for your own use, the answer to each of the five questions with where it comes from:

| Question | Where the answer is |
|---|---|
| What does the company make, and for whom? | `03-positioning/`, `state.json` (`idea.one_liner`) |
| Why now? | `03-positioning/`, `01-market-research/` |
| How big? | `01-market-research/` (the bottom-up market size) |
| Why you? | `00-intake/intake.md`, `state.json` (`founder`) |
| How much, and what does it get you? | `06-forecast-valuation/model-summary.json` (`inputs`: the investment and its month; `scenarios`: what the model shows it buys), `05-financing-map/` for who to ask |

Rules for numbers. They are not negotiable.

1. A number goes on a slide only if it is one of these two things:
   - **a published fact** that an earlier stage cited and the fact-checker verified. It is in `sources.json` through its ledger id. Market counts, competitor facts and prices of other companies come from here.
   - **a model figure** from `06-forecast-valuation/model-summary.json`: a result under `scenarios`, or an input under `inputs`. Price, cost to serve, margin, team pay, forecast revenue, customers, break-even, cash, the valuation range, the amount to raise and its month all come from here, even when an earlier document also states them. The model summary is the single place for the company's own numbers.

   The only other figures allowed are the founders' own history on the `title` and `team` slides (years of experience, the date), taken from `00-intake/intake.md`. Nothing comes from your memory, from the capital plan directly, or from a calculation of your own beyond the simple sums in rule 3.
2. Copy each number exactly. Round only to shorten it, by ordinary rounding to the unit you show: 194,797 may be written `$195k` or "about $195,000". Never round a step further up than that.
3. A sum you show must be made of numbers that pass rule 1, and the slide or its notes show the sum (customers times price, pay times months, lines that add up to the ask). The build script recomputes the simple ones.
4. Every slide that shows a number has a `source` line: the ledger id, like `Central registry, 2025 [S12]`, or the model file and case, like `Model, base case: 06-forecast-valuation/model-summary.json`.
5. A forecast is marked as a forecast and names its case. Use the base case for the headline figure, and show bear and bull beside it when there is room.
6. Traction is only what intake records as already real and the model carries as a starting figure (`starting_customers`). If there is none, say so on the slide and show the plan with dates in a `timeline`. Never invent customers, revenue, pilots, partners or quotes.
7. An assumption stays an assumption. If the input's `basis` in the model summary is `founder` or `agent_assumption`, the source line says `Assumption (founder)` or `Assumption (agent)` before the file name.
8. **The ask is the model's ask.** The amount on the `ask` slide equals the `round_amount` input in the model summary, and the date matches `round_month` in the base case. Do not ask for more than the model contains, and do not present the round as venture capital when the model says it is not: if `warnings` says the investor's share on the VC method is above half, or the VC-method value is below zero, the ask slide names the kind of funder the financing map and `valuation-explained.md` point to (for example one angel, a grant or a loan), and the notes say plainly that this is not a venture round and why. If the model has no investment (`round_amount` is 0), the deck has no ask for money: the last slide says what the founder wants instead (an introduction, a pilot customer, advice).
9. If an objection in `objections.md` is `conceded` or still `open` and it bears on a slide, the notes for that slide say how the founder answers it. Do not hide it.

### 2.2 Write the outline

Write `P/07-investor-deck/outline.md` before any slide. Use the order in `deck-story.md` and bend it only for the reasons that file gives.

```
# Deck outline: <company>
Written on: YYYY-MM-DD. Slides: <n>. Clicks: <n>. Speaking time: about <n> minutes.

## The pitch in two sentences
<what the company makes and for whom; why it will work>

## The five questions
| Question | Answer in one line | Slide |

## Slides
| # | Type | The one idea | On screen | Clicks | Numbers and their source | What the founder says |

## What we left out, and why

## Warnings we kept
<each warning from the build that was not fixed, with the reason. "none" if none>
```

### 2.3 Write deck.json

Follow `deck-schema.md` exactly. Start from the shape of `assets/sample-deck.json`; do not copy its words or its numbers.

- 10 to 14 slides. Title first, team near the end, the ask last (or the ask, then use of funds).
- One idea per slide. 15 words or fewer on screen where the type allows. The detail goes in `notes`.
- `notes` on every slide, written as speech in the founder's voice, about 30 to 40 words each and about 450 in all. Say "Click" where a build needs one.
- On every chart the `headline` states the conclusion in words.
- `accent`: the founder's brand colour if positioning gives one and it passes the contrast check. Otherwise leave the default.
- Pictures only if the founder supplied the files. Never a logo of another company.
- Do not set `illustrative`. It is for sample decks.

### 2.4 Build and look

1. Build:

   `BUILD "P/07-investor-deck/deck.json" --ledger "P/sources.json" --check-render --shots "P/07-investor-deck/shots" --pdf "P/07-investor-deck/deck.pdf" --numbers "P/07-investor-deck/numbers.md" --report "P/07-investor-deck/build-report.txt"`

   It checks `deck.json`, writes `deck.html` next to it, looks for text that overflows, saves one picture per slide and a PDF, lists every figure with its source line in `numbers.md`, and saves what it printed in `build-report.txt`.
2. Fix every line that starts with `error:` or `render:` in `deck.json` and build again. An error means nothing was written. Do not edit `deck.html` by hand, and do not weaken a check to get past it.
3. Read every `warning:` line. Fix the cause, or list the warning under "Warnings we kept" in the outline with the reason.
4. Look at the result. Open each file in `shots/` with the Read tool, one per slide, at its last step. Check: the one idea is obvious at a glance, nothing overlaps or is cut off, the type is large, each chart reads without study, the source line is there under every number.
5. If the report says no browser was found, there are no shots and no PDF. Read `deck.json` once more against the limits in `deck-schema.md`, and tell the founder in the gate summary that the slides were not checked on screen and that they can make the PDF themselves (open `deck.html?print`, then print to PDF).
6. Read `numbers.md` line by line against your notes from 2.1. Every figure must trace to the ledger or to `model-summary.json`. A line that says `NO SOURCE` is a slide to fix. A figure you cannot find in either place comes off the slide.

Stop when the build has no errors, the render check passes (or no browser exists), and you have looked at every slide.

## Fact-check and critic (steps 3 and 4)

Files to check: `deck.json`, `outline.md`, `numbers.md`. `numbers.md` lists every figure on screen with its source line. The fact-checker checks each figure sourced to the ledger against its source, and each figure sourced to the model against `P/06-forecast-valuation/model-summary.json` (it knows that file). `deck.html` is built from `deck.json` and is not checked separately.

Files to score: `deck.json`, `outline.md`, `numbers.md`, `build-report.txt`.

After any change to `deck.json`, in any round, run the build command in 2.4 again so that `deck.html`, `numbers.md` and `build-report.txt` match it before `STATE check` and before the critic reads them.

## Gate summary (step 5)

- The file to open: `P/07-investor-deck/deck.html` (double-click it; it works offline). The PDF to send by email: `deck.pdf`.
- Slides, clicks, and speaking time from the build report.
- The five questions, each with the slide that answers it.
- Every number that is a forecast or an assumption, with its case.
- The ask: the amount, the month, the kind of funder, and what the model says about it (the base-case value on each method, copied from the model summary, and any warning that still stands).
- What the deck does not have and why (for example no traction yet), and any objection the notes answer.
- How to present: Right arrow, Space or a clicker moves on. Left goes back. `F` is fullscreen. `N` shows the notes and a timer (they show on the projector too, so use them to rehearse).

The gate for this stage is a rehearsal, not a read. Before asking for the decision, ask the founder to open the deck, press `N`, and present it out loud once from the first slide to the last. They pass the gate when they have clicked through every slide and can present it in about three minutes. If they run long or stumble on a slide, the decision is `revise`, and their note says which slides.

In file mode there is no rehearsal: apply the gate policy in `founder.md`, and put in the note that the founder has not yet rehearsed the deck.

## If something is missing

- **No model** (stage 6 was skipped, so there is no `model-summary.json`): build the deck without a forecast slide and without a valuation. Only then may the price and the costs come from `04-capital-plan/capital-plan.md` and the amount to raise from `05-financing-map/financing-map.md`, each with that file in the source line. Say in the gate summary that the deck has no forecast and that its money figures were not run through the model.
- **No market size from the bottom up:** do not use a top-down number in its place. Leave the market slide out, list it under "What we left out", and tell the founder which counts are missing.
- **The founder wants a claim you cannot source:** leave it out and tell them what source would let it in.
- **The founder asks for PowerPoint:** this stage makes HTML and a PDF. Say so. The PDF opens everywhere and can be imported into slide software.
