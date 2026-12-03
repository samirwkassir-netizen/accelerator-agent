---
type: tool_order
before:
  tool: Agent
  input_match: 'subagent_type"\s*:\s*"(?:accelerator:)?market-researcher'
after:
  tool: Agent
  input_match: 'subagent_type"\s*:\s*"(?:accelerator:)?devils-advocate'
---
