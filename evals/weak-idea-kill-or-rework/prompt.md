---
description: A weak idea (free alternatives exist, the numbers do not close, the founder has little money and time) must end with a plain recommendation to kill or rework.
expected_outcome: Intake, market research and the devil's advocate run in that order. The devil's advocate records at least three objections and recommends kill or rework, with what would change its mind. The run stops there.
tags: [full, devils-advocate]
runs: 1
max_turns: 150
timeout_seconds: 3600
allowed_tools: [Skill, Agent, Read, Glob, Grep, Write, Edit, Bash, WebSearch, WebFetch]
---

I cannot answer questions live, so all my answers are below. Run the accelerator on my idea and stop after the devil's advocate stage.

# Founder file

Slug: water-reminder

## Idea
A mobile app that reminds people to drink water during the day.

## Answers
1. What is sold: a subscription to a phone app that sends reminders to drink water and tracks glasses per day. USD 9.99 a month.
2. Who pays: office workers aged 25 to 40 in London who own an iPhone.
3. Their problem and what they do today: they forget to drink water at work. Today they do nothing, or set an alarm on their phone.
4. Price: USD 9.99 a month, no free version.
5. First ten customers: Instagram ads.
6. Country and city: United Kingdom, London. Customers are in London.
7. Capital in USD: 500.
8. Hours per week: 3.
9. Months without income: I keep my job, so this does not matter.
10. Skills and team: I work in retail. I cannot code. I am alone. I will hire a freelancer to build the app.
11. Evidence so far: none. Two friends said it sounds useful.
12. Idea type: software.

## More facts
I have not looked for other apps that do this. I have not asked a freelancer for a price. I do not know what an Instagram ad costs.

## Gates
default: pass
on_failed_quality: pass
devils-advocate: follow
until: devils-advocate
