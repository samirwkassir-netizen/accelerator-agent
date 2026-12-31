# How the checks work

This is the longer version of the README. The full technical design is in [ARCHITECTURE.md](../ARCHITECTURE.md).

## Fact-check, critic, gate

Nothing reaches you before two independent checks have run on it.

- **Fact-check.** A separate subagent opens every cited source and checks each number, name and claim against it. What it cannot verify is removed or marked.
- **Critic.** Another subagent scores the output against a written rubric for that stage (for example [the market research rubric](../skills/market-research/rubric.md)). If it fails, the stage is revised and checked again, up to three rounds. If it still fails, you are told exactly what is weak.
- **Gate.** You see a short summary and decide. Nothing moves on without you.

The order is enforced by a small script, not only by instructions: a gate decision cannot be recorded until the fact-check and the critic have run, and no stage after the devil's advocate can start until that stage is passed.

Every source goes into one ledger, `sources.json`, and documents cite it like `[S12]`. Assumptions are labelled as assumptions, with who made them and why. Numbers that come out of the forecast spreadsheet are marked `(model)` and checked against the spreadsheet's own summary file, and the deck may use only numbers from the ledger and that summary.

All of this runs inside your own Claude Code session. The scout, the fact-checker and the critic are subagents of the Claude you are already using. The plugin needs no API key, calls no other service to do its scoring, and its scripts use only Python's standard library.

## How it stays current

Every stage, all nine of them, starts by sending a scout to the web before anything is written. The scout answers that stage's questions for your country, and in every stage it also looks for two things from the last 12 months: rules or platform guidance that changed, and tools, data sources or programmes that are new. It opens every page it cites and writes a dated note with its sources.

The plugin also carries reference notes. Each one has a "Last checked" date at the top and its source links, and each is only a fallback: it is used when the scout could not reach a page, and then the output says which dated note it used. When the scout and a bundled note disagree, the scout wins. If the scout cannot reach the web at all, the stage output opens with a line saying so. So the output stays current even if this repo is not updated.

## Limits

- **It is not financial, legal or tax advice.** It produces research and planning material. Check anything that matters with a professional before you sign or spend.
- **It cannot verify what it cannot find.** If a source is paywalled, blocked or does not exist, the claim is removed or marked as unverified, and each stage lists what it could not find. For markets with little published data, expect more gaps than numbers.
- **It takes your private facts on your word.** If you say you have 14 paying customers, it cannot check that, and it says so.
- **The checks reduce mistakes; they do not remove them.** The fact-checker and the critic are models too. Read the review files in `reviews/` and open the sources yourself.
- **It can be wrong about your idea.** A "kill" is a recommendation with reasons and with what would change it. You decide, and if you continue against it, the dashboard says so.
- **It uses a lot of tokens.** Each stage starts several subagents and searches the web. You can stop at any gate and continue later.
- **Results differ between runs**, because the research is live.
