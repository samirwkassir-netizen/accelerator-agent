# Stage 7: investor deck

Command: `/accelerator:investor-deck`. Skill: [skills/investor-deck](../../skills/investor-deck/SKILL.md).

## What it does

It builds the pitch deck as one animated HTML file, `deck.html`. It is not a PowerPoint file. It opens in any browser with a double-click, works with no internet, and carries its own fonts and motion inside the one file. It has 10 to 14 slides, speaker notes for a three-minute pitch, and a PDF version to send by email.

Every number on a slide comes from one of two places: the fact-checked sources ledger, or the summary of the forecast model from stage 6. The deck stage never works out a forecast or a valuation of its own.

## Why it exists

By this stage the founder has the research, the positioning, the plan, the funding map and the numbers. The deck is where they become one story an investor can follow in a few minutes. Because every earlier stage cited its sources, every number on a slide can be traced back, and the deck cannot quietly grow a figure that the model does not contain.

The same rule covers the ask. The amount on the last slide is the investment in the model, in the month the model has it. If the model shows the round does not fit venture-style returns, the slide names the kind of funder that does fit and the notes say why.

## The story it tells

A deck is finished when a stranger can answer five questions after one read: what does the company make and for whom, why now, how big can it get, why these founders, and how much is being raised and what it gets them.

The slide order is drawn from what Y Combinator and Sequoia Capital publish: Aaron Harris's seed deck template, Michael Seibel's "How to Pitch Your Company", Kevin Hale's "How to design a better pitch deck" and Sequoia's "Writing a Business Plan". The skill's note on these pages, [deck-story.md](../../skills/investor-deck/references/deck-story.md), gives each address and the date it was last checked. The scout opens the pages again before every run, and what it finds wins over the note.

## What goes in

- The outputs of stages 0 to 6. Published facts come through the ledger. The company's own numbers (price, costs, forecast, break-even, the ask) come through `06-forecast-valuation/model-summary.json`.
- The objections that are not closed. Where one bears on a slide, the speaker notes say how the founder answers it.
- The scout's freshness note: whether the published guidance on decks has changed, what the funders named in the financing map ask for in a deck or an application, and any rule in the founder's country on what may be claimed to investors.

## What comes out

In `07-investor-deck/`:

- `outline.md`: the pitch in two sentences, the five questions with the slide that answers each, and what was left out and why. It is written before any slide.
- `deck.json`: the deck as data, one entry per slide, each with its notes and, where it shows a number, its source line.
- `deck.html`: the deck itself. Right arrow or Space moves on, `F` is fullscreen, `N` shows the notes and a timer.
- `numbers.md`: every figure on every slide with its source line, listed by the build script.
- `build-report.txt`, and `deck.pdf` and one picture per slide when a browser is found on the machine.

## How quality is checked

- **By the build script.** It refuses to build a deck with a number that has no source line, more than 14 slides, too many words for a slide type, a slide with no notes, an em dash or an emoji, a citation that is not in the ledger, or sums that do not add up (market size, price times volume, use of funds against the ask). When a browser is available it opens the result and reports any text that overflows.
- **By the fact-checker.** Each figure sourced to the ledger is checked against its source. Each figure sourced to the model is checked against `model-summary.json`.
- **By the critic.** [Ten criteria](../../skills/investor-deck/rubric.md): one idea per slide, few words, every number from the ledger or the model, the five questions, order and length, plain and honest words, honest traction and forecast, an ask the model supports, speaker notes, and a clean build. Automatic fails include invented traction, a forecast drawn as fact, a number that is in neither the ledger nor the model, an ask that differs from the model's, borrowed credibility, and an invented person or quote.
- **At the gate.** The gate is a rehearsal, not a read. The founder opens the deck, presses `N`, and presents it out loud once. If they run long or stumble on a slide, the decision is `revise`.

## Example output

The excerpt below is illustrative. It is two slides from the sample bundled with the skill, for a made-up agency. The figures come from the sample model in stage 6; they are not research.

```json
{
  "type": "stat",
  "kicker": "Forecast, base case",
  "value": "12",
  "label": "months to break even in the base case. In the bear case, 29.",
  "source": "Illustrative. Sample model: 06-forecast-valuation/model-summary.json.",
  "notes": "In the base case we break even in month twelve. If sales are slow and clients leave faster, it takes 29 months. We show you both."
},
{
  "type": "ask",
  "amount": "$20,000",
  "terms": "from one angel, in January 2028. Not a venture round.",
  "milestones": ["A second account manager from August 2028", "38 clients by December 2028", "57 clients by December 2029"],
  "source": "Illustrative. Sample model, base case: 06-forecast-valuation/model-summary.json."
}
```

The built sample is [skills/investor-deck/examples/sample-deck.html](../../skills/investor-deck/examples/sample-deck.html). Download it and open it in a browser.
