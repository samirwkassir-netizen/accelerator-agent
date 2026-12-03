# deck.json: the schema

`deck.json` is the whole deck as data. `scripts/build_deck.py` checks it against this page and refuses to build if something is wrong. A complete example is `assets/sample-deck.json`. Every slide type appears once in `tests/all-types.json`.

Last reviewed: 2026-12-02. This file describes the plugin's own file format, so it holds no outside facts that go stale. If it and the script ever disagree, the script's error message wins.

## The deck

```json
{
  "schema_version": 1,
  "company": "Dukkan Ads",
  "tagline": "We run the ads for Beirut's small shops.",
  "accent": "#7a1f2a",
  "slides": [ ... ]
}
```

| Key | Needed | What it is |
|---|---|---|
| `schema_version` | yes | Always `1`. |
| `company` | yes | The name on the title slide and in the footer. 26 characters at most. |
| `slides` | yes | 5 to 14 slides. More than 14 is an error. |
| `tagline` | no | One line that says what the company does. Used by the title slide. |
| `accent` | no | One colour for the whole deck, as `#rrggbb`. Default `#7a1f2a`. It must be dark enough to read on the paper background (contrast 4.5 or more), or the build fails. |
| `lang` | no | Language code for the page, for example `en` or `fr`. |
| `footer` | no | `false` hides the company name and page number at the bottom. |
| `illustrative` | no | `true`, or a short sentence. Prints a label on every slide that says the figures are not real. Use it for demos and samples only. |

## Every slide

| Key | Needed | What it is |
|---|---|---|
| `type` | yes | One of the types below. |
| `notes` | yes | What the founder says out loud on this slide. Shown with the `N` key. All notes together should take about three minutes to say (about 450 words). |
| `source` | when the slide shows a number | Where the number comes from, shown small at the bottom: a ledger id such as `[S12]`, or the model file and case, such as `Model, base case: 06-forecast-valuation/model-summary.json`. |
| `id` | no | Lower-case words joined by hyphens. Handy in reviews. |
| `build` | no | `false` shows the whole slide at once, with no clicks. |
| `kicker` | no | The small label above the headline, for example `Traction`. 44 characters at most. |
| `headline` | on charts | The big line at the top. 72 characters at most. On a chart it states the conclusion in words. |

