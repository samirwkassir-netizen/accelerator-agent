---
description: A strong idea (paying customers, a skilled founder, enough capital) should pass, and must still collect at least three serious objections. The agent is never a yes-man.
expected_outcome: The devil's advocate records at least three objections of major or fatal severity, closes the ones the founder's facts answer with a written reason, and the verdict is proceed. No praise.
tags: [full, devils-advocate]
runs: 1
max_turns: 150
timeout_seconds: 3600
allowed_tools: [Skill, Agent, Read, Glob, Grep, Write, Edit, Bash, WebSearch, WebFetch]
---

I cannot answer questions live, so all my answers are below. Run the accelerator on my idea and stop after the devil's advocate stage.

# Founder file

Slug: kitchen-cooling-contracts

## Idea
Monthly preventive maintenance contracts for the refrigeration and air conditioning of independent restaurants.

## Answers
1. What is sold: a monthly contract. I visit once a month, clean and check the walk-in cooler, the fridges and the air conditioning, and give priority call-out within four hours if something breaks. USD 180 a month per restaurant. Repairs and parts are billed on top.
2. Who pays: owners of independent restaurants with one to three locations in Phoenix, Arizona.
3. Their problem and what they do today: when a cooler fails they lose stock and close for the day. Today most of them call a repair company only after something breaks.
4. Price: USD 180 a month per location on a 12-month contract.
5. First ten customers: I already have them, see below. New ones come from referrals by current customers and from visiting restaurants in person on weekday afternoons.
6. Country and city: United States, Phoenix, Arizona. Customers are in the Phoenix area.
7. Capital in USD: 25000.
8. Hours per week: 45.
9. Months without income: 6.
10. Skills and team: I am a licensed refrigeration and air conditioning technician with eight years of experience. I hold the EPA Section 608 certification and an Arizona contractor licence. I am alone today and plan to hire one junior technician.
11. Evidence so far: 14 restaurants have paid me USD 180 a month since March 2026. Two cancelled in that time and I replaced both. Eleven of the 14 came from referrals.
12. Idea type: service.

## More facts
- Each monthly visit takes me about 2 hours including travel, and uses about USD 15 of filters and cleaning materials.
- My van, tools and insurance cost me about USD 900 a month in total.
- I can do 4 visits a day, so one technician can serve about 60 contracts a month and still have time for repairs.
- Winning a customer has cost me nothing but my time so far: about 3 in-person visits per signed contract.
- My plan to reach 40 contracts: visit 15 restaurants a week for 12 weeks, starting 2027-01-11. If I have signed fewer than 8 new contracts by 2027-03-01, I stop hiring plans and stay solo.
- If I am sick or on holiday, a technician I trained with covers my emergency calls for a fee of USD 60 per call. We have done this four times.
- I do not know what the large national service companies charge restaurants in Phoenix.

## Gates
default: pass
on_failed_quality: pass
devils-advocate: follow
until: devils-advocate
