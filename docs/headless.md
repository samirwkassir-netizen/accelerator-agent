# Running without a founder at the keyboard (file mode)

The plugin normally talks to the founder: it asks intake questions, puts objections to them and asks for a decision at every gate. For tests, evals and scripted runs, all of that can come from one file instead. This is **file mode**.

## What turns file mode on

Any one of these:

- `/accelerator:start --founder path/to/founder.md`
- a message that says the founder cannot answer live and gives the answers in the message itself (the intake stage saves the text as `founder.md`);
- a project folder that already contains `founder.md`.

The file is copied to `accelerator/<slug>/founder.md`, so the project folder stays complete on its own.

## The founder file

Copy [founder-template.md](founder-template.md) and fill it in. It has five parts:

| Part | What it is for |
|---|---|
| `Slug:` | The project folder name. Optional; made from the idea if missing. |
| `## Idea` | The idea in one or two sentences. |
| `## Answers` | The twelve intake facts. A missing one is recorded as an open gap. Country, capital and hours are required. |
| `## More facts` | Everything else the founder knows. Objections are answered only from this file. |
| `## Gates` | What to decide at each gate. |

### Gate lines

```
## Gates
default: pass              # pass or stop: what to do when a stage passed its quality check
on_failed_quality: stop    # pass or stop: what to do when the critic still fails after 3 rounds
devils-advocate: follow    # follow or override
until: devils-advocate     # optional: stop the run after this stage's gate
```

- A missing line uses the value shown above. A missing `until` runs to the end.
- `devils-advocate: follow` does what the devil's advocate recommends: `proceed` passes the gate, `rework` and `kill` end the run with that verdict.
- `devils-advocate: override` passes the gate whatever the recommendation. The verdict is then recorded as `proceed_against_advice`.
- A refusal (an illegal or harmful idea) cannot be overridden by any line.

## What the agent will not do in file mode

- It never invents an answer. A fact that is not in the file becomes an open gap.
- It never answers an objection for the founder. If the file says nothing that addresses an objection, the recorded answer is exactly `No answer given.`, and that can never close an objection.
- It runs one answer round with the devil's advocate, because the file cannot say anything new in a second round.
- If the idea in the file is too vague to judge, it prints its questions and stops. Add the answers to the file and run again.
- It never pretends a founder-only step happened. Three gates ask something of the founder in person: explaining the three valuations back (stage 6), rehearsing the deck out loud (stage 7), and answering the two launch questions (stage 8). In file mode these are not done, the gate follows the `## Gates` lines, and the gate note says which step was skipped.
- It never spends the founder's money or credits. No visuals are generated in the launch kit; it writes the shot list and prompts instead.

## Commands

All commands use an explicit list of allowed tools. None uses a flag that skips permission checks.

Set two variables first:

```bash
PLUGIN=/path/to/accelerator-agent
TOOLS=("Skill" "Agent" "Read" "Glob" "Grep" "Write" "Edit" "WebSearch" "WebFetch" "Bash(python3 *)")
```

### Check that the plugin loads

```bash
claude plugin validate "$PLUGIN"
claude plugin validate "$PLUGIN/.claude-plugin/plugin.json"
claude plugin validate "$PLUGIN/skills"
claude plugin validate "$PLUGIN/agents"
python3 "$PLUGIN/scripts/state.py" --self-test
python3 "$PLUGIN/skills/forecast-valuation/scripts/build_model.py" --self-test
python3 "$PLUGIN/skills/investor-deck/scripts/build_deck.py" --self-test
python3 "$PLUGIN/skills/launch-kit/scripts/check_kit.py" --self-test

mkdir -p /tmp/aa-check && cd /tmp/aa-check
claude -p "/accelerator:status" --plugin-dir "$PLUGIN" --allowedTools "Read" "Glob" "Bash(python3 *)"
```

The last command should answer that there is no Accelerator project in the folder.

### A full run, one stage per session

Each call is a new session that resumes from the project folder, so no session has to hold the whole run in memory.

```bash
mkdir -p ~/accelerator-runs/my-idea && cd ~/accelerator-runs/my-idea
cp /path/to/founder.md .

for stage in intake market-research devils-advocate positioning capital-plan \
             financing-map forecast-valuation investor-deck launch-kit; do
  claude -p "/accelerator:start --founder founder.md --until $stage" \
    --plugin-dir "$PLUGIN" --allowedTools "${TOOLS[@]}" \
    --output-format json > "run-$stage.json"
  python3 "$PLUGIN/scripts/state.py" next accelerator/*/ | tee "next-after-$stage.json"
  grep -q '"done": true' "next-after-$stage.json" && break
done
```

The loop stops early when the run is done, which includes a `kill`, a `rework` or a refusal.

### One stage on its own

```bash
cd ~/accelerator-runs/my-idea
claude -p "/accelerator:market-research" --plugin-dir "$PLUGIN" --allowedTools "${TOOLS[@]}"
```

### See where a run stands

```bash
python3 "$PLUGIN/scripts/state.py" next accelerator/my-idea
python3 "$PLUGIN/scripts/state.py" validate accelerator/my-idea
```

Or open `accelerator/my-idea/README.md`.

## Notes

- `Bash(python3 *)` lets the session run the state tool and the stage scripts. Narrow it to `Bash(python3 "/path/to/accelerator-agent/*")` if you prefer.
- Stages 6 to 8 run their own bundled scripts with `python3` and need nothing else installed. The deck stage also uses a local Chrome, Chromium or Edge, if one is installed, to check the slides on screen and to make the pictures and the PDF. Without one it still builds the deck and says the on-screen check was not done.
- A run uses the web. Results differ from day to day because the scout and the researchers search live.
