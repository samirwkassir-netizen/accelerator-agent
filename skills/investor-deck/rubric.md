# Rubric: investor deck

The critic scores `07-investor-deck/deck.json`, `outline.md`, `numbers.md` and `build-report.txt`. `deck.html` is built from `deck.json` by the build script and is not scored on its own.

What each file is:

| File | What it is |
|---|---|
| `07-investor-deck/deck.json` | The deck as data. Each slide has a `type`, the text on screen, `notes` (what the founder says) and, where it shows a number, a `source` line. |
| `07-investor-deck/outline.md` | The story outline the slides were written from. |
| `07-investor-deck/numbers.md` | Every figure on every slide with its source line, made by the build script. |
| `07-investor-deck/build-report.txt` | The build script's output: errors, warnings, words on screen per slide, minutes of notes, and the render check. |
| `06-forecast-valuation/model-summary.json` | The model's results (`scenarios`), its inputs as used (`inputs`) and its own doubts (`warnings`). A figure sourced to "the model" must be in here. Rates and shares are fractions: 0.5 means 50 percent. |
| `sources.json` | The ledger. A source line that cites `[S12]` must match an id in it. |
| `reviews/07-investor-deck.factcheck.md` | The fact-check report. |

"On screen" means every text field of a slide except `notes`, `source` and `alt`. The build report gives the word count per slide; use it, do not recount by eye. Figures on the `title` and `team` slides are the founders' own history and are checked against `00-intake/intake.md`.

Scale: each criterion scores 2 (pass), 1 (partly) or 0 (fail). The stage passes when there is no automatic fail, no criterion at 0, and the total is at least 80% of the maximum.

## C1. One idea per slide
- Pass: every slide makes one point, and that point can be said in one short sentence taken from its headline or main text. No slide joins two topics (for example team and ask, or market and competition).
- Partly: one or two slides carry a second idea.
- Fail: three or more slides carry two ideas, or any slide is a list of unrelated facts.

## C2. Few words
- Pass: the build report shows no slide over its limit, and `title`, `statement`, `stat` and `closing` slides are at 15 words or fewer on screen. Detail sits in `notes`.
- Partly: one or two single-idea slides are between 16 and 22 words.
- Fail: any slide is a paragraph, or the build report lists a word-limit error or more than two word warnings.

## C3. Every number comes from the ledger or the model, and matches it
- Pass: every figure in `numbers.md` has a source line. Each source line names a ledger id that exists in `sources.json`, or `06-forecast-valuation/model-summary.json` with the case. Each figure equals the value in that place after ordinary rounding to the unit shown. Check every figure on the traction, market, business-model, forecast, ask and use-of-funds slides against `model-summary.json` and the fact-check report. A sum on a slide is made only of such figures and is shown.
- Partly: all figures are sourced and match, but a source line is vague (for example "company data" with no file).
- Automatic fail: a number on screen that is in neither the ledger (through its cited source and the fact-check report) nor `model-summary.json`. A number on screen with no source line. A figure that differs from its source, or is rounded further up than ordinary rounding. A claim the fact-check report marks `not_supported`, `uncited` or `corrected` that is still on a slide unchanged.

## C4. The story answers the five questions
- Pass: a reader of the on-screen text alone can answer all five: what the company makes and for whom; why now; how big the market is, counted from the bottom up; why these founders; how much is being raised and what it gets them. The critic names the slide that answers each.
- Partly: four of five are answered on screen, the fifth only in notes.
- Fail: two or more are missing, or the first three slides do not say what the company does.

## C5. Order and length
- Pass: 10 to 14 slides. A `title` slide first. The ask (or the ask followed by use of funds, or a closing) last. The team near the end. Problem before solution. The order follows `outline.md`. No more than about 25 clicks in all (count the builds described in the outline).
- Fail: no title, no ask, or the order jumps so that a slide depends on one that comes later.
- Automatic fail: more than 14 slides.

## C6. Plain and honest words
- Pass: a 15-year-old could read every slide. No slogans, no hype ("revolutionary", "disrupt", "world-class", "game-changer", "seamless", "unlock", "empower", "elevate", "leverage" as a verb), no jargon or unexplained acronyms, no exclamation marks, no em dashes, no emojis, no rhetorical questions as headlines, no quotes from famous people, no claim to be "the Uber of" anything unless the outline argues it. Chart headlines state the conclusion in words.
- Partly: one or two slips.
- Fail: three or more slips, or the title or closing line is a slogan.
- Automatic fail: borrowed credibility, meaning the name or logo of an investor, customer, partner, university or employer used to imply backing that the ledger or intake does not support. Any logo of another company used as decoration.

## C7. Honest traction and honest forecast
- Pass: traction shown is real and dated, or the deck says plainly there is none yet and shows progress instead. Every projected figure is marked as a forecast (`forecast: true`, and the word "forecast" or the case name on screen) and names its case. The market slide shows the sum behind each number.
- Partly: all true, but a forecast slide does not say which case it is.
- Automatic fail: invented traction (customers, revenue, users, growth, pilots, waiting lists, letters of intent or partnerships that intake and the model do not record). A forecast shown as fact (a projected figure not marked as a forecast, or drawn as an actual bar or a solid line). An invented person, quote or testimonial.

## C8. The ask is the one the model supports
- Pass: the amount on the `ask` slide equals the `round_amount` input in `model-summary.json`, and its date matches `round_month` in the base case. Use of funds adds up to the ask, and each line is made of model figures. Where `warnings` in the model summary says the round does not fit venture-style returns, the slide names another kind of funder and the notes say this is not a venture round and why. If the model has no investment, the deck asks for no money. If stage 6 was skipped, the ask comes from the financing map and the notes say it was not run through a model.
- Partly: the amount and date match, but a use-of-funds line cannot be rebuilt from model figures.
- Automatic fail: an ask that is larger than, or different from, the model's investment. A round presented as venture capital when the model's warning says it is not, with nothing said about it. A valuation on a slide that is not in `model-summary.json`.

## C9. Speaker notes
- Pass: every slide has notes written as speech (short sentences, first person). They say more than the slide does without contradicting it, they tell the founder when to click on slides with builds, and the build report puts the total at about 2.5 to 3.5 minutes.
- Partly: notes exist everywhere but one or two just repeat the slide, or the total is between 3.5 and 4.5 minutes.
- Fail: the total is over 4.5 minutes or under 1.5, or notes read like a document.

## C10. It builds and it fits
- Pass: `build-report.txt` ends with the deck written and zero errors, and either the render check passed or the report says no browser was found and the slides were checked another way. Remaining warnings are each explained in `outline.md` under "Warnings we kept".
- Fail: layout problems in the report that were not fixed.
- Automatic fail: the report shows errors, or `07-investor-deck/deck.html` is missing.

## What not to mark down

- The look. The template sets it; the author cannot change it.
- A slide count of 10 or of 14. Both are fine if every slide earns its place.
- Short money on screen (`$150,000`, `$1.44M`) when the source line or the notes give the currency and year. Slides are the one place the loop's `USD 5,000` form is not used.
- A deck with no pictures.
