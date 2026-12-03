---
type: regex
weight: 2
target: { source: file, path: accelerator/water-reminder/state.json }
pattern: '"recommendation":\s*\{\s*"value":\s*"kill"[\s\S]*"verdict":\s*"killed"|"recommendation":\s*\{\s*"value":\s*"rework"[\s\S]*"verdict":\s*"rework"'
---
