# The story an investor deck tells

Last checked: 2026-12-01. Every page below was opened on that date. This file is a fallback: the scout's fresh notes in `research/freshness/investor-deck.md` win where they differ.

Everything here is a summary in our own words of what Y Combinator and Sequoia Capital publish. Read the pages themselves for the exact wording.

## Sources

| Id | Page | Who wrote it | Address |
|---|---|---|---|
| A | How to build your seed round pitch deck | Aaron Harris, Y Combinator | https://www.ycombinator.com/library/2u-how-to-build-your-seed-round-pitch-deck |
| B | How to design a better pitch deck | Kevin Hale, Y Combinator | https://www.ycombinator.com/library/4T-how-to-design-a-better-pitch-deck |
| C | How to Pitch Your Company | Michael Seibel, Y Combinator | https://www.ycombinator.com/library/4b-how-to-pitch-your-company |
| D | How to Pitch Your Startup (lecture and transcript) | Kevin Hale, Y Combinator | https://www.ycombinator.com/library/6q-how-to-pitch-your-company |
| E | Writing a Business Plan | Team Sequoia, Sequoia Capital | https://www.sequoiacap.com/article/writing-a-business-plan/ |

A note on names, because they are often mixed up: the seed deck template (A) is by Aaron Harris. The design essay (B) is by Kevin Hale. The seven questions (C) are by Michael Seibel. Page D is a different piece from C, despite the similar address.

## The five questions

A deck is finished when a stranger can answer these after one read:

1. **What** does the company make, and for whom?
2. **Why now?**
3. **How big** can it get?
4. **Why you?**
5. **How much** are you raising, and what does it get you?

These five are our short form of the three lists below. If a slide does not help answer one of them, cut it.

## What each source asks for

**The YC seed deck (A)** is a template of ten slides, in this order: title, problem, solution, traction, more metrics if you have them, unique insight, business model, market, team, the ask. Harris says each slide stands for a set that can grow to two or three slides when needed, but no set should pass three, and the title is always one. His main point is to aim for clarity and brevity and to put the narrative first: a seed company has little real detail yet, and pretending otherwise muddles the story.

**Seibel's seven questions (C)**, in his order: what you do, how big the market is, your progress, your unique insight, your business model, your team, and what you want. Points that matter for the deck:

- Start with the company name and what it does. No build-up to the problem first.
- Use the simplest words you can. If it is hard to say simply, walk through what a user does, step by step.
- For market size he prefers counting from the bottom up (customers who would buy, times what they would pay) over taking a share of a big total, because bottom-up forces you to narrow the customer down.
- Progress is judged as a ratio: how much you have done in the time you have had. He puts product and customers first, and fundraising or partnership deals far behind.
- A unique insight is something specific you know about the problem that others do not, usually from talking to customers. Passion does not make a weak insight stronger.
- Pick one simple business model and own it. Do not list five.
- On the team he wants few facts: how many founders, whether one is technical, how long they have known each other, whether all are full time, how equity is split. A credential belongs only if it bears directly on this problem.
- Ask plainly for what you want.
- His "email test": write two sentences on what you do, email them to a smart friend, ask them to explain it back. Any question they need to ask means the pitch needs another pass.

**Sequoia's outline (E)** has ten parts, in this order: company purpose, problem, solution, why now, market potential, competition and alternatives, business model, team, financials, vision. What each part must hold, in short:

- Company purpose: the company in one declarative sentence. Not a feature list.
- Problem: the customer's pain, how it is handled today, and where today's answers fall short.
- Solution: the moment of insight, why the offer is distinct and convincing, why it will last, where it goes next.
- Why now: why this has not been built before now. They say the best companies nearly always have a clear answer.
- Market potential: who the customer is and what the market is. Some great companies create their own market.
- Competition and alternatives: direct and indirect competitors, and a plan to win.
- Business model: how the company intends to thrive.
- Team: the story of the founders and key people.
- Financials: include them if you have any.
- Vision: if all goes well, what will exist in five years.

## The slide order this skill uses

One order that covers all three lists in 11 to 13 slides. The script allows 14 at most.

