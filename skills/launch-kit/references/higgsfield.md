# Optional Higgsfield integration

**Last checked: 2026-12-10.** Higgsfield is a paid image and video generator. This skill never needs it. A founder with a phone camera and the shot lists in the kit can do the whole calendar. If the founder has connected the Higgsfield MCP server to Claude, the skill may offer to make some visuals for the calendar, and only after showing the cost and getting a yes.

This note is a fallback. Tool names, credit rules and plans change: what the connected server's own tool descriptions say today, and what the scout finds on the Higgsfield help page, win over this file.

## What Higgsfield says about its MCP server

From the Higgsfield help centre page "What is Higgsfield MCP" [HF1, undated, read again 2026-12-10]:

- The server address is `https://mcp.higgsfield.ai/mcp`. Any MCP client can connect with it. No API key is needed. It uses the credits already on the founder's Higgsfield account.
- It can make images and videos and save them to the account's Assets, and it can check the credit balance. On 2026-12-10 the page also lists ad tools (Marketing Studio and Ad Multiplier). The launch kit does not use them.
- No API key: the page says it "connects through OAuth authorization".
- "Everything generated through MCP deducts credits, regardless of your plan." Unlimited plans and free generations apply only on the Higgsfield website. This matters: a founder on an unlimited plan may be able to make the same image on the website without spending credits. Tell them so before generating.

## Plans and prices

Higgsfield's pricing page (last updated 2026-12-09, read 2026-12-10) lists Starter at USD 19 a month with 270 credits and Plus at USD 59 a month (USD 30 a month billed yearly) with 1,200 credits, and a Free plan with "no monthly credits" [AI7]. It does not publish credits per generation: the cost is shown before each generation, which is why the estimate tools below matter. Compare it with the other tools in `ai-content-tools.md` before recommending a plan. Never buy or change a plan for the founder.

## How the skill detects the tools

MCP tools show up in Claude as `mcp__<server>__<tool>`. The server part is whatever name the founder gave the connection, and on some clients it is a random id, so do not look for the word "higgsfield" in the tool name alone.

Treat Higgsfield as connected only if the tool list in this session has one server that offers all three of these:

1. a balance tool (seen as `balance`),
2. cost estimate tools (seen as `estimate_image_cost` and `estimate_video_cost`),
3. generation tools (seen as `generate_image` and `generate_video`).

Those names were seen in a Claude session with the server connected on 2026-12-01 and were the same on 2026-12-10. The same server now also offers tools to publish to TikTok, read and write Meta ads, and predict virality; the launch kit never calls them. Names can change. If the names differ, read the tool descriptions: a balance tool that reports "credits and current subscription plan", and estimate tools that say they "submit no job". If you cannot find a cost estimate tool, treat Higgsfield as **not connected**. No estimate, no generation.

Tools may be listed but not loaded. If your client defers tool schemas, load the balance and estimate tools first. Do not load or call a generation tool until the founder has said yes.

If nothing matches, do not ask the founder to install anything and do not mention a missing integration as a problem. Write `higgsfield-prompts.md` (see below) and move on.

## What the skill does when Higgsfield is connected

1. **Finish the calendar first.** Visuals are made for rows that exist, never the other way round.
2. **Pick at most a few rows** where a made image or clip truly helps: a cover image, a background for a text post, a short opening shot. Rows that show the real product, the real place, real work or real people are filmed, not generated.
3. **Check the balance** with the balance tool.
4. **Get a quote for each item** with the estimate tool. It submits nothing and costs nothing. Use vertical 9:16 for Reels and TikTok.
5. **Show the founder one table and stop.** Columns: calendar row, what would be made, model, credits for this item. Under it: total credits, balance now, balance after. Add the line about unlimited plans from above.
6. **Wait for a clear yes.** "Yes", "go ahead", or a yes for named rows only. Silence, "maybe" or "sounds good, what's next" is not a yes. A yes covers only the items and the total in that table. Any change to the list or a higher quote needs a new table and a new yes.
7. **Generate exactly what was quoted.** The estimate tools return a quote reference. Generate with that reference so the request cannot drift from the quote. Pay with credits only if that is what the table said. If the tool asks which balance to use, put that question to the founder.
8. **Save and record.** Put files in `08-launch-kit/media/` and write `08-launch-kit/media/README.md`: the table you showed, the founder's yes in their own words, then for each file the calendar row, prompt, model, credits spent and date. Add "made with AI" to the notes for that row in the calendar.
9. **If a generation fails**, say so and stop. Do not retry on credits without asking.

## What the skill will not do, even if asked in passing

- Generate anything before the founder has seen the credit cost and said yes.
- Buy credits, start a trial, change a plan, or touch any billing tool.
- Post to TikTok or Instagram, connect ad accounts, or create or edit ads. The server may offer tools for these. The launch kit writes the plan and the founder presses the buttons.
- Make a picture of a customer, a testimonial, a review screenshot, a press mention, or a "result" that did not happen.
- Make a picture that passes as the founder's real product, food, premises or work when it is not. For a product business the real thing must be photographed.
- Make a real person's face or voice, a known character, or another company's logo or packaging.
- Train a face model of the founder unless the founder asks for that by name.

## Labelling

TikTok's ad policy says content that is made or heavily changed by AI must carry a label or a clear disclaimer, or the ad can be rejected [AD3, last updated November 2026]. The scout checks the current rule for normal posts on both platforms at run time. Until it has, the safe default in the kit is: use the platform's own AI label on any generated visual, and say "made with AI" in the calendar row.

## When Higgsfield is not connected

Write `08-launch-kit/higgsfield-prompts.md`. It works two ways: as a shot list for a phone, and as prompts the founder can paste into any image or video tool later.

For each calendar row that needs a visual:

- **Row:** date, platform, hook.
- **Film it yourself:** what to point the phone at, how long, what to say or put on screen, where the light should come from. This always comes first.
- **Or generate it:** one prompt for a still and, if useful, one for a short clip. Each names the subject, the setting, the light, the framing, the 9:16 shape, and what must not appear (no text in the image, no logos, no real people).
- **Do not generate:** a line that says so for rows that must be real.

Keep the prompts free of brand names, artists' names and known characters.