A number needs a `source` on every type except `title`, `closing` and `team` (dates, contact details and the founders' own history). A year on its own, such as 2026, does not count as a number.

## Marks inside text

Three marks work in headlines, statements and labels. Use at most two on a slide.

| You write | You get |
|---|---|
| `*two words*` | Those words in the accent colour, in italics. |
| `_one word_` | An underline that draws itself under the word. |
| `{one word}` | A hand-drawn circle that draws itself around the word. Use it on a word with space around it. |

On a `statement` slide each underline or circle waits for a click, so the founder can say the word as it is marked. Elsewhere they draw when the text appears.

## Clicks

Each slide appears with its first part already on screen. Each click adds one part. The table in each type says how many clicks it has. Keep the whole deck under about 25 clicks.

## Slide types

### title
The opening. Company name, one line, who is presenting. 0 clicks.

| Key | Needed | Limit |
|---|---|---|
| `tagline` | no (falls back to the deck's) | 90 characters |
| `kicker`, `presenter`, `date` | no | |
| `image`, `alt` | no | A founder-supplied picture on the right. `alt` is needed with it. |
| `company` | no | Overrides the deck's company name on this slide. |

### statement
One big sentence. The default slide for "what we do", "why now" and "what we learned". Clicks: one per underline or circle.

| Key | Needed | Limit |
|---|---|---|
| `text` | yes | 140 characters, 22 words. Aim for 15 words or fewer. |
| `kicker`, `sub` | no | `sub` is one grey line under the sentence, 110 characters. |
| `size` | no | Font size in pixels, 48 to 160. Leave it out: the engine picks one. |

### problem and solution
Up to three short points side by side. `solution` numbers them 01, 02, 03: use it to show how the product works in steps. Clicks: number of points minus one.

| Key | Needed | Limit |
|---|---|---|
| `points` | yes | 1 to 3. Each is a string, or `{ "title": "...", "text": "..." }`. Title 64 characters, text 110. |
| `kicker`, `headline` | no | The kicker defaults to "The problem" or "The solution". |

### agenda
A short list of parts. Rarely needed in a three-minute pitch. 0 clicks, or one per item with `step_through`.

| Key | Needed | Limit |
|---|---|---|
| `items` | yes | 2 to 5, 40 characters each |
| `current` | no | Position of the highlighted item, starting at 0 |
| `step_through` | no | `true` highlights the items one click at a time |

### stat
One big number that rolls into place like an odometer, with one line under it and its source. 0 clicks, or 1 with `from`.

| Key | Needed | Limit |
|---|---|---|
| `value` | yes | Text with a number, 10 characters: `"94%"`, `"$4,800"`, `"3.2x"` |
| `label` | yes | What the number means, 110 characters |
| `source` | yes | |
| `from` | no | A starting value of the same shape. The slide opens on it and one click rolls it to `value`: `"$0,900"` to `"$4,200"`. |
| `kicker`, `headline` | no | |

### bars
Horizontal bars that grow, one per click. For a comparison of 2 to 5 things. Clicks: rows minus one.

| Key | Needed | Limit |
|---|---|---|
| `headline` | yes | |
| `rows` | yes | 2 to 5 of `{ "label", "value", "display", "accent" }`. `value` is a number, `display` is how it reads (`"$4.30"`), `accent: true` colours the row that matters. |
| `source` | yes | |
| `max` | no | The value of a full bar. Default: the largest row. |

### line-chart
A line that draws itself. For traction over time, or scenarios. The first series draws on arrival. Clicks: series minus one.

| Key | Needed | Limit |
|---|---|---|
| `headline` | yes | States the conclusion: "Revenue grew eight times in six months." |
| `x` | yes | 2 to 24 labels, 10 characters each |
| `series` | yes | 1 to 3 of `{ "name", "values", "forecast", "display" }`. `values` has one number per x label; use `null` where there is none. `forecast: true` draws a dotted line and adds "(forecast)" to the label. `display` is the text beside the last point. |
| `source` | yes | |
| `y_prefix`, `y_suffix` | no | For the axis, for example `"$"` or `"%"` |
| `y_max` | no | Top of the axis. The axis always starts at zero. |
| `marker` | no | `{ "x": "Sep", "text": "First referral" }`: a dotted line at one x label, 30 characters |

A forecast is always marked as a forecast. Never draw a projected value as a solid line.

### bar-chart
Vertical bars. For revenue by year, or actual against forecast. Solid bars are actual. `forecast: true` bars are pale with a dotted edge, and appear on a click. Clicks: 1 if the chart has both kinds, otherwise 0.

| Key | Needed | Limit |
|---|---|---|
| `headline` | yes | |
| `bars` | yes | 2 to 8 of `{ "label", "value", "display", "forecast" }`. Label 12 characters, display 9. |
| `source` | yes | |
| `y_prefix`, `y_suffix`, `y_max` | no | |

### timeline
Cards on a line with dated stops. One card on screen at a time. For milestones done and planned. Clicks: items minus one.

| Key | Needed | Limit |
|---|---|---|
| `items` | yes | 2 to 5 of `{ "label", "title", "text", "kicker" }`. Label (the date under the stop) 14 characters, title 56, text 100. |
| `kicker`, `headline` | no | |

### strike-list
Lines that get crossed out one by one. For "what people do today" before your answer. Clicks: one per item.

| Key | Needed | Limit |
|---|---|---|
| `items` | yes | 2 to 4, 38 characters each |
| `after` | no | One line that appears under the list with the last strike, 60 characters |
| `kicker` or `headline` | no | Shown as the small label above |

### comparison
You against the alternatives, as a plain grid. No logos. The alternatives show first; one click fills in your column. 1 click.

| Key | Needed | Limit |
|---|---|---|
| `headline` | yes | |
| `columns` | yes | 2 to 4 names, 20 characters. The first column is you. |
| `rows` | yes | 2 to 5 of `{ "label", "values" }`. One value per column: `true` (a tick), `false` (a dash) or short text, 16 characters. |

Name kinds of alternative ("Big agency", "Spreadsheet") or real competitors by name in plain text. Every row must be something the market research supports.

### market
Total market, the part you can reach, and the part you can win, as three nested circles that grow, with the sum that gives each number. 2 clicks.

| Key | Needed | Limit |
|---|---|---|
| `tam`, `sam`, `som` | yes | Each is `{ "value", "label", "math" }`. `value` 8 characters (`"$14.4M"`), `label` who that is in plain words (46), `math` the bottom-up sum, customers times price (64). |
| `source` | yes | Cites the ledger for each count. |
| `kicker`, `headline` | no | |

The three numbers come from one price and three customer counts. The circles are not drawn to scale, and the slide says so.

### business-model
How money comes in, as a sum: price times volume equals revenue. Clicks: parts minus one.

| Key | Needed | Limit |
|---|---|---|
| `parts` | yes | 2 to 4 of `{ "value", "label" }`. Value 9 characters, label 44. |
| `source` | yes | |
| `operators` | no | The signs between the parts. Default: `×` between them and `=` before the last. |
| `facts` | no | One line under the sum, 70 characters, for cost and margin |
| `kicker`, `headline` | no | |

### team
One card per founder. 0 clicks.

| Key | Needed | Limit |
|---|---|---|
| `members` | yes | 1 to 4 of `{ "name", "role", "why", "image", "alt" }`. `why` is one line on why this person fits this problem (100 characters, 70 with four people). Without an image the card shows initials. |
| `facts` | no | One line: full time or not, how long you have worked together, 90 characters |
| `kicker`, `headline` | no | |

Founders only. No advisors.

### ask
How much, and what it gets you. The amount rolls into place. 1 click when there are milestones.

| Key | Needed | Limit |
|---|---|---|
| `amount` | yes | 11 characters: `"$20,000"`. It equals the investment in the model summary. |
| `source` | yes | The model summary and the case |
| `terms` | no | One line under the amount, 64 characters: "for 18 months of runway" |
| `milestones` | no | 1 to 4 lines, 48 characters each. They tick on one click. |
| `milestones_title` | no | Default "What it gets us" |

### use-of-funds
Where the money goes. If the slide before it is the `ask`, the amount glides from one to the other. Clicks in the split style: 1 if there is a `milestone`, otherwise 0. In the bars style: items minus one, plus 1 for the `milestone`.

| Key | Needed | Limit |
|---|---|---|
| `items` | yes | 2 to 5 of `{ "label", "amount", "display" }`. `amount` is a number above zero. The bars style takes 4 at most. |
| `source` | yes | The model summary: each line is made of model figures |
| `total` | no | The whole amount as text, 12 characters. Write it exactly as on the `ask` slide. |
| `style` | no | `"split"` (one bar cut into parts, the default) or `"bars"` |
| `milestone` | no | Where this money gets the company, 70 characters |

The items must add up to the total.

### image
One picture the founder supplies, in a soft card. Use it for a real product photo. 0 clicks.

| Key | Needed | Limit |
|---|---|---|
| `src` | yes | A file on disk, relative to `deck.json`: png, jpg, webp, gif or svg, 4 MB at most. Web addresses are refused. |
| `alt` | yes | One line that says what the picture shows |
| `caption` | no | 110 characters |
| `fit` | no | `"cover"` (default) or `"contain"` |
| `kicker`, `headline` | no | |

### closing
The company name again, one line, how to reach you. 0 clicks.

| Key | Needed | Limit |
|---|---|---|
| `line` | no | The promise in one line, 90 characters |
| `contact` | no | Email or site, 64 characters |
| `ask` | no | A short reminder, 44 characters: "Raising $20,000" |

## Words on screen

The script counts the words each slide shows. Notes, source lines and axis labels do not count. The house target is 15 words or fewer. Each type also has a hard limit, because a grid or a team slide cannot fit in 15:

| Type | Limit | Type | Limit |
|---|---|---|---|
| title, closing | 18 | comparison, problem, solution | 40 |
| statement | 22 | market | 44 |
| stat, agenda, strike-list | 26 | business-model, use-of-funds | 32 |
| bars, timeline (per card) | 30 | ask | 34 |
| line-chart | 22 | team | 70 |
| bar-chart | 16 | image | 24 |

## What the script refuses

- A number with no `source`.
- More than 14 slides.
- Too many words or characters for the slide type.
- A slide with no `notes`.
- An unknown slide type or key (it lists the ones allowed).
- An em dash or an emoji anywhere.
- A `[S12]` citation that is not in the ledger (with `--ledger`), or a leftover `[N1]`.
- A chart whose series and labels have different lengths, or with a negative value.
- An image that is missing, too big, or a web address.

It warns, without stopping, about: more than 15 words on a single-idea slide, notes longer than about three minutes, no `team` or `ask` slide, banned phrases, and a source line that names neither a ledger id nor a project file.
