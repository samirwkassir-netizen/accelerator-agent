# Guidance notes: what this plugin follows, and where each rule comes from

Read on 2026-12-01, with Claude Code 2.1.251 installed. These notes record what was read before the plugin was designed, so a reviewer can check each design choice against its source. Where the docs describe a newer Claude Code than the one installed, that is said.

## Anthropic engineering posts

| Rule this plugin follows | Where it comes from |
|---|---|
| Use a workflow (a fixed path in code) when the steps are known, and an agent only where the steps cannot be predicted. The nine stages and the five loop steps are a fixed path. | "Building effective agents", 2024-12-19. https://www.anthropic.com/engineering/building-effective-agents |
| Find the simplest thing that works. Add complexity only when it is needed. No framework: plain skills, subagents and one script. | Same post. |
| Prompt chaining with programmatic checks ("gates") between steps. Here: `state.py check`, `record-critic` and `gate` refuse to move forward out of order. | Same post, "Prompt chaining". |
| Evaluator-optimizer: one model writes, another scores against clear criteria, in a loop. Use it when the criteria are clear and revision measurably helps. Here: the critic and a written rubric per stage. | Same post, "Evaluator-optimizer". |
| Orchestrator and workers for subtasks that are separate jobs. Here: `/accelerator:start` calls one subagent per job. | Same post, "Orchestrator-workers". |
| Stop conditions, such as a maximum number of iterations, keep control. Agents pause for human feedback at checkpoints. Here: 3 critic rounds, 3 answer rounds, a human gate at the end of every stage, `maxTurns` on every subagent. | Same post, "Agents". |
| Design tools so mistakes are hard to make ("poka-yoke"), for example by requiring absolute paths. Document each tool like a docstring for a new colleague. Here: all state writes go through one script with guarded commands and clear error messages; subagents get absolute paths. | Same post, appendix 2. |
| A few well-chosen tools, clear names, specific and actionable error messages, token-efficient output. Here: `state.py` commands print one line or a small JSON object, and every error says what to do next. | Anthropic Engineering, post on writing tools for agents, 2025-09-11. https://www.anthropic.com/engineering/writing-tools-for-agents |
| Build with evaluations: realistic tasks, read the transcripts, iterate. Here: the `evals/` suite. | Same post. |
| Context is a finite resource. Keep prompts at the right altitude: specific enough to guide, not a pile of if-else rules. Start minimal and add instructions for observed failures. | Anthropic Engineering, post on context engineering for agents, 2025-09-29. https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents |
| Load information just in time and disclose it progressively. Here: each stage skill is short; rubrics and reference notes are read only by the step that needs them. | Same post. |
| Keep structured notes outside the context window and reload them. Here: `state.json`, `sources.json`, review files and freshness notes on disk; nothing depends on conversation memory. | Same post. |
| Subagents work in a clean context and return a condensed summary. Here: every subagent's final message is capped at a few lines. | Same post. |
| When delegating, give each subagent an objective, an output format, guidance on tools and sources, and clear task boundaries. Here: each agent file has those four parts, and the loop gives a fixed delegation message. | Anthropic Engineering, post on the multi-agent research system, 2025-06-13. https://www.anthropic.com/engineering/multi-agent-research-system |
| Subagents write their output to files and pass back a reference, to avoid the "game of telephone". Here: every subagent writes its report to the project folder. | Same post. |
| Multi-agent systems use many more tokens (about 15 times a chat, by the authors' estimate). They pay off for valuable tasks. Here: said plainly in the README's limits. | Same post. |
| Judge the end state, not the path, and use an LLM judge with a rubric on small sets first. Here: eval graders read `state.json` and produced files, and the judge rubrics are short PASS and FAIL conditions. | Same post. |

## Claude Code docs

Index read: https://code.claude.com/docs/llms.txt (the `.md` version of each page below).

| Rule this plugin follows | Where it comes from |
|---|---|
| A plugin is a folder with `.claude-plugin/plugin.json`. Only the manifest goes in `.claude-plugin/`. `skills/`, `agents/` and `hooks/hooks.json` sit at the plugin root. `name` is the only required manifest field. | https://code.claude.com/docs/en/plugins/create.md and https://code.claude.com/docs/en/plugins/manifest-reference.md |
| Commands are the older format; write new ones as skills. A skill at `skills/<id>/SKILL.md` is run as `/<plugin>:<id>`. So every stage is one skill and one command with the same name, and there is no `commands/` folder. | https://code.claude.com/docs/en/plugins/components.md |
| Plugin instructions belong in skills. A `CLAUDE.md` at the plugin root is not loaded. So the shared loop is a skill (`stage-loop`, `user-invocable: false`), not a loose file. | Same page; https://code.claude.com/docs/en/skills.md |
| Skill frontmatter fields used: `name`, `description`, `argument-hint`, `allowed-tools`, `user-invocable`. `allowed-tools` pre-approves tools for the turn; it does not restrict. `${CLAUDE_PLUGIN_ROOT}` and `${CLAUDE_SKILL_DIR}` are substituted in skill content and in Bash rules in `allowed-tools`. | https://code.claude.com/docs/en/skills.md ("Frontmatter reference", "Available string substitutions", "Pre-approve tools for a skill") |
| Keep skill bodies concise: a loaded skill stays in context. Put long reference material in supporting files. | Same page ("Configure skills", "Add supporting files") |
| `$` followed by a digit in a skill body is an argument placeholder. Skill files here write money as `USD 5,000`. | Same page ("Available string substitutions") |
| Subagent files: `name` and `description` are required. Plugin agents support `tools`, `model`, `maxTurns`, `color` and a few more; `hooks`, `mcpServers` and `permissionMode` are ignored for plugin agents. A plugin agent is addressed as `<plugin>:<name>`. | https://code.claude.com/docs/en/sub-agents.md and https://code.claude.com/docs/en/plugins/components.md ("Agents") |
| `tools` is an allowlist. Subagents never get `AskUserQuestion`, so only the main conversation talks to the founder. Subagents start in the background by default; the loop tells the orchestrator to wait for each result. | https://code.claude.com/docs/en/sub-agents.md ("Available tools", "Run subagents in foreground or background") |
| Hooks: plugin hooks live in `hooks/hooks.json` under a top-level `hooks` key, fire in every session that loads the plugin, and should be narrowed with `matcher` and `if`. A `PostToolUse` hook that exits 2 shows its stderr to Claude after the tool has run; it cannot block. Use two handlers to cover `Write(...)` and `Edit(...)` patterns. | https://code.claude.com/docs/en/plugins/components.md ("Hooks"), https://code.claude.com/docs/en/hooks.md, https://code.claude.com/docs/en/hooks-guide.md |
| Use a hook for a rule that must hold every time; use a skill for instructions. | https://code.claude.com/docs/en/plugins/components.md |
| To publish from the plugin's own repository, add `.claude-plugin/marketplace.json` beside `plugin.json` with one entry whose `source` is `"./"` and whose `name` equals the plugin's name. Users run `claude plugin marketplace add <owner>/<repo>` then `claude plugin install <plugin>@<marketplace>`. | https://code.claude.com/docs/en/plugins/publish.md and https://code.claude.com/docs/en/plugins/create-marketplace.md |
| Load a plugin for one session with `claude --plugin-dir <path>`. Check files with `claude plugin validate <path>`. | https://code.claude.com/docs/en/plugins/create.md |
| Headless runs use `claude -p`. Tools are pre-approved with `--allowedTools`; a call that needs approval and has none is denied. `AskUserQuestion` is not available when nobody can answer. So the plugin has a file mode. | https://code.claude.com/docs/en/headless.md |
| Evals: one folder per case under `evals/`, with `prompt.md` (frontmatter plus the prompt) and `graders/*.md`. Grader types: `regex`, `tool_used`, `tool_order`, `file_exists`, `llm`, `baseline`. There are no custom-code graders. Runs start in an empty workspace with only the plugin loaded; `Bash`, `Write`, `Edit`, `WebFetch` and `WebSearch` must be granted with `--allow-tools`. Prefer cheap, stable graders on files and tool calls, and keep `llm` graders for short outputs. | https://code.claude.com/docs/en/plugin-evals.md |

## What was checked on this machine

- `claude --version`: 2.1.251.
- `claude plugin --help`, `claude plugin validate --help`, `claude plugin eval --help`: all three exist in this version. `claude plugin eval` here accepts `--case`, `--runs`, `--ablation`, `--allow-tools`, `--threshold`, `--model`, `--judge-model`, `--max-cost-usd`, `--json`, `--no-publish`, `--scaffold`, `--keep-temp`. The docs also describe `--trust-plugin`, `--concurrency` and `--disallow-tools`, and say the command needs 2.1.269 or later; those three flags are not in this version's help, so the commands in this repo do not use them.
- In this version, `claude plugin validate .` on a folder that has both manifests checks only the marketplace file (the docs say the combined check needs 2.1.289). So the plugin is validated with four commands: `.`, `.claude-plugin/plugin.json`, `./skills` and `./agents`.
- Installed examples read under `~/.claude/plugins/marketplaces/claude-plugins-official/`: `feature-dev` (manifest, `agents/*.md` with `name`, `description`, `tools`, `model`, `color`) and several `hooks/hooks.json` files (the `${CLAUDE_PLUGIN_ROOT}` quoting and the `if` field).

## Choices made where the guidance leaves room

- **One loop skill, not nine copies.** The loop lives in `skills/stage-loop/SKILL.md` and each stage skill holds only its parameters. One place to fix a loop bug.
- **Web-reading subagents have no shell.** The scout, researchers, devil's advocate and fact-checker read untrusted pages, so they get `WebSearch`, `WebFetch`, `Read`, `Glob`, `Grep` and `Write` and nothing that can run a command. They write new sources to a pending file; the orchestrator moves them into the ledger with `state.py merge-sources`.
- **The critic has no web tools.** It scores only what is on the page, which keeps its job separate from the fact-checker's.
- **No model is pinned in agent files.** Subagents use the session's model. Putting cheaper models on the scout or the fact-checker is a possible saving that has not been measured, so it is not claimed.
- **One hook only.** It validates `state.json` and `sources.json` after a direct `Write` or `Edit`. Everything else is enforced inside `state.py`, which is easier to test.
