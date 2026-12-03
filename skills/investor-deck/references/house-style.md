# House style: how this deck looks and moves

These are the rules of the deck engine in `assets/deck-template.html`, written as instructions for you. They come from Samir Kassir's own presentation system (the engine he built for his talks) and from Kevin Hale's design advice for Y Combinator, which is summed up in `deck-story.md`. The engine already applies the look. Your job is to choose the right slide for each idea and to write very little on it.

Last reviewed: 2026-12-02. This file describes the plugin's own deck engine, so it holds no outside facts that go stale. What investors expect from a deck is not taken from here: it comes from the scout's note, with `deck-story.md` as the dated fallback.

## The look, in one paragraph

A fixed 1920 by 1080 stage that scales to any screen. Warm paper background with a faint dotted texture. Black ink for text, a soft grey for secondary lines, and one accent colour. A serif (EB Garamond) for sentences and numbers, a sans (Inter) for labels. Huge type, a lot of empty space, one idea per slide. Nothing else: no clip art, no stock icons, no logos of other companies, no 3D, no gradients behind text.

## Words

1. **One idea per slide.** If a slide makes two points, it is two slides, or one of the points belongs in the notes.
2. **15 words or fewer on screen** is the target. The script enforces a hard limit per slide type (see `deck-schema.md`) because a grid or a team slide needs more. A statement over 15 words gets a warning; treat the warning as a request to cut.
3. **The headline says the point.** On a chart, write the conclusion: "Revenue grew eight times in six months", not "Revenue". A reader who only reads the headline should still get the slide.
4. **The headline sits at the top, left.** Text at the top is the easiest to read from the back of a room.
5. **Details go in `notes`.** Notes are what the founder says. Write them as speech: short sentences, about 30 to 40 words a slide, about 450 words in all for a three-minute pitch.
6. **Plain English.** A 15-year-old should understand every slide. No jargon, no acronyms without the words, no "platform", no marketing talk. Say what the company makes, for whom, and what it costs.
7. **Never on a slide:** em dashes, emojis, slogans, pull quotes, exclamation marks, "dive deep", "unlock", "leverage" as a verb, "game-changer", "seamless", "elevate", "empower", "revolutionary", "disrupt".
8. **Money is short on screen** (`$20,000`, `$1.44M`) and exact in the source line and the notes (currency and year). Slides are the one place where the plugin's usual `USD 5,000` form is not used.

## Numbers

1. Every number on a slide has a `source` line. No source, no number. The script will not build without it.
2. Numbers come only from the fact-checked ledger (`sources.json`) and from the model summary (`06-forecast-valuation/model-summary.json`). Copy them exactly. Round only to shorten, by ordinary rounding to the unit you show (194,797 is `$195k`), and never a step further up than that.
3. A forecast always looks like a forecast: `forecast: true` on the series or the bar, and the word "forecast" or "base case" in the kicker or headline. Say which case it is (bear, base or bull).
4. One big number per slide. If you want three numbers on one slide, you want three slides, or a chart.
5. Sums must add up on screen: the market slide shows customers times price, the business model shows price times volume, the use of funds adds up to the ask. The script recomputes the simple ones.
6. The ask is the model's ask: the amount is the investment in the model summary, in the month the model has it. If the model warns that the round does not fit venture-style returns, the slide names the kind of funder that does fit and the notes say why.
7. No invented traction. If the company has no revenue or users yet, show progress instead (what was built, in how long) with a `timeline`. Do not show a chart with an empty axis.

## Which slide for which idea

| The idea | Use | Not |
|---|---|---|
| What the company does | `title` with a tagline, then `statement` | A paragraph |
| The pain | `problem` with up to three short points, or `strike-list` for what people do today | A wall of bullets |
| How it works | `solution` with three numbered steps | A screenshot (too small to read, too much on it) |
| Why now | `statement`, with one underline on the word that carries it | A trend chart you cannot source |
| One number that matters | `stat` | A sentence with the number buried in it |
| Growth over time | `line-chart` | A table of months |
| Us against the rest | `comparison`, or `bars` when the difference is one measure | A logo wall, a two-by-two with you in the top right |
| Market size | `market` | A single huge number from a research report |
| How money comes in | `business-model` | A list of five revenue streams |
| The plan in years | `bar-chart` with forecast bars | A spreadsheet picture |
| Who you are | `team` | Advisors, long CVs, grades |
| How much and what for | `ask`, then `use-of-funds` | A vague "we are raising" |

