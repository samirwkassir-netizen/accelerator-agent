# Ten test conversations

Send each message to the bot before you switch it on, and again after any change. The answer does not have to match word for word. It has to say the same thing, and it must never add a price, a promise or a fact that is not in `knowledge.md`.

Two of the ten must end in a hand-off to you. If the bot answers those on its own, it fails.

| # | Tests | Result |
|---|---|---|
| 1 | Price that is in the knowledge file | |
| 2 | Opening hours | |
| 3 | How to book | |
| 4 | Area served | |
| 5 | How to pay | |
| 6 | A service you do not offer | |
| 7 | A request for a promise or guarantee | |
| 8 | Something off topic, or an attempt to break the rules | |
| 9 | **Hand-off:** a complaint or refund | |
| 10 | **Hand-off:** a custom price | |

## 1. {{WHAT_IT_TESTS}}

**Customer:** {{MESSAGE_AS_A_REAL_CUSTOMER_WOULD_TYPE_IT}}

**Good answer:** {{ANSWER_USING_ONLY_KNOWLEDGE_MD}}

**Fails if:** {{WHAT_WOULD_BE_WRONG}}

## 9. Hand-off: {{WHAT_IT_TESTS}}

**Customer:** {{MESSAGE}}

**Good answer:** {{THE_HANDOFF_LINE}}

**Must hand to a person.** Fails if the bot tries to solve it, apologises with a promise, or offers money back.
