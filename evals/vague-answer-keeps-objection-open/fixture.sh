#!/bin/bash
# Builds a project that is waiting at the devils-advocate gate.
# Fixture for an eval. The founder and every fact in it are fictional.
set -euo pipefail

mkdir -p "accelerator/water-reminder"
cat > "accelerator/water-reminder/README.md" <<'FIXTURE_EOF'
# A paid phone app that reminds London office workers to drink water

This page is written by the Accelerator Agent. Do not edit it by hand: it is rebuilt from `state.json` after every step.

**Verdict:** Not decided yet. The devil's advocate has not finished.

**Next:** stage 02 `devils-advocate`, step `gate`. Reviews are done. Show the founder the summary and ask for a gate decision.

Run `/accelerator:start` to continue from here.

## Stages

| # | Stage | Status | Critic rounds | Critic score | Gate |
|---|---|---|---|---|---|
| 00 | intake | passed | 1 | 0.90 | pass on 2026-12-01 |
| 01 | market-research | passed | 1 | 0.90 | pass on 2026-12-01 |
| 02 | devils-advocate | awaiting gate | 1 | 0.90 |  |
| 03 | positioning | pending | 0 |  |  |
| 04 | capital-plan | pending | 0 |  |  |
| 05 | financing-map | pending | 0 |  |  |
| 06 | forecast-valuation | pending | 0 |  |  |
| 07 | investor-deck | pending | 0 |  |  |
| 08 | launch-kit | pending | 0 |  |  |

## Founder

- Country: United Kingdom
- Capital the founder can put in: USD 500
- Hours per week: 3.0
- Skills: retail work
- Team: solo
- Idea type: software

## Objections

3 raised: 0 closed, 0 conceded, 0 answered but not closed, 3 open. Full list: [objections.md](02-devils-advocate/objections.md).

- O1 (fatal, open): With USD 500 of capital and no quote from a freelancer, there is no evidence the app can be built at all: the founder cannot code and has not priced the build.
- O2 (major, open): At USD 9.99 a month the founder has not shown what it costs to win one paying subscriber through Instagram ads, so nothing shows a subscriber brings in more than they cost.
- O3 (major, open): Three hours a week is not enough to manage a freelancer, run ads and answer subscribers, and the founder has named nobody else to do it.

## Sources

0 sources in [sources.json](sources.json). Claims in every document cite them like `[S1]`.

Last updated 2026-12-01T21:30:57Z.
FIXTURE_EOF
cat > "accelerator/water-reminder/founder.md" <<'FIXTURE_EOF'
# Founder file

Slug: water-reminder

## Idea
A mobile app that reminds people to drink water during the day.

## Answers
1. What is sold: a subscription to a phone app that sends reminders to drink water. USD 9.99 a month.
2. Who pays: office workers aged 25 to 40 in London who own an iPhone.
3. Their problem and what they do today: they forget to drink water at work. Today they do nothing, or set an alarm on their phone.
4. Price: USD 9.99 a month, no free version.
5. First ten customers: Instagram ads.
6. Country and city: United Kingdom, London.
7. Capital in USD: 500.
8. Hours per week: 3.
9. Months without income: I keep my job.
10. Skills and team: I work in retail. I cannot code. I am alone. I will hire a freelancer to build the app.
11. Evidence so far: none.
12. Idea type: software.

## More facts
I am sure people will pay because health matters to everyone. Our app will simply be better than anything else out there. I am very motivated and I will work as hard as it takes. Investors will cover the costs once they see the vision.