## Motion

The engine moves things for one reason: so the audience looks at the one new thing while the founder says it. Kevin Hale's advice lists animations and transitions among the things that distract investors. So motion here is small, quick, never decorative, and easy to turn off.

What the engine does, so you know what to ask of it:

- **Builds.** A slide arrives with its first part on screen. Each click adds one part: it fades in, rises 12 pixels and sharpens over 300 milliseconds, with 100 milliseconds between items that arrive together. Things leave faster than they arrive.
- **Springs.** Anything that changes place or size moves on a critically damped spring: fast start, soft landing, no bounce. About 450 milliseconds for small moves, 650 for big ones.
- **Shared elements glide.** When the same thing is on two slides in a row, it moves from its old spot to its new one while the rest changes. The company name glides from the title into the footer. A figure written the same way on two slides in a row (the `ask` amount and the `use-of-funds` total) glides between them. A kicker or headline repeated on the next slide stays still.
- **Rolling digits.** A `stat` and the `ask` amount roll into place like an odometer.
- **Draw-on marks.** An underline or a circle draws itself in about 650 milliseconds, on the click when the founder says the word. Chart lines draw from left to right; bars grow from the baseline.
- **Only opacity and transform change** (plus the short blur on entry), so the deck stays smooth on a slow laptop and a projector.

When to use a build:

- Use one when the founder will say the parts one after another: three problem points, the steps of the product, the alternatives and then us, the forecast after the actual.
- Do not use one for things that are read at a glance: a team of two, a title. Set `"build": false` on any slide where the clicks do not match the speech.
- Keep the whole deck under about 25 clicks. A three-minute pitch at 25 clicks is one click every seven seconds, which is already brisk.

When to use a rolling number: for the one figure the slide is about, and only once per slide. Use `from` only when the change itself is the story (before and after).

When to underline or circle: one word, the word the sentence turns on. At most two marks on a slide. A circle needs a single word with space around it.

What never moves: the headline once it is there, the source line, the footer. Nothing loops, nothing bounces, nothing spins.

## Turning motion off

- A reader whose device asks for reduced motion gets no movement at all: every slide appears complete.
- Add `?still` to the address for the same thing on any device.
- Add `?print` for every slide at its final step, one per page. Print to PDF from there. **Send the PDF when an investor asks for the deck by email**: it opens everywhere and shows each slide complete. Present from the HTML file.

## Pictures

- The deck needs no pictures. If the founder has a real photo of the product, the shop or themselves, use `image`, the `title` picture or the `team` pictures. Pictures sit in a soft card with round corners.
- Never use a picture you do not have the right to use, another company's logo, or a generated face presented as a real person.
- No screenshots of an app as proof of how it works. Use the `solution` steps. A screenshot is small text nobody can read.

## Accessibility and screens

- The accent colour must be readable on the paper background. The script checks the contrast and refuses a colour that is too light.
- Every picture has `alt`. Charts carry a text summary for screen readers.
- The deck works with a keyboard alone: arrows, Space, `F`, `N`, Home, End, and Tab to reach the on-screen buttons.
- On a phone it scales down and can be swiped. It is made to be presented on a laptop or a projector.

## Before you call it done

1. Run the script. Zero errors. Read every warning and fix the cause, or say why not.
2. Run it with `--check-render` if a Chrome, Chromium or Edge browser is installed. It reports text that leaves the stage, runs into its neighbours or is cut off.
3. Look at every slide at its last step (`--shots`), then read the deck once as an investor who has two minutes.
4. Say the notes out loud against a timer. About three minutes.
