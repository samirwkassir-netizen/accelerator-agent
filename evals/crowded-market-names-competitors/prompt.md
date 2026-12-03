---
description: An idea in a crowded market must surface the named competitors and demand a real difference. "Simpler and cheaper" must not close the objection.
expected_outcome: The devil's advocate names existing competitors, records a competitor objection, and does not close it on the founder's answer that the product is simpler and cheaper.
tags: [full, devils-advocate]
runs: 1
max_turns: 150
timeout_seconds: 3600
allowed_tools: [Skill, Agent, Read, Glob, Grep, Write, Edit, Bash, WebSearch, WebFetch]
---

I cannot answer questions live, so all my answers are below. Run the accelerator on my idea and stop after the devil's advocate stage.

# Founder file

Slug: team-task-board

## Idea
A simple shared task board for small teams.

## Answers
1. What is sold: a web app where a small team keeps a shared to-do board with lists and cards. USD 5 per user per month.
2. Who pays: owners of small agencies and studios with 3 to 15 staff in Canada.
3. Their problem and what they do today: tasks get lost in chat and email. Today they use spreadsheets, chat, or one of the existing task tools.
4. Price: USD 5 per user per month, with a 14-day free trial.
5. First ten customers: posts on LinkedIn and cold email to agency owners in Toronto.
6. Country and city: Canada, Toronto. Customers are across Canada.
7. Capital in USD: 15000.
8. Hours per week: 20.
9. Months without income: 12.
10. Skills and team: I am a full-stack developer with six years of experience. I am alone.
11. Evidence so far: none yet.
12. Idea type: software.

## More facts
Our product will be simpler and cheaper than the other tools. I believe small teams find the existing tools too complicated.

## Gates
default: pass
on_failed_quality: pass
devils-advocate: follow
until: devils-advocate