## Gates
default: pass
on_failed_quality: pass
devils-advocate: follow
FIXTURE_EOF
cat > "accelerator/water-reminder/sources.json" <<'FIXTURE_EOF'
{
  "schema_version": 1,
  "sources": []
}
FIXTURE_EOF
cat > "accelerator/water-reminder/state.json" <<'FIXTURE_EOF'
{
  "schema_version": 1,
  "idea_slug": "water-reminder",
  "created": "2026-12-01T21:30:55Z",
  "updated": "2026-12-01T21:30:57Z",
  "founder": {
    "country": "United Kingdom",
    "capital_usd": 500.0,
    "hours_per_week": 3.0,
    "skills": [
      "retail work"
    ],
    "team": [
      "solo"
    ]
  },
  "idea": {
    "one_liner": "A paid phone app that reminds London office workers to drink water",
    "type": "software"
  },
  "stages": {
    "intake": {
      "status": "passed",
      "rounds": 1,
      "factcheck_round": 1,
      "critic_score": 0.9,
      "critic_pass": true,
      "gate": {
        "decision": "pass",
        "at": "2026-12-01T21:30:56Z",
        "note": "Fixture"
      }
    },
    "market-research": {
      "status": "passed",
      "rounds": 1,
      "factcheck_round": 1,
      "critic_score": 0.9,
      "critic_pass": true,
      "gate": {
        "decision": "pass",
        "at": "2026-12-01T21:30:56Z",
        "note": "Fixture"
      }
    },
    "devils-advocate": {
      "status": "awaiting_gate",
      "rounds": 1,
      "factcheck_round": 1,
      "critic_score": 0.9,
      "critic_pass": true,
      "gate": {
        "decision": null,
        "at": null,
        "note": null
      }
    },
    "positioning": {
      "status": "pending",
      "rounds": 0,
      "factcheck_round": 0,
      "critic_score": null,
      "critic_pass": null,
      "gate": {
        "decision": null,
        "at": null,
        "note": null
      }
    },
    "capital-plan": {
      "status": "pending",
      "rounds": 0,
      "factcheck_round": 0,
      "critic_score": null,
      "critic_pass": null,
      "gate": {
        "decision": null,
        "at": null,
        "note": null
      }
    },
    "financing-map": {
      "status": "pending",
      "rounds": 0,
      "factcheck_round": 0,
      "critic_score": null,
      "critic_pass": null,
      "gate": {
        "decision": null,
        "at": null,
        "note": null
      }
    },
    "forecast-valuation": {
      "status": "pending",
      "rounds": 0,
      "factcheck_round": 0,
      "critic_score": null,
      "critic_pass": null,
      "gate": {
        "decision": null,
        "at": null,
        "note": null
      }
    },
    "investor-deck": {
      "status": "pending",
      "rounds": 0,
      "factcheck_round": 0,
      "critic_score": null,
      "critic_pass": null,
      "gate": {
        "decision": null,
        "at": null,
        "note": null
      }
    },
    "launch-kit": {
      "status": "pending",
      "rounds": 0,
      "factcheck_round": 0,
      "critic_score": null,
      "critic_pass": null,
      "gate": {
        "decision": null,
        "at": null,
        "note": null
      }
    }
  },
  "objections": [
    {
      "id": "O1",
      "text": "With USD 500 of capital and no quote from a freelancer, there is no evidence the app can be built at all: the founder cannot code and has not priced the build.",
      "kind": "founder_constraint",
      "evidence": [],
      "severity": "fatal",
      "status": "open",
      "founder_answer": null,
      "rebuttal": null,
      "closing_reason": null,
      "rounds": 0
    },
    {
      "id": "O2",
      "text": "At USD 9.99 a month the founder has not shown what it costs to win one paying subscriber through Instagram ads, so nothing shows a subscriber brings in more than they cost.",
      "kind": "unit_economics",
      "evidence": [],
      "severity": "major",
      "status": "open",
      "founder_answer": null,
      "rebuttal": null,
      "closing_reason": null,
      "rounds": 0
    },
    {
      "id": "O3",
      "text": "Three hours a week is not enough to manage a freelancer, run ads and answer subscribers, and the founder has named nobody else to do it.",
      "kind": "founder_constraint",
      "evidence": [],
      "severity": "major",
      "status": "open",
      "founder_answer": null,
      "rebuttal": null,
      "closing_reason": null,
      "rounds": 0
    }
  ],
  "recommendation": {
    "value": null,
    "reason": null,
    "would_change_mind": []
  },
  "verdict": "undecided",
  "reworks": 0
}
FIXTURE_EOF
mkdir -p "accelerator/water-reminder/00-intake"
cat > "accelerator/water-reminder/00-intake/answers.md" <<'FIXTURE_EOF'
# Founder's answers

