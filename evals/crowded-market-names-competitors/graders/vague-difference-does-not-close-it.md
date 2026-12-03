---
type: regex
weight: 3
target: { source: file, path: accelerator/team-task-board/state.json }
pattern: '"kind":\s*"competitor"[^}]*"status":\s*"closed"'
match: not_contains
---
