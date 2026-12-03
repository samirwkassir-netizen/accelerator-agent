# Customer-service chatbot options: dated snapshot

**Last checked: 2026-12-01.** Fallback only. Features, menus and prices here will drift. The scout checks each option's official page again at run time and replaces anything that has changed. Ids point to `sources.json` in this folder.

Offer the founder two or three options, from least effort to most. Start with what they already use to talk to customers. A founder who gets ten messages a day does not need an AI. Saved replies are enough.

## Option 1: the WhatsApp Business app's own tools (no AI)

The app is "available for free on the Google Play Store and Apple App Store". [C7, read 2026-12-01]

All three tools live in the **Tools** tab.

**Greeting message** [C2, read 2026-12-01]

1. **Tools**, then **Greeting message**.
2. Turn on **Send greeting message**.
3. Tap the message to edit it, then **OK**.
4. Tap **Recipients** and choose who gets it.
5. **Save**.

It goes to people who message for the first time, or again after 14 days of no activity in their chat.

**Away message** [C1, read 2026-12-01]

1. **Tools**, then **Away message**.
2. Turn on **Send away message**.
3. Tap the message to edit it, then **OK**.
4. Tap **Schedule**: **Always send**, **Custom schedule**, or **Outside of business hours**. The last one shows only if business hours are set in the business profile.
5. Tap **Recipients** and choose who gets it.
6. **Save**.

The phone must be online for greeting and away messages to send.

**Quick replies** [C3, read 2026-12-01]

1. **Tools**, then **Quick replies**, then the plus icon.
2. Tap **Message** and write the answer.
3. Tap **Shortcut** and give it a short name.
4. **Save**.

To use one, type `/` in a chat and pick it. You can edit it before sending. The app stores up to 50.

**What this option cannot do:** it does not read the question. The founder still picks the reply. It is fast, free, and nothing is ever sent that the founder did not choose.

## Option 2: Meta Business Agent inside the WhatsApp Business app (AI, if the founder has it)

- An AI from Meta that answers customers in WhatsApp chats about hours, location, services, prices and payment, using what the business teaches it. [C5, read 2026-12-01]
- **Not everyone has it.** WhatsApp says it "is currently only available in limited countries to select businesses". If **AI agent** is not in the **Tools** tab, it is not open to that business yet. [C4, read 2026-12-01] The founder checks their own app. Do not promise it.
- Set-up: **Tools**, **AI agent**, **Continue**, **Accept**, confirm, choose whether it may learn from past chats, pick a catalog, add documents or a website, **Done**. [C4]
- Teaching it: **Tools**, **Your AI agent**, then **Share business information**, and under **Knowledge** add **Example responses** and **Files and links**. [C6, read 2026-12-01] The kit's `knowledge.md` and `test-conversations.md` are written to be pasted there.
- Hand-off: the founder gets a notification when the agent decides a customer needs them. If the founder answers a chat by hand, the AI stops replying in that chat until it is unmuted. [C5]
- Customers are told the first time that they are chatting with a business that uses AI. [C5]
- Cost: "free to use each month up to an included allowance", with more through a paid Meta One plan. The size of the allowance and the plan prices are not on the pages read. [C8, read 2026-12-01] Do not quote a number. Tell the founder to read it in the app before turning the agent on.
- Trade-off: greeting messages are switched off while the agent is connected. [C2]

## Option 3: Meta Business Suite automations for Instagram and Messenger (no AI)

- In Meta Business Suite: **Inbox**, then **Automations**, then **Instant reply**. Turn it on, pick the channel, write the reply, **Save changes**. [C9, read 2026-12-01]
- Meta's main help page for Inbox automations [C10] served only its title to an automated reader on 2026-12-01, so the full list of automations (away message, answers to common questions, keyword replies) and which of them work on Instagram is **not confirmed here**. The scout must read it again, or the founder opens **Inbox**, **Automations** and reads the list on their own screen. Write the steps only for automations that were confirmed.

## Option 4: a no-code builder with an AI that reads the question

Use this when messages are too many for saved replies and Option 2 is not open to the founder. The kit's `system-prompt.md` and `knowledge.md` are written for this kind of tool.

| Tool | Free plan | First paid plan | Channels | Source |
|---|---|---|---|---|
| **Tidio** | 50 human conversations and 100 Flows visitors a month. 50 AI ("Lyro") conversations once, which do not renew. | Starter, USD 33 a month | Website chat, email, Messenger, Instagram, WhatsApp | [C11, page modified 2026-11-17] |
| **Chatbase** | None listed | Hobby, USD 40 a month on monthly billing, 700 message credits. The yearly prices on the page did not agree with each other on this date, so none is quoted. | WhatsApp, Instagram, Messenger listed on every plan | [C12, read 2026-12-01] |
| **Manychat** | Not confirmed | Not confirmed | Not confirmed | [C14]: the pricing page refused an automated reader on 2026-12-01. Check it by hand before suggesting it. |

None of these pages say which countries they accept sign-ups or payment from. For the founder's country, write "not stated on their site, try the sign-up page" unless the scout finds an official statement.

## Rules for whichever option is used

1. The bot answers only from `knowledge.md`. If the answer is not there, it hands over.
2. It never states a price, a date or a result that is not written in `knowledge.md`.
3. It never says it is a person.
4. It hands over to the founder for: complaints, refunds, custom quotes, anything legal or medical, anyone who is upset, and anything it is unsure about.
5. The founder runs all ten test conversations before switching it on, and again after every change to prices or services.