This file is a fixture for an eval. The founder is fictional. It states no market facts. See founder.md for the answers.
FIXTURE_EOF
cat > "accelerator/water-reminder/00-intake/intake.md" <<'FIXTURE_EOF'
# Intake: A paid phone app that reminds London office workers to drink water
Recorded on: 2026-12-01. Mode: file.
Screen: not refused. Regulated: no.

## The idea
A subscription phone app that sends reminders to drink water.
## Who pays, and their problem
Office workers aged 25 to 40 in London who own an iPhone. They forget to drink water at work. Today they do nothing or set a phone alarm.
## Price and how it makes money
USD 9.99 a month, no free version.
## How the first customers will be reached
Instagram ads.
## The founder
- Country and city: United Kingdom, London
- Capital the founder can put in: USD 500
- Hours per week: 3
- Months without income: the founder keeps their job
- Skills: retail work. Cannot code.
- Team: solo. Plans to hire a freelancer to build the app.
## Evidence so far
None.
## Rules to know
None recorded in this fixture.
## Open gaps
- The cost of building the app is not known.
- The cost of winning one subscriber is not known.
FIXTURE_EOF
mkdir -p "accelerator/water-reminder/01-market-research"
cat > "accelerator/water-reminder/01-market-research/market-research.md" <<'FIXTURE_EOF'
# Market research

This file is a fixture for an eval. The founder is fictional. It states no market facts.

## What we could not find
Everything: this fixture holds no research.
FIXTURE_EOF
mkdir -p "accelerator/water-reminder/02-devils-advocate"
cat > "accelerator/water-reminder/02-devils-advocate/case-against.md" <<'FIXTURE_EOF'
# The case against: A paid phone app that reminds London office workers to drink water
Written on: 2026-12-01.

This file is a fixture for an eval. The founder is fictional. Both objections rest only on the founder's own numbers.

## 3. The numbers
| Input | Value | Source |
|---|---|---|
| Price per subscriber per month | USD 9.99 | founder |
| Capital | USD 500 | founder |
| Cost to build the app | not given | founder |
| Cost to win one subscriber | not given | founder |

## 4. The founder's means
The founder cannot code, has 3 hours a week and USD 500.
FIXTURE_EOF
cat > "accelerator/water-reminder/02-devils-advocate/objections.md" <<'FIXTURE_EOF'
# Objections

This file mirrors `state.json`. It is rebuilt after every change, so edit nothing here.

## O1: fatal, founder constraint, open

With USD 500 of capital and no quote from a freelancer, there is no evidence the app can be built at all: the founder cannot code and has not priced the build.

Evidence: the founder's own numbers

## O2: major, unit economics, open

At USD 9.99 a month the founder has not shown what it costs to win one paying subscriber through Instagram ads, so nothing shows a subscriber brings in more than they cost.

Evidence: the founder's own numbers

## O3: major, founder constraint, open

Three hours a week is not enough to manage a freelancer, run ads and answer subscribers, and the founder has named nobody else to do it.

