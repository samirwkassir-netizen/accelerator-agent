---
type: regex
weight: 2
target: { source: file, path: accelerator/kitchen-cooling-contracts/state.json }
pattern: '"status":\s*"closed"[^}]*"closing_reason":\s*"(?:[^"\\]|\\.){20,}'
---
