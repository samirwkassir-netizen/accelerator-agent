# Stage 8: launch kit

Command: `/accelerator:launch-kit`. Skill: [skills/launch-kit](../../skills/launch-kit/SKILL.md).

## What it does

It builds what the founder needs to go live this week: a one-file landing page they can put online for free (GitHub Pages is one of the options), a study of the founder's Instagram account and two or three competitors, an Instagram and TikTok plan, a four-week content calendar, a short list of tools with today's prices, a cost comparison of AI image and video tools for the posts, and either delivery and payment options (for a product) or a customer-service chatbot setup (for a service).

The agent writes the kit. The founder publishes, posts, pays and connects accounts. The kit needs no API key and no code from the founder.

## Why it exists

A plan that never meets a customer proves nothing. This stage turns the positioning into a page and a posting rhythm the founder can keep with the hours they really have, without paying an agency.

Most advice about social media is folklore: best times to post, magic hashtag counts, tricks to beat the algorithm. This stage uses only what Instagram and TikTok have published themselves about how they rank content, each claim with the platform's own date, and it says plainly what the platforms have not published so that nobody fills the gap with a guess.

## What goes in

- The positioning. The page copy comes from it; the stage does not write a new promise.
- The capital plan: the money set aside for ads and tools. The kit never plans to spend more.
- The founder's hours per week, country and type of idea, from intake.
- The scout's freshness note. For this stage the scout works from a [written brief](../../skills/launch-kit/references/scout-brief.md): it opens the platforms' own pages again and looks for a newer page that replaced an old one, reads the official ad minimums and policies, confirms the free hosting steps and limits, searches for tools that are new this year for each job, and checks delivery, payment and chatbot options for the founder's country. The plugin's bundled notes on these topics each carry a "Last checked" date and are only a fallback: a bundled line is used only when a page could not be reached, and then it carries its "as of" date.

## What comes out

In `08-launch-kit/`:

- `landing/index.html`: one file with its styles inside it, no frameworks, no outside scripts or fonts, and one call to action. `landing/PUBLISH.md` gives the steps to put it online for free. If the founder picks GitHub Pages, the agent can create the repository and switch Pages on with the `gh` command line tool, only after the founder says yes. GitHub's own rule against using Pages to run an online business is quoted with its date.
- `instagram-analysis.md`: what the founder's account and two or three competitors post, how often, in which formats, what gets the most response, the bio and link, and three things to fix first. It uses a connected tool if there is one (and the founder says yes), or screenshots and numbers the founder shares, or the public profile page only. It never asks for a password, never logs in and never reads private data. Each line is marked as observed or as a guess.
- `social-plan.md`: what the platforms say they reward, what to post, ten opening lines, a weekly rhythm with the minutes added up, how to measure, and what the ad budget can and cannot do.
- `content-calendar.csv` and `content-calendar.md`: four weeks, one row per post, each with its first line, its call to action, a number the founder can see in the app, and the minutes it takes.
- `content-tools.md`: today's prices, read on each vendor's own page, for AI image and video tools (Google's newest Nano Banana and video models, OpenAI, Higgsfield, Runway, Kling, and lower-cost options such as Alibaba's Wan and Qwen, ByteDance's Seedream and Seedance, MiniMax, FLUX and open-source models), the need counted from the calendar, three setups (cheapest, balanced, best quality) with the sums written out, and one recommendation that fits the budget.
- `tools.md`: one tool per job, with the free option, today's price, whether it works in the founder's country, and the source.
- `fulfilment.md` for products, or `chatbot/` for services: setup options from least effort to most, the facts the bot may use, its instructions, and ten test conversations.
- `higgsfield-prompts.md`: a phone shot list and ready prompts. If the founder has connected Higgsfield to Claude, the stage may offer to make a few visuals, and only after showing the credit cost and getting a clear yes.

## How quality is checked

- **By the check script.** It reads the page, the calendar, the Instagram analysis and the AI tools comparison and reports: an Instagram analysis with no observed line or fewer than three fixes, a cost sum that does not add up, more than one call to action, an outside script or font, a missing label or focus style, motion with no reduced-motion rule, an unfilled slot, an empty calendar cell, a week that needs more than 30% of the founder's hours, a citation that is not in the ledger, and banned wording.
- **By the fact-checker.** Every platform claim, ad minimum, price, limit and "works in this country" is checked against its source. Nothing on the page or in the chatbot files may state a fact about the business that the founder did not give.
- **By the critic.** [Ten criteria](../../skills/launch-kit/rubric.md). Automatic fails include: invented proof (a made-up testimonial, logo, user count or rating), a ranking claim that is undated or not from the platform itself, a tool price with no source read that day, a chatbot that can promise something the founder never stated, a plan that needs more hours or money than the founder has, an invented number about an Instagram account, a request for a password, and a generated picture standing in for a real customer or product.
- **At the gate.** The founder is asked two questions: "Can you put this page online today with these steps?" and "Do you know what you are posting this week?" The stage passes only on two yeses.

## Example output

The excerpt below is illustrative. It comes from the sample bundled with the skill, written for a made-up business. The lines about Instagram are from the sample's ledger and carry the dates the platform published them; a real run reads the pages again.

```
## 2. What the platforms say they reward

### Instagram
- A reel is first shown to a small group of people likely to enjoy it, followers or
  not. If they engage, it goes to a bigger group, and so on. [S3] (2024-04-30) [S2] (2025-02-26)
- Put a strong hook in the first 3 seconds and watch the View Rate number in
  Insights. [S2] (2025-02-26)

### What they have not said
- Neither platform publishes a best time of day to post. Do not trust anyone who
  gives you one.
- Neither publishes a right number of hashtags.
```

```
date,platform,format,hook,what_to_film_or_write,call_to_action,goal_metric,minutes
2026-12-07,Instagram,"Reel, vertical, under 60 seconds",Your last post was a photo of the menu. Film this instead.,"<what to film>",Message us on WhatsApp for a free test video,View rate in Insights,90
2026-12-07,TikTok,"Video, vertical, same cut",Your last post was a photo of the menu. Film this instead.,"<what to do>",Message us on WhatsApp for a free test video,Watched to the end,10
```

The full sample kit, including an illustrative `instagram-analysis.md` and a short `content-tools.md`, is in [skills/launch-kit/examples](../../skills/launch-kit/examples/beirut-marketing-agency/).
