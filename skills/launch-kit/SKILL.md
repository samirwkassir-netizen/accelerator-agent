---
name: launch-kit
description: Stage 8 of the Accelerator. Builds the founder's launch kit. A one-file landing page they can put online for free (GitHub Pages among the options), a study of the founder's Instagram and two or three competitors, an Instagram and TikTok plan built only on what the platforms themselves publish about ranking, a four-week content calendar that fits the founder's hours, a tools shortlist with today's prices, a cost comparison of AI image and video tools for the posts, and either delivery and payment options (products) or a customer-service chatbot setup (services). Use after the investor deck has passed or been skipped, or when the founder asks for a landing page, an Instagram analysis, AI content tool costs, social media plan, content calendar, delivery options or a chatbot for an existing Accelerator project.
argument-hint: "[project-slug]"
allowed-tools:
  - Bash(python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py" *)
  - Bash(python3 "${CLAUDE_SKILL_DIR}/scripts/check_kit.py" *)
---

# Stage 8: launch kit

Arguments: $ARGUMENTS

Load the loop first: invoke the skill `accelerator:stage-loop` with the Skill tool, unless its text is already in this conversation. If the Skill tool cannot load it, read `${CLAUDE_PLUGIN_ROOT}/skills/stage-loop/SKILL.md` with the Read tool instead. In that text, STATE always means this command, typed in full with the quotes: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/state.py"`.

In this file, CHECK always means this command, typed in full with the quotes:

`python3 "${CLAUDE_SKILL_DIR}/scripts/check_kit.py"`

It needs only Python 3 and its standard library. It never needs a package install or the internet.

Then run the loop's steps 0 to 5 with the parameters below. One rule holds through all of them: **you write the kit; the founder publishes, posts, pays and connects accounts.** The stage is done when the founder can put the page online and knows what to post this week.

## Stage parameters

- Stage id `launch-kit`, folder `08-launch-kit/` (called K below).
- Needs: `investor-deck` passed (or skipped).
- Reads: `P/state.json` (`idea.type`, `idea.one_liner`, `founder.country`, `founder.capital_usd`, `founder.hours_per_week`, `founder.skills`, `founder.team`), `P/00-intake/intake.md`, `P/01-market-research/market-research.md`, `P/03-positioning/positioning.md`, `P/04-capital-plan/capital-plan.md` and `budget.csv`, `P/research/freshness/launch-kit.md`, `P/sources.json`, and `P/founder.md` in file mode.
- Writes, always: `K/landing/index.html`, `K/landing/PUBLISH.md`, `K/instagram-analysis.md`, `K/social-plan.md`, `K/content-calendar.csv`, `K/content-calendar.md`, `K/content-tools.md`, `K/tools.md`, `K/check-report.txt`, and `K/higgsfield-prompts.md` (or `K/media/` if visuals were generated).
- Writes, by branch: `K/fulfilment.md`, or `K/chatbot/README.md`, `knowledge.md`, `system-prompt.md` and `test-conversations.md`.
- Rubric: `${CLAUDE_SKILL_DIR}/rubric.md`
- References, all in `${CLAUDE_SKILL_DIR}/references/`: `scout-brief.md` (the scout's questions for this stage), `landing-page-guide.md`, `instagram-analysis.md` and `higgsfield.md` (how to do those parts), and seven dated fallback notes that the scout's note overrides: `platform-ranking.md`, `ads-small-budget.md`, `free-hosting.md`, `chatbot-options.md`, `tools-starting-list.md`, `ai-content-tools.md`, `payments-delivery-lebanon-gulf.md`.
- Templates: `${CLAUDE_SKILL_DIR}/assets/`.
- Example: `${CLAUDE_SKILL_DIR}/examples/beirut-marketing-agency/`. It is a stand-alone illustration for a made-up service business. Read it once to see the standard. Do not copy its look, its words or its facts: its platform notes are as dated as the bundled references.

The page copy comes from positioning. Do not write a promise of your own. If positioning was skipped, take the promise from the founder's own words in `intake.md`, and say in the gate summary that the copy was not sharpened by a positioning stage.

Country, idea type and hours per week must be in `state.json`. If one is missing, intake is incomplete. Interactive: ask the founder once and save the answer with `STATE set-intake P` and the matching option (`--country`, `--type`, `--hours-per-week`). File mode: take it from `P/founder.md`; if it is not there, stop and say which fact is missing. Never guess any of the three.

Pick the branches from `idea.type`:

| Idea type | Fulfilment | Chatbot |
|---|---|---|
| `product` | yes | only if the founder asks |
| `service` | no | yes |
| `software` | no | only if the founder asks |
| `marketplace` | yes if goods are shipped | yes if the founder answers messages by hand |

Resuming: `K/landing/index.html` is the first file this stage writes. If it exists but `K/check-report.txt` does not, or the report shows errors, finish "Generate" from the part that is missing before the fact-check.

## Scout questions (step 1)

The questions for this stage are long, so they live in a brief file. Put this on the `Questions` line of the loop's scout message, filled in:

```
Read the brief at ${CLAUDE_SKILL_DIR}/references/scout-brief.md and answer its numbered sections. Idea type: <idea.type>. Capital: USD <founder.capital_usd>. Hours per week: <founder.hours_per_week>. Branch: <fulfilment | chatbot | both | none>.
```

On the `Bundled references` line give the absolute paths of the seven dated fallback notes. The scout writes `P/research/freshness/launch-kit.md` and its pending sources file, and you merge them with the loop's `STATE merge-sources` command, exactly as in every other stage.

The brief makes the scout do four things every run: open the platforms' own pages again, look for a newer page that replaced an old one, search for tools that are new this year for each job, and check the rules and prices for the founder's country.

How freshness works in this stage:

1. **The scout's note wins.** Use it for every platform claim, ad minimum, hosting step, tool and price.
2. **The bundled notes are a dated fallback.** Each carries a "Last checked" date at the top. Use a bundled line only when the scout could not reach the page, and write "as of <that date>" beside it. To cite it, open the page yourself if you can and add it to the ledger as a new source (step 2 says how). If you cannot open it either, the line goes under "What we could not find".
3. **Your memory is not a source.** If neither the scout nor a page you opened today has it, it does not go in the kit. List it under "What we could not find" with where the founder can check.
4. **First-party only** for how Instagram and TikTok rank content, and for prices. A marketing blog never counts.
5. **Every claim carries a ledger id and a date.** Cite as `[S12]`, and give the platform's own published date beside each platform claim.

## Generate (step 2)

Write the kit yourself. Work through parts 1 to 11 in order. Each part feeds the next.

Citations follow the loop: a claim backed by the freshness note or an earlier stage cites its ledger id, `[S12]`. If you open a new page, cite it with a temporary key, `[N1]`, and list it in the pending file `K/launch-kit.sources.json`. You may run at most 8 web searches of your own, each to open a provider's or platform's own page.

### 1. Landing page

Read `references/landing-page-guide.md`. Copy `assets/landing-template.html` to `K/landing/index.html` and fill every slot.

- Copy comes from positioning: the promise in one line, who it is for, how it works in three steps, the offer if a price exists, proof, one call to action.
- **Proof is only what the founder really has.** No testimonial, customer logo, user count, rating, "as seen in" or result unless the founder gave you the real thing. If the business is new, say so on the page and offer something a visitor can check. If there is nothing, delete the section.
- **One call to action.** Every `data-cta` link goes to the same place. If state and intake do not say where replies should land (WhatsApp, email, a booking link or a form), ask the founder. In file mode take it from `founder.md`; if it is not there, use a clearly marked placeholder and list it in the gate summary as something the founder must replace.
- **Make it look like this idea.** Change the palette, the type, the hero layout and the hero drawing as the guide describes. Shipping the template's default look is a fail.
- One file, inline CSS, no frameworks, no web fonts, no scripts from elsewhere. The only outside address allowed is a form endpoint the founder supplies.
- The page is for customers, so it carries no citations and may write the price the way customers in that country expect to see it.
- Write `K/landing/PUBLISH.md`: the steps to put the page online for free with the host the founder picks, taken from the scout's note (fallback: `references/free-hosting.md`), with the date checked and what to test once it is live. Offer the hosts side by side, GitHub Pages included with GitHub's own rule on business use quoted. If the founder picks GitHub Pages and `gh` is installed, offer to create the repository and switch Pages on with the commands in `free-hosting.md`; run them only after a clear yes. The founder logs in to `gh` themselves. In file mode, write the steps only.

### 2. Instagram analysis

Read `references/instagram-analysis.md` and follow it. Fill `assets/instagram-analysis-template.md` into `K/instagram-analysis.md`: the founder's account and two or three competitors named in the market research. Use, in this order, a connected tool that reads the account (found by its tool descriptions, used only after the founder says yes), numbers or screenshots the founder shares, or the public profile page. Never ask for a password, never log in, never read private data. Mark every line `Observed` or `Guess (agent)`. The three things to fix first feed the social plan.

### 3. Social plan

Fill `assets/social-plan-template.md` into `K/social-plan.md`. Start from the three fixes in `K/instagram-analysis.md`.

- Section 2 states only what the platforms published, each line with its ledger id and the platform's own date. Include what they have **not** said, so nobody invents it.
- What to post, formats and hooks come from positioning plus those platform facts. Write hooks the founder could say out loud without feeling silly.
- **The rhythm must fit the founder's hours.** Estimate minutes for each task, label them `Assumption (agent)`, and add them up. By default the plan may use at most 30% of `founder.hours_per_week` in any week. Tell the founder the share and let them change it. If the honest answer is one post a week, plan one post a week.
- Measurement uses numbers the founder can see in the apps, with week one as the baseline. Do not quote benchmark rates unless a first-party source gives them.
- Ads: state the money the capital plan sets aside, the official minimums and policy points from the scout (dated), what that money can and cannot do, and your advice. If the budget is below the official minimum, say that ads are out of reach for now. Never tell the founder to spend money the capital plan does not have. You never run or pay for an ad.

### 4. Content calendar

Start from `assets/content-calendar-header.csv`. Columns, in this order:

`date, platform, format, hook, what_to_film_or_write, call_to_action, goal_metric, minutes`

- Four weeks, starting on the next Monday unless the founder names a date. Dates as `YYYY-MM-DD`.
- One row per post per platform. `minutes` is the work that row needs. Give a cross-post its own row with its own small number.
- Every cell filled. The hook is the actual first line. The call to action matches the landing page's one action or is a softer step toward it.
- Then make the readable version:

  `CHECK calendar-md "K/content-calendar.csv" "K/content-calendar.md"`

### 5. Content tools

Read `references/ai-content-tools.md`; the scout's section 8 wins over it. Fill `assets/content-tools-template.md` into `K/content-tools.md`: today's prices for the image and video tools that fit this founder, the need counted from the calendar, three setups (cheapest, balanced, best quality) with every sum written out in the vendor's own unit, compared with the money in the capital plan, and one recommendation. A tool whose page could not be read today has no price. Nothing is generated here.

### 6. Tools

Fill `assets/tools-template.md` into `K/tools.md`: one tool per job (site, payments, customer list, booking, design or video, analytics, replies), each with today's price, the free option, whether it works in the founder's country, the date and the source. Say at the top that prices change. `references/tools-starting-list.md` is a dated starting point and **the scout's fresh search wins**: if the scout found a newer or cheaper tool that works in the founder's country, use it. A tool whose pricing page could not be read today goes under "Looked at and not recommended", with no price. The total monthly cost must fit the capital plan. No tool in the kit needs an API key or any code from the founder.

### 7. Products: fulfilment

Fill `assets/fulfilment-template.md` into `K/fulfilment.md` from the scout's search for the founder's country: ways to take money that really accept businesses there, couriers, cash on delivery where a source shows it is the norm, cross-border options. Each named, linked, dated, with the published cost or "not published, ask them". `references/payments-delivery-lebanon-gulf.md` shows the standard.

### 8. Services: chatbot

Read `references/chatbot-options.md`, then fill the four templates in `assets/chatbot/` into `K/chatbot/`.

- `README.md`: two or three options the scout verified today, least effort first, with exact menu names and prices. Recommend one, sized to how many messages the founder really gets.
- `knowledge.md`: only facts the founder gave you (services, prices, hours, how to book, how to pay). Ask for anything missing; in file mode use only `founder.md` and the earlier stages. A price you do not have is written as "quoted by <founder>", never estimated.
- `system-prompt.md`: keep every rule in the template. Fill the slots. Do not soften "never".
- `test-conversations.md`: ten messages as real customers would type them, with the good answer for each. At least two must end with "Must hand to a person". Every good answer uses only `knowledge.md`.

The bot must never promise what the founder cannot deliver. Reply times, guarantees and refunds appear only if the founder stated them.

### 9. Visuals: Higgsfield is optional

Read `references/higgsfield.md` and follow it exactly. In short: if a connected server offers a balance tool, cost estimate tools and generation tools, you may offer to make visuals for a few calendar rows. Show the credit cost in a table first and wait for a clear yes. In file mode there is nobody to say yes, so nothing is generated. Otherwise write `K/higgsfield-prompts.md` from `assets/higgsfield-prompts-template.md` with a phone shot list and ready prompts. Never treat a missing connection as a problem.

### 10. Merge sources

If you wrote `K/launch-kit.sources.json`, merge it, with one `--rewrite` for each document that uses its keys:

`STATE merge-sources P --pending "K/launch-kit.sources.json" --rewrite "K/instagram-analysis.md" --rewrite "K/social-plan.md" --rewrite "K/content-tools.md" --rewrite "K/tools.md" --stage launch-kit --by launch-kit`

### 11. Check your own work

`CHECK check "K" --type <idea.type> --hours-per-week <founder.hours_per_week> --sources "P/sources.json"`

Fix every `ERROR` line and run it again. Read each `WARN` line and fix the cause or note it for the gate summary. When it reports no errors, save what that last run printed, word for word, as `K/check-report.txt`, with the date on the first line.

Then look at the landing page. If a browser or screenshot tool is available in this session, view it at 1440 px and 390 px wide, fix what looks wrong, and save the two pictures in `K/landing/shots/`. If none is available, add the line `Not viewed in a browser.` to `K/check-report.txt`, say so in the gate summary, and ask the founder to open the page on their phone.

## Revising (step 4, when the critic failed)

After any change to a file in K, in any round, run `CHECK calendar-md` again if the CSV changed, then `CHECK check`, and save the new `K/check-report.txt` before `STATE check` and before the critic reads the kit.

## Fact-check and critic (steps 3 and 4)

Files to check: `K/instagram-analysis.md`, `K/social-plan.md`, `K/content-tools.md`, `K/tools.md`, `K/landing/index.html`, `K/landing/PUBLISH.md`, `K/content-calendar.csv`, and `K/fulfilment.md` or the four files in `K/chatbot/`. The fact-checker verifies every platform claim, ad minimum, price (AI tool prices included), limit, link and "works in <country>" against its ledger source, and checks that nothing on the landing page or in the chatbot files states a fact about the business that the founder did not give.

Files to score: every file in K, including `check-report.txt`.

## Gate summary (step 5)

1. **Your page:** the path of `K/landing/index.html`, how it looks on a phone (or that it was not viewed), and the steps to put it online with the host they chose.
2. **This week:** the rows of week one from the calendar, and the time they need against the hours the founder has.
3. **Your tools:** the shortlist and the total monthly cost against the capital plan, the three fixes from the Instagram analysis, and the AI content setup recommended with its four-week cost.
4. **Your branch:** the delivery and payment options, or which chatbot option to switch on first.
5. **What we could not find,** and where to check each item. Any placeholder the founder must replace.

**The gate has one extra condition: the founder can publish the page and knows what to post.**

- **Interactive:** before asking for the decision, ask two questions and wait for the answers: "Can you put this page online today with these steps?" and "Do you know what you are posting this week?" Record `pass` only when the founder says yes to both. If either answer is no, the decision is `revise`, and the note says which part to fix. Record what they said in the gate note.
- **File mode:** the questions cannot be asked. Follow the gate lines in `founder.md`, and add to the note: `Launch questions not asked: the founder was not present. Open landing/PUBLISH.md and week one of the calendar before you start.`

## Rules that hold everywhere in this stage

- The loop's content rules apply to every file a founder reads: plain words, no em dashes, no emojis, none of the banned phrases, money as `USD 5,000`, assumptions labelled with who made them and why.
- Never invent a number, name, quote, price or source.
- No third-party logos. No generated or stock picture standing in for a real customer, the founder, or the real product.
- The kit needs no API key, no paid account and no code from the founder. Anything that costs money is named with its price and source, and the founder decides.
