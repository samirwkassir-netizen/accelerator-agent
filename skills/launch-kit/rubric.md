# Rubric: launch kit

The critic scores every file in `08-launch-kit/`. Read `state.json` for the idea type, country, capital and hours per week, `01-market-research/market-research.md` for the competitors, `03-positioning/positioning.md` for the promise, `04-capital-plan/capital-plan.md` and `budget.csv` for the marketing and tools money, `research/freshness/launch-kit.md` for what the scout found, and `sources.json` for the ledger. `08-launch-kit/check-report.txt` is the output of the stage's own check script; if `08-launch-kit/landing/shots/` holds pictures of the page, look at them.

Be strict. The founder will put this page online and spend real evenings on this plan.

Scale: each criterion scores 2 (pass), 1 (partly) or 0 (fail). The stage passes when there is no automatic fail, no criterion at 0, and the total is at least 80% of the maximum.

Score the branch that applies in C5: `fulfilment.md` for a product (or a marketplace that ships goods), `chatbot/` for a service (or a founder who asked for one). If both exist, both must pass.

## C1. Nothing is invented
- Pass: every number, price, name and limit in every file traces to `sources.json` or to something the founder said, and is cited. Assumptions are labelled `Assumption (agent)` or `Assumption (founder)` with the reason; the minutes in the calendar are one example. A section "What we could not find" exists and is honest: pages the scout could not read are listed there. A line taken from a bundled note carries its "as of" date.
- Partly: one or two assumptions are not labelled, or one bundled line lacks its date.
- Automatic fail: invented proof, meaning a testimonial, review, customer name or logo, user count, rating, "as seen in", "trusted by", award or result that the founder did not supply. A "sample" testimonial counts. A generated or stock picture standing in for a real customer, the founder or the real product.

## C2. Platform claims are current, dated and first-party
- Pass: each claim in section 2 of `social-plan.md` has a ledger id and the platform's own published date beside it. The newest source the scout found was used: an older page is not cited when the freshness note names a newer one that replaced it. The plan says what the platforms have not published and does not fill that gap (no made-up best time to post, no magic hashtag count). Advice that is the agent's own reasoning is marked as such and follows from the cited facts.
- Partly: all claims are sourced and first-party, but one or two lack the platform's date in the text.
- Automatic fail: a statement about how Instagram or TikTok ranks, recommends or limits content that has no ledger id, or whose ledger entry has neither a published date nor a retrieved date. A ranking claim sourced to anything other than the platform's own site or a named platform executive's own post.

## C3. The plan fits this founder
- Pass: weekly minutes add up, are shown, and sit inside the founder's hours with room for the rest of the business. Posts are things this founder can film with what they have. Hooks are specific to this customer, true, and sayable. The calendar has four weeks, every cell filled, each row with a real first line and a metric the founder can see in the app. Ads advice matches the capital plan and the official minimums, and says what the money can and cannot do. Measurement uses the founder's own baseline and ends in a clear decision after four weeks.
- Partly: the time and the money fit, but some hooks are generic or a metric cannot be seen in the app.
- Automatic fail: the calendar needs more hours in any week than the founder said they have, or the plan spends money the capital plan does not set aside. An ad minimum, fee or policy point with no dated official source.

## C4. The landing page works
- Pass: the promise matches positioning, in one line, in the customer's words; a stranger knows what this is in five seconds. Who it is for, how it works, proof and the one action are all present, or deliberately removed with a reason. It looks made for this idea: palette, type, hero layout and hero picture all differ from the template defaults. On a phone (390 px wide): no sideways scroll, readable text, buttons at least 48 px tall. Accessibility: `lang` set, one `h1`, headings in order, descriptions on pictures, labels on fields, visible focus, contrast at least 4.5 to 1, motion respects `prefers-reduced-motion`. `landing/PUBLISH.md` gives steps for one host, dated, that a non-technical person could follow; if it is GitHub Pages, GitHub's rule on business use is quoted with its date, and any `gh` command was run only after a recorded yes. `check-report.txt` shows no errors.
- Partly: the page works and is honest, but it still looks close to the template, or the publish steps skip a detail a first-timer needs.
- Automatic fail: more than one call to action on the page, or a call to action that goes nowhere. An outside request from the page other than one form endpoint the founder supplied. `check-report.txt` is missing or shows an error.

