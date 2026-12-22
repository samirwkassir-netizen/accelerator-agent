# Accelerator Agent

From a startup idea to a launch plan.

You bring a startup idea. The agent tests it like a tough but fair investor. If the idea holds up, it builds everything you need to launch and raise money: market research, a plan for your budget, where to get funding, a forecast and valuation, an animated investor deck, and a launch kit.

It is a plugin for [Claude Code](https://code.claude.com/docs/en/overview). It is open source, under the MIT licence.

## How it works

```mermaid
flowchart LR
    I["0 intake"] --> M["1 market research"] --> D{"2 devil's advocate"}
    D -- "idea survives" --> P["3 positioning"] --> C["4 capital plan"] --> F["5 financing map"] --> V["6 forecast and valuation"] --> K["7 investor deck"] --> L["8 launch kit"]
    D -- "rework" --> I
    D -- "kill" --> X(["run stops"])
```

Every stage runs the same five steps:

```mermaid
flowchart LR
    S["Scout: what has changed?"] --> G["Generate"] --> FC["Fact-check"] --> CR["Critic"] --> GT["Gate: you decide"]
    CR -- "fails, up to 3 rounds" --> G
```

The design is explained in [ARCHITECTURE.md](ARCHITECTURE.md).

## Install

You need Claude Code and Python 3.8 or newer (`python3`). The plugin installs nothing else.

From your shell:

```bash
claude plugin marketplace add samirwkassir-netizen/accelerator-agent
claude plugin install accelerator@accelerator-agent
```

Or inside a Claude Code session:

```text
/plugin marketplace add samirwkassir-netizen/accelerator-agent
/plugin install accelerator@accelerator-agent
```

To try it without installing, clone the repo and load it for one session:

```bash
git clone https://github.com/samirwkassir-netizen/accelerator-agent
claude --plugin-dir ./accelerator-agent
```

## Try the quick test first

```text
/accelerator:quick a subscription box for Lebanese olive oil in Paris
```

It asks five questions, searches the web, and gives you one page: the closest rival and its price, how many customers you need to cover your costs, the three hardest questions, a plain call, and one test to run this week. It uses a small part of what a full run uses. No second agent checks it, so open the links yourself. If the idea survives, `/accelerator:start` keeps your answers and does the full job.

## The full run


1. Make an empty folder for your idea and start Claude Code in it.
2. Type `/accelerator:start` followed by your idea in a sentence or two.
3. Answer the intake questions: what you sell, who pays, your country, the money and hours you have.
4. Read the summary at each gate and choose: pass, revise, stop or kill.

Your work is saved in `accelerator/<your-idea>/`. Open the `README.md` in that folder to see where you are. Run `/accelerator:start` again at any time to continue, or `/accelerator:status` to see what is next.

## The nine stages

Each stage is its own command, so you can run one on its own once the stages before it have passed.

| # | Command | What you get | Read more |
|---|---|---|---|
| 0 | `/accelerator:intake` | Your idea and your real limits, written down. Illegal ideas are refused; vague ones get sharper questions. | [docs](docs/stages/00-intake.md) |
| 1 | `/accelerator:market-research` | Web research with every claim cited: the problem, the customers, the competitors, and the market size built bottom-up. | [docs](docs/stages/01-market-research.md) |
| 2 | `/accelerator:devils-advocate` | An adversary that argues you out of the idea with evidence. Objections close only on specific, backed answers. It may tell you to kill the idea. | [docs](docs/stages/02-devils-advocate.md) |
| 3 | `/accelerator:positioning` | Who it is for, why them, why now, and what a quick AI-built copy cannot take from you. | [docs](docs/stages/03-positioning.md) |
| 4 | `/accelerator:capital-plan` | What to spend first with the money you actually have, and the milestones that open the next round. | [docs](docs/stages/04-capital-plan.md) |
| 5 | `/accelerator:financing-map` | Real, named funding options verified for your country. Equity and debt in plain words. | [docs](docs/stages/05-financing-map.md) |
| 6 | `/accelerator:forecast-valuation` | A real spreadsheet with bear, base and bull cases, and a valuation done three ways. | [docs](docs/stages/06-forecast-valuation.md) |
| 7 | `/accelerator:investor-deck` | An animated pitch deck in a single HTML file, with every number taken from the sources ledger or the forecast model. | [docs](docs/stages/07-investor-deck.md) |
| 8 | `/accelerator:launch-kit` | A landing page (free hosting, GitHub Pages included), an Instagram analysis, a social media plan, a content calendar, AI content tool costs, and delivery or chatbot options. | [docs](docs/stages/08-launch-kit.md) |

Three more commands: `/accelerator:quick` gives a one-page answer, `/accelerator:start` runs the stages in order and resumes a run, and `/accelerator:status` shows where a run stands.

## How quality is checked

Nothing reaches you before two independent checks have run on it.

- **Fact-check.** A separate subagent opens every cited source and checks each number, name and claim against it. What it cannot verify is removed or marked.
- **Critic.** Another subagent scores the output against a written rubric for that stage (for example [the market research rubric](skills/market-research/rubric.md)). If it fails, the stage is revised and checked again, up to three rounds. If it still fails, you are told exactly what is weak.
- **Gate.** You see a short summary and decide. Nothing moves on without you.

The order is enforced by a small script, not only by instructions: a gate decision cannot be recorded until the fact-check and the critic have run, and no stage after the devil's advocate can start until that stage is passed.

Every source goes into one ledger, `sources.json`, and documents cite it like `[S12]`. Assumptions are labelled as assumptions, with who made them and why. Numbers that come out of the forecast spreadsheet are marked `(model)` and checked against the spreadsheet's own summary file, and the deck may use only numbers from the ledger and that summary.

All of this runs inside your own Claude Code session. The scout, the fact-checker and the critic are subagents of the Claude you are already using. The plugin needs no API key, calls no other service to do its scoring, and its scripts use only Python's standard library.

## How it stays current

Every stage, all nine of them, starts by sending a scout to the web before anything is written. The scout answers that stage's questions for your country, and in every stage it also looks for two things from the last 12 months: rules or platform guidance that changed, and tools, data sources or programmes that are new. It opens every page it cites and writes a dated note with its sources.

The plugin also carries reference notes. Each one has a "Last checked" date at the top and its source links, and each is only a fallback: it is used when the scout could not reach a page, and then the output says which dated note it used. When the scout and a bundled note disagree, the scout wins. If the scout cannot reach the web at all, the stage output opens with a line saying so. So the output stays current even if this repo is not updated.

## Evals

The [evals](evals/README.md) folder holds test ideas in Claude Code's own `claude plugin eval` format: an illegal idea, a vague idea, a weak idea, an idea in a crowded market, a strong idea, and a founder who answers objections with nothing but confidence. The graders check what the agent did (which tools it called, what it wrote to the state), not the words it used.

Status on 2026-12-01: the cases are written and the plugin validates, but the suite has not been run yet, because the eval command needs a newer Claude Code than the one this was built with. The commands to run it are in the evals README.

## Limits, said plainly

- **It is not financial, legal or tax advice.** It produces research and planning material. Check anything that matters with a professional before you sign or spend.
- **It cannot verify what it cannot find.** If a source is paywalled, blocked or does not exist, the claim is removed or marked as unverified, and each stage lists what it could not find. For markets with little published data, expect more gaps than numbers.
- **It takes your private facts on your word.** If you say you have 14 paying customers, it cannot check that, and it says so.
- **The checks reduce mistakes; they do not remove them.** The fact-checker and the critic are models too. Read the review files in `reviews/` and open the sources yourself.
- **It can be wrong about your idea.** A "kill" is a recommendation with reasons and with what would change it. You decide, and if you continue against it, the dashboard says so.
- **It uses a lot of tokens.** Each stage starts several subagents and searches the web. You can stop at any gate and continue later.
- **Results differ between runs**, because the research is live.

## Worked example

One idea run through the agent: a 20-year-old student's social-ads agency in Beirut, started with USD 5,000. The founder is fictional and the run is an illustration.

**Status on 3 December 2026: in progress.** Intake and market research are complete, each with its fact-check and critic reviews. The devil's advocate has filed ten objections (1 fatal, 8 major, 1 minor) and judged the first round of answers; its verdict is not decided yet. Stages 3 to 8 have not been run for this idea.

Everything produced so far is in [examples/beirut-marketing-agency/](examples/beirut-marketing-agency/). [RUN_NOTES.md](examples/beirut-marketing-agency/RUN_NOTES.md) says how it was produced.

Until the run is complete, three skills carry their own stand-alone samples: [a forecast and valuation](skills/forecast-valuation/examples/beirut-marketing-agency/), [a deck](skills/investor-deck/examples/) built from that forecast, and [a launch kit](skills/launch-kit/examples/beirut-marketing-agency/) for a different made-up business. Each says at the top what is made up.

## Running it without a person at the keyboard

For tests and scripted runs, the founder's answers and gate choices can come from a file. See [docs/headless.md](docs/headless.md).

## Repository layout

```
.claude-plugin/     plugin.json and marketplace.json
skills/             one folder per stage, plus quick, start, status and the shared stage-loop
                    stages 6 to 8 carry their own script: build_model.py, build_deck.py, check_kit.py
agents/             scout, market-researcher, devils-advocate, funding-researcher, fact-checker, critic
scripts/state.py    the state tool
                    (all four scripts: python3, standard library only, each has --self-test)
hooks/hooks.json    one hook: validates state files after a direct edit
docs/               stage pages, design notes, headless mode
evals/              test ideas for claude plugin eval
```

## Credit and licence

Built by Samir Kassir ([samirkassir.me](https://samirkassir.me)) with Claude Code.

MIT licence. Copyright 2026 Samir Kassir. See [LICENSE](LICENSE).