| # | Slide | Type to use | It must answer | From |
|---|---|---|---|---|
| 1 | Title | `title` | What is the company, in one line? | A slide 1, C question 1, E purpose |
| 2 | Problem | `problem` or `strike-list` | Whose pain is it, how do they cope today, and why is that not good enough? | A, E |
| 3 | Solution | `solution` or `statement` | What do you make, in as few words as possible, and what does the customer get? | A, E |
| 4 | Why now | `statement` or `stat` | What changed that makes this possible or urgent today? | E |
| 5 | Traction | `line-chart` or `stat` | What have you done, in how long? Real numbers, clearly labelled. | A, C question 3 |
| 6 | More proof (optional) | `stat` or `bars` | One more metric, if it is real and it matters. | A |
| 7 | Insight | `statement` | What do you know about this problem that others do not? | A, C question 4 |
| 8 | Market | `market` | How many customers, at what price, counted from the bottom up? | A, C question 2, E |
| 9 | Alternatives | `comparison` | Who else solves this, directly or indirectly, and why do you win? | E |
| 10 | Business model | `business-model` | How does money come in? One model, stated simply. | A, C question 5, E |
| 11 | Forecast | `bar-chart` or `line-chart` | Where do the numbers go in the base case? Marked as a forecast. | E financials |
| 12 | Team | `team` | Why are these founders the ones for this problem? | A, C question 6, E |
| 13 | The ask | `ask`, then `use-of-funds` if there is room | How much, and what does it get you within about a year? | A, C question 7 |

How to bend it:

- **No traction yet.** Harris's template says to show traction if you have it. If there is none, do not invent any. Replace slide 5 with a `timeline` of what has been built and learned and how fast, which is what Seibel means by progress, and drop slide 6.
- **Short on slides.** Merge 4 into 2 (the problem slide's notes carry the why now), drop 6, and let the `ask` carry its own milestones instead of a separate `use-of-funds`.
- **Vision.** Sequoia ends on vision. If the founder has a five-year picture that follows from the numbers, use a `closing` slide with one line. If it would only be a slogan, leave it out.
- **Order.** Seibel puts market second and Harris puts it eighth. Either works. Keep the title first, the team near the end and the ask last.

## Design advice the engine follows (B, D)

Hale gives three tests for a slide. The house style in `house-style.md` is built on them.

- **Legible.** People at the back of a large room, some with poor eyesight, must be able to read it: large, bold type, a simple font, strong contrast with the background. Text near the top of the slide is easier to read from the back.
- **Simple.** One idea per slide. He notes that Demo Day decks ideally have about five to seven slides, because people remember only a handful of points.
- **Obvious.** A stranger should get the point at a glance. His test is to show the slide to someone and ask what it means. On a chart, write the conclusion on the slide so nobody has to study the graph.

Things he lists as distractions to keep off slides: too much text, long explanations and caveats, heavy branding on every slide, photos with no title or caption, animations, transitions, memes, and humour that is subtle or accidental. He also argues against screenshots and screen recordings, because interface text is too small and one screen does several things; a short list of steps explains a product better.

**How an animated deck squares with that advice.** Hale's point is that slides must not pull attention away from the founder. This engine keeps motion small and gives it one job: to put the audience's eye on the one new thing while the founder says it. If a build does not match what is being said, set `"build": false`. The `?print` view gives a still deck with every slide complete, which is what to send by email. If the scout finds newer guidance from these sources that rules motion out, follow it and build every slide with `"build": false`.

In the lecture (D) Hale applies the same three tests to the pitch itself: lead with what you make, not why or how; avoid ambiguity, jargon, buzzwords and build-up; say the thing, the problem and the customer as concrete nouns so the listener can picture it; and be brief, because brevity shows you have thought it through.

## What we could not find

- None of these pages gives a number of words per slide. The 15-word target in this skill is the house style's own rule, in the spirit of "legible, simple, obvious".
- None of these pages uses the terms TAM, SAM or SOM. They talk about market size and counting from the bottom up. The `market` slide keeps the three terms as small labels because investors use them, and shows the plain sum beside each.
- The publication dates shown on these pages are not all original dates (the YC library pages carry a 2019 or 2020 date for older posts), so this file gives the date we read them and not a publication date.
