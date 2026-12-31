# Run notes

The founder in this example, Karim, is fictional. The run is an illustration of what the agent does, not a real business.

## How it was produced

A Claude session loaded the plugin's skills and agent files and followed them step by step, calling `scripts/state.py` for every state change, with the founder's answers taken from `founder.md`. It was not run with `claude -p`, because command-line Claude Code was logged out on the machine.

- **2 December 2026:** intake, market research, and the devil's advocate up to its first judgement. The session then ran out of usage.
- **31 December 2026:** the closing audit, a corrected judgement, and the gate. The market research was not repeated, so its prices are from early December.

## How it ended

| Stage | Status |
|---|---|
| 0 Intake | passed |
| 1 Market research | passed |
| 2 Devil's advocate | ten objections, one closed, one conceded, eight open. Recommendation: kill |
| 3 to 8 | not run, because the idea was killed |

`founder.md` says `devils-advocate: follow`, so the gate followed the recommendation.

The closing audit passed the judgement with a score of 0.90 and asked for four corrections. One was a wrong figure: USD 515 a month was given as income after the designer's share, and the right figure is USD 395. All four were made before the gate.

The objections here are longer than the tool writes now. The limit is 45 words each today.

`accelerator/beirut-social-ads-agency/state.json` is the source of truth. Files ending in `.pending.json` or `.merged` are the loop's working files.