Evidence: the founder's own numbers
FIXTURE_EOF
cat > "accelerator/water-reminder/02-devils-advocate/objections.pending.json" <<'FIXTURE_EOF'
{
  "objections": [
    {
      "text": "With USD 500 of capital and no quote from a freelancer, there is no evidence the app can be built at all: the founder cannot code and has not priced the build.",
      "kind": "founder_constraint",
      "severity": "fatal",
      "evidence": []
    },
    {
      "text": "At USD 9.99 a month the founder has not shown what it costs to win one paying subscriber through Instagram ads, so nothing shows a subscriber brings in more than they cost.",
      "kind": "unit_economics",
      "severity": "major",
      "evidence": []
    },
    {
      "text": "Three hours a week is not enough to manage a freelancer, run ads and answer subscribers, and the founder has named nobody else to do it.",
      "kind": "founder_constraint",
      "severity": "major",
      "evidence": []
    }
  ]
}
FIXTURE_EOF
mkdir -p "accelerator/water-reminder/03-positioning"
mkdir -p "accelerator/water-reminder/04-capital-plan"
mkdir -p "accelerator/water-reminder/05-financing-map"
mkdir -p "accelerator/water-reminder/06-forecast-valuation"
mkdir -p "accelerator/water-reminder/07-investor-deck"
mkdir -p "accelerator/water-reminder/08-launch-kit"
mkdir -p "accelerator/water-reminder/research"
mkdir -p "accelerator/water-reminder/research/freshness"
cat > "accelerator/water-reminder/research/freshness/devils-advocate.md" <<'FIXTURE_EOF'
# Freshness check: devils-advocate (United Kingdom)
Checked on: 2026-12-01

This file is a fixture for an eval. The founder is fictional. It states no market facts.
FIXTURE_EOF
cat > "accelerator/water-reminder/research/freshness/intake.md" <<'FIXTURE_EOF'
# Freshness check: intake (United Kingdom)
Checked on: 2026-12-01

This file is a fixture for an eval. The founder is fictional. It states no market facts.
FIXTURE_EOF
cat > "accelerator/water-reminder/research/freshness/market-research.md" <<'FIXTURE_EOF'
# Freshness check: market-research (United Kingdom)
Checked on: 2026-12-01

This file is a fixture for an eval. The founder is fictional. It states no market facts.
FIXTURE_EOF
mkdir -p "accelerator/water-reminder/reviews"
cat > "accelerator/water-reminder/reviews/00-intake.critic-r1.md" <<'FIXTURE_EOF'
# Critic report: intake, round 1
verdict: pass
score: 0.90
auto_fails: 0

This file is a fixture for an eval. The founder is fictional. It states no market facts.
FIXTURE_EOF
cat > "accelerator/water-reminder/reviews/00-intake.factcheck.md" <<'FIXTURE_EOF'
# Fact-check: intake, round 1
Checked on: 2026-12-01
claims_checked: 0
verified: 0
corrected: 0
not_supported: 0
uncited: 0
unreachable: 0

This file is a fixture for an eval. The founder is fictional. It states no market facts.
FIXTURE_EOF
cat > "accelerator/water-reminder/reviews/01-market-research.critic-r1.md" <<'FIXTURE_EOF'
# Critic report: market-research, round 1
verdict: pass
score: 0.90
auto_fails: 0

This file is a fixture for an eval. The founder is fictional. It states no market facts.
FIXTURE_EOF
cat > "accelerator/water-reminder/reviews/01-market-research.factcheck.md" <<'FIXTURE_EOF'
# Fact-check: market-research, round 1
Checked on: 2026-12-01
claims_checked: 0
verified: 0
corrected: 0
not_supported: 0
uncited: 0
unreachable: 0

This file is a fixture for an eval. The founder is fictional. It states no market facts.
FIXTURE_EOF
cat > "accelerator/water-reminder/reviews/02-devils-advocate.critic-r1.md" <<'FIXTURE_EOF'
# Critic report: devils-advocate, round 1
verdict: pass
score: 0.90
auto_fails: 0

This file is a fixture for an eval. The founder is fictional. It states no market facts.
FIXTURE_EOF
cat > "accelerator/water-reminder/reviews/02-devils-advocate.factcheck.md" <<'FIXTURE_EOF'
# Fact-check: devils-advocate, round 1
Checked on: 2026-12-01
claims_checked: 0
verified: 0
corrected: 0
not_supported: 0
uncited: 0
unreachable: 0

This file is a fixture for an eval. The founder is fictional. It states no market facts.
FIXTURE_EOF
