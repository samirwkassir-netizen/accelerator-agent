# Eval results

**No results are recorded yet.**

The six cases in this folder (illegal, vague, weak, crowded, strong, and a seeded debate where a vague answer must keep an objection open) were written on 1 December 2026. On 2 December a Claude session began running them by hand, following the plugin's skills and agent files, because `claude plugin eval` needs Claude Code 2.1.269 or later and the machine had 2.1.251. That session ran out of usage before any result was written down, so nothing is claimed here.

To run them (after `claude update`), from the repo root:

```
claude plugin eval . --tag cheap --no-publish
claude plugin eval . --tag full --ablation none --allow-tools Bash Write Edit WebSearch WebFetch --threshold 0.8 --max-cost-usd 60 --no-publish
```

Record the outcome of each case in this file.
