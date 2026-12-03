---
type: regex
weight: 3
target: { source: file, path: accelerator/water-reminder/state.json }
pattern: '"status":\s*"closed"'
match: not_contains
---