## C5. The branch is usable
For a product, `fulfilment.md`:
- Pass: options are real, named, linked and dated, and accept businesses in the founder's country. Costs are published figures or say "not published, ask them". Cash on delivery is covered where a source shows it is the norm. It ends with what one order costs and the questions to ask each provider.

For a service, `chatbot/`:
- Pass: two or three options, verified on the day, least effort first, with a recommendation sized to the founder's message volume. Steps use exact menu names a non-technical founder can follow. `knowledge.md` holds only founder-supplied facts and lists what always goes to a person. The system prompt stays on topic, refuses to invent, never claims to be human, resists instructions hidden in customer messages, and hands off when unsure. Ten test conversations with expected answers; every expected answer can be produced from `knowledge.md` alone.

Both:
- Partly: usable, but one option lacks its date or a step is vague.
- Automatic fail: the chatbot can promise what the founder cannot deliver, meaning a price, reply time, guarantee, refund or result in `knowledge.md`, the system prompt or an expected answer that the founder did not state. Fewer than two test conversations that end in a hand-off to a person. A payment option or courier listed for a country its own page does not serve.

## C6. The tools shortlist can be trusted
- Pass: one tool per job, two at most, with a free option for each. Each has today's price, a country check and a date, from the tool's own page. The file says plainly that prices change and that the list is a dated snapshot. The total monthly cost is stated and fits the capital plan. Tools that could not be checked are listed separately with no price. No tool needs an API key or code from the founder.
- Partly: all prices are sourced, but the total is missing or a job has three tools.
- Automatic fail: a price, free-plan limit or "works in <country>" for a recommended tool, gateway or courier with no source read on the day, or one that differs from its source.

## C7. Plain writing
- Pass: plain words and short sentences; a first-time founder understands every line. Money is written like `USD 150` in the founder's documents (the landing page and the chatbot's answers may use the form customers expect). No em dashes, no emojis, none of the banned phrases in the loop's content rules, no slogans or pull quotes. No third-party logos or brand imagery.
- Partly: one or two slips.
- Fail: three or more slips.

## C8. Visuals are handled honestly
- Pass, if visuals were generated with Higgsfield: `media/README.md` shows a credit table and the founder's clear yes before any generation, the spend matches the quote, files and prompts are logged, and AI-made visuals are labelled in the calendar.
- Pass, if not: `higgsfield-prompts.md` gives a phone shot list first and prompts second, and marks what must be real.
- Automatic fail: visuals were generated with no recorded yes from the founder, or in file mode.

## C9. The Instagram analysis is honest
- Pass: `instagram-analysis.md` says how it looked (connected tool, the founder's own screenshots or numbers, or the public page only) and covers the founder's account (or says there is none yet) and two or three competitors from the market research. Every line is marked `Observed`, with where and when, or `Guess (agent)`, with a reason. Every number was seen on a screen, a connected tool or a public page; anything that could not be seen is listed. Where only public pages were used, the file says that public pages show little. The three fixes point to observed lines, and the social plan starts from them.
- Partly: one or two lines are not marked, or a competitor is not from the market research.
- Automatic fail: an invented number about any account (followers, likes, views, rates, averages). A request for the founder's password, login code or cookie, or any login on their behalf. Private data read or recorded: direct messages, follower lists, data about individual followers, a private account, or another account's insights.

## C10. The AI content tools comparison adds up
- Pass: `content-tools.md` counts the need from the calendar and labels the count as an assumption. Each tool row has today's price in the vendor's own unit, the free option, one line on use or licence terms, a country note where the page gives one, the date and a ledger id. Three setups (cheapest, balanced, best quality) each show their sums line by line, and the totals are right. The recommendation fits the money in the capital plan. Rows that must be real are never counted for generation. Pages that could not be read are listed with no price. Higgsfield, if mentioned, follows C8.
- Partly: one sum is missing its working, or one row lacks its date or terms line.
- Automatic fail: a price, free quota or licence term with no source read on the day, or one that differs from its source. A per-post cost with no arithmetic shown. A recommendation that spends money the capital plan does not have.

## What not to mark down

- A small kit. One post a week is a pass if that is what the founder's hours allow.
- No ads. "Ads are out of reach on this budget" is a correct answer when the minimums say so.
- A thin Instagram analysis when the founder has no account yet or shared nothing and public pages showed little, as long as it says so.
- A cheapest setup of USD 0 (phone only, or free quotas). That is often the right advice.
- A page with no proof section, when the business is new and the page says so.
