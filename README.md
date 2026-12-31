# Accelerator Agent

**Tests a startup idea like a tough investor, before you spend money on it.** If the idea holds up, it helps you build the plan, the forecast, the pitch deck and the launch kit.

It is a free plugin for [Claude Code](https://code.claude.com/docs/en/overview).

[Website](https://samirkassir.me/accelerator) · [How the checks work](docs/how-it-works.md) · [Technical design](ARCHITECTURE.md) · [MIT licence](LICENSE)

![A slide from the sample investor deck, comparing three ways a small shop can get help with ads](docs/images/sample-slide.png)

*A slide from the [sample deck](skills/investor-deck/examples/). The company and its figures are made up.*

## Install

You need Claude Code and Python 3.8 or newer. Paste these two lines in your terminal:

```bash
claude plugin marketplace add samirwkassir-netizen/accelerator-agent
claude plugin install accelerator@accelerator-agent
```

No Claude Code? The [Startup Idea Test](https://samirkassir.me/accelerator) is a lighter version you can use in the normal Claude app.

## Use it

**Start with the quick test.** It asks five questions, searches the web and gives you one page: the closest rival, how many sales pay your costs, the three hardest questions, and one test to run this week.

```text
/accelerator:quick a subscription box for Lebanese olive oil in Paris
```

**If the idea survives, do the full run.** Open Claude Code in an empty folder and type:

```text
/accelerator:start a subscription box for Lebanese olive oil in Paris
```

Your work is saved in `accelerator/<your-idea>/`. Type `/accelerator:start` again to continue later, or `/accelerator:status` to see where you are.

## The full run

```mermaid
flowchart LR
    I["0 Intake"] --> M["1 Market research"] --> D{"2 Devil's advocate"}
    D -- "idea survives" --> P["3 Positioning"] --> C["4 Capital plan"] --> F["5 Financing map"] --> V["6 Forecast"] --> K["7 Investor deck"] --> L["8 Launch kit"]
    D -- "rework" --> I
    D -- "kill" --> X(["stop"])
```

| Stage | What you get |
|---|---|
| [0 Intake](docs/stages/00-intake.md) | Your idea and your real limits, written down |
| [1 Market research](docs/stages/01-market-research.md) | Customers, competitors and market size, with a source for each claim |
| [2 Devil's advocate](docs/stages/02-devils-advocate.md) | The strongest case against your idea. It may tell you to stop |
| [3 Positioning](docs/stages/03-positioning.md) | Who it is for, and why they would choose you |
| [4 Capital plan](docs/stages/04-capital-plan.md) | What to spend first with the money you have |
| [5 Financing map](docs/stages/05-financing-map.md) | Real funding options for your country |
| [6 Forecast and valuation](docs/stages/06-forecast-valuation.md) | A spreadsheet with a bad, a normal and a good case |
| [7 Investor deck](docs/stages/07-investor-deck.md) | A pitch deck in one HTML file |
| [8 Launch kit](docs/stages/08-launch-kit.md) | A landing page and a plan for your first posts |

Two separate checks run on each stage before you see it. One agent opens the sources and checks the claims. Another scores the work against a written list. Then you decide whether to go on.

## How it is built

- **Skills** (`skills/`) are written instructions, one folder for each stage.
- **Agents** (`agents/`) are six helpers with one job each, such as finding facts, checking them or arguing against the idea.
- **Scripts** are four Python programs with no extra packages. One keeps the steps in order. The others build the spreadsheet, build the deck and check the launch kit.

The AI does the research and the writing. The scripts do the sums and make sure no check is skipped.

```
.claude-plugin/   plugin name, version and install information
skills/           the stages, plus quick, start and status
agents/           the six helpers
scripts/          state.py, which keeps the order, and test.sh
hooks/            checks the saved files after a direct edit
docs/             one page for each stage, and how the checks work
evals/            test ideas for the whole plugin
examples/         one idea taken through the first stages
```

## Tests

```bash
./scripts/test.sh
```

This runs the self-tests of the four scripts. It also builds 40 random forecasts and compares each one with a second, separately written calculation, to the cent. It takes about a minute and also runs on GitHub after every push.

The [evals](evals/README.md) test the AI part with six ideas, from an illegal one to a strong one. They are written but **have not been run yet**.

## Limits

- It is not financial, legal or tax advice.
- The checks catch mistakes, but not all of them. Open the sources yourself.
- The full run uses a lot of your Claude usage. You can stop after any stage.
- The [worked example](examples/beirut-marketing-agency/) is not finished. It stops during stage 2, and [its notes](examples/beirut-marketing-agency/RUN_NOTES.md) say why.

There is more in [How the checks work](docs/how-it-works.md#limits). For runs without a person at the keyboard, see [file mode](docs/headless.md).

Built by [Samir Kassir](https://samirkassir.me) with Claude Code.
