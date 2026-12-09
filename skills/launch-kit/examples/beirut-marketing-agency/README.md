# Sample output: a two-person digital marketing agency in Beirut

**This is a stand-alone illustration for the launch-kit skill only.** Its business ("Third Floor Left") is made up and is not the company in the other skills' samples. For one idea taken through every stage, see the full worked example at [`examples/beirut-marketing-agency/`](../../../../examples/beirut-marketing-agency/) in the repo root.

This folder shows what the launch-kit skill produces for one founder. Read it to see the standard, not to copy it.

## What is made up and what is real

**Made up, to illustrate:** the business ("Third Floor Left"), its Instagram account and the two competitor accounts in `instagram-analysis.md`, the founders' names, the price, the hours, the phone number `96100000000`, the handle, the areas served, and the figures taken from earlier stages (capital plan amounts, hours per week, the positioning). No real business is meant. Any likeness to one is an accident.

**Real, sourced and dated:** everything about Instagram, TikTok, ad minimums and ad policies, hosting, WhatsApp Business, chatbot tools, payment options and tool prices. Each claim cites an id in `sources.json`. Every page there was opened on 2026-12-01, except the AI tool pricing pages (S48 to S53), opened on 2026-12-10. Pages that could not be read are listed as such and are not used as facts.

## The founder this was written for (illustrative state)

```json
{
  "founder": {
    "country": "Lebanon",
    "capital_usd": 5000,
    "hours_per_week": 50,
    "team": "two founders, about 25 hours a week each",
    "skills": ["phone filming and editing", "copywriting in English and Arabic"]
  },
  "idea": {
    "one_liner": "We film at a Beirut restaurant one afternoon a month and post short videos for it all month.",
    "type": "service"
  }
}
```

From positioning (illustrative): for owners of Beirut restaurants and cafes with nobody to run their Instagram. Why them: they have food worth filming and no time. How it stands out: two named people, one visit a month, the owner approves every video, no contract.

From the capital plan (illustrative): USD 150 set aside for one ad test, USD 30 a month for tools.

Because the idea type is `service`, the chatbot branch ran and the fulfilment branch did not.

## Files

| File | What it is |
|---|---|
| `08-launch-kit/landing/index.html` | The landing page. One file, no outside requests. |
| `08-launch-kit/landing/PUBLISH.md` | Steps to put it online for free. |
| `08-launch-kit/instagram-analysis.md` | The Instagram study, structure only: the business and competitors are made up and no real account was read. |
| `08-launch-kit/social-plan.md` | The Instagram and TikTok plan. |
| `08-launch-kit/content-calendar.csv` and `.md` | Four weeks, 28 rows. |
| `08-launch-kit/content-tools.md` | AI image and video tools for the posts, with today's prices and the sums for three setups. |
| `08-launch-kit/tools.md` | The tools shortlist. |
| `08-launch-kit/higgsfield-prompts.md` | Shot list and prompts. Higgsfield was not used. |
| `08-launch-kit/chatbot/` | Set-up guide, knowledge file, system prompt, ten test conversations. |
| `08-launch-kit/check-report.txt` | What the stage's check script printed on its last run. |
| `sources.json` | The ledger for this sample. |
| `screenshots/` | The landing page at 1440 px and 390 px wide. In a real run these are saved in `08-launch-kit/landing/shots/`. |

## Checks this sample passes

```
python3 scripts/check_kit.py check examples/beirut-marketing-agency/08-launch-kit --type service --hours-per-week 50 --sources examples/beirut-marketing-agency/sources.json
```

Run from the skill folder. It reports no errors. The calendar needs 5 h 45 min a week, which is under 30% of the 50 hours the founders have.

## What a real founder would still have to do

- Replace the placeholder phone number and handle.
- Add a real photo of themselves to the photo slot on the page, or delete that section.
- Confirm every line of `chatbot/knowledge.md`.
- Check the items listed under "What we could not find" in the social plan.
