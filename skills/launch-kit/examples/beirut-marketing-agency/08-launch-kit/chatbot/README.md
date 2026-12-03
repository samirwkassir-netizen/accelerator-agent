# Your customer-service bot: set-up guide

*Illustrative sample. The business is made up. The options, menu names, limits and prices are real and were checked on 2026-12-01.*

For Third Floor Left. Menus and prices change, so each step says where it was checked.

You expect fewer than ten messages a day in your first months *(your own estimate)*, and most will ask the same five things: the price, what is included, how to start, where you work, how to pay. The aim is that you stop typing the same answer, not that a robot runs your business.

## Which option is for you

| Option | Cost today | Effort | Good when | Checked |
|---|---|---|---|---|
| A. Saved replies and automatic messages in the WhatsApp Business app | Free. The app is free in both app stores [S31]. | 20 minutes, once | A handful of messages a day. You still press send. | 2026-12-01 |
| B. Meta Business Agent, the AI inside the WhatsApp Business app | Free each month up to an allowance. Meta does not publish the size of the allowance on the pages we read [S32]. | 30 minutes, if you have it | Messages arrive while you are filming and people will not wait. | 2026-12-01 |
| C. Tidio, a separate tool with an AI assistant | Free plan: 50 human conversations a month and 50 AI conversations once. Then from USD 33 a month [S34]. | An afternoon | You also want one inbox for Instagram, Messenger and WhatsApp. | 2026-12-01 |

**Start with A.** At your volume, saved replies answer everything, cost nothing, and nothing is ever sent that you did not choose. Look at B again when you miss messages during shoots.

## Option A: step by step

Do this on the phone that holds your business number, in the WhatsApp Business app.

### 1. A greeting for new people

1. Open the **Tools** tab and tap **Greeting message**.
2. Turn on **Send greeting message**.
3. Tap the message, paste the text below, then tap **OK**.
4. Tap **Recipients** and choose **Everyone not in address book**.
5. Tap **Save**.

> Hello, this is Third Floor Left. Maya and Karim here. We film and post Instagram and TikTok videos for Beirut restaurants. Tell us the name of your place and one of us will reply today (Monday to Saturday).

It is sent to people who message you for the first time, or again after 14 days of silence in their chat.

*Checked against the WhatsApp Help Center page "How to use greeting messages" [S26] on 2026-12-01.*

### 2. An away message for evenings and Sundays

First set your hours in your business profile, or the third choice below will not appear.

1. Open **Tools** and tap **Away message**.
2. Turn on **Send away message**.
3. Tap the message, paste the text below, then tap **OK**.
4. Tap **Schedule** and choose **Outside of business hours**.
5. Tap **Recipients** and choose **Everyone**.
6. Tap **Save**.

> Thanks for your message. We are open Monday to Saturday, 9 am to 6 pm. We will reply when we are back. If it is about a shoot booked for tomorrow, call Karim.

Your phone must be online for greeting and away messages to send.

*Checked against "How to use away messages" [S25] on 2026-12-01.*

### 3. Six saved replies

1. Open **Tools**, tap **Quick replies**, then tap the plus icon.
2. Tap **Message** and paste the answer.
3. Tap **Shortcut** and type the short name.
4. Tap **Save**.

Make these six. The answers are the "good answers" in `test-conversations.md`, numbers 1 to 6.

| Shortcut | Use it when they ask |
|---|---|
| `/price` | How much is it? |
| `/included` | What do I get? |
| `/start` | How do we begin? |
| `/areas` | Do you come to my area? |
| `/pay` | How do I pay? |
| `/hours` | When are you open? |

To use one, type `/` in the chat and pick it. You can edit it before you send. The app stores up to 50.

*Checked against "How to use quick replies" [S27] on 2026-12-01.*

## Option B: Meta Business Agent

**Check first whether you have it.** WhatsApp says this feature "is currently only available in limited countries to select businesses" [S28]. Open **Tools**. If you see **AI agent**, you have it. If you do not, it is not open to you yet and there is nothing to install. We could not confirm whether it is open in Lebanon.

If you have it:

1. **Tools**, then **AI agent**, then **Continue**, then **Accept**, and confirm with your fingerprint or face if asked.
2. Choose whether it may learn from your past chats.
3. Add documents or your website, then tap **Done**. [S28]
4. Teach it: **Tools**, **Your AI agent**, **Share business information**. Paste the contents of `knowledge.md`.
5. Under **Knowledge**, **Example responses**, tap **Add** and paste the ten customer messages and good answers from `test-conversations.md`. [S30]

What to know before you switch it on:

- Customers are told the first time that this business uses AI. [S29]
- You get a notification when the agent decides a customer needs you. If you answer a chat by hand, the AI stops replying there until you unmute it. [S29]
- Greeting messages are switched off while the agent is connected. [S26]
- Read the monthly allowance in the app before you rely on it. The pages we read say there is one but not how big it is. [S32]

*Checked against the WhatsApp Help Center pages [S28] [S29] [S30] on 2026-12-01.*

## Option C: Tidio

Use `system-prompt.md` and `knowledge.md` here. Tidio's own pricing page lists website chat, email, Messenger, Instagram and WhatsApp as channels [S34] (page modified 2026-11-17).

1. Make a free account on Tidio's site.
2. Connect the channels you use. Follow Tidio's own guide for each, since we did not check those steps.
3. Give the AI assistant your knowledge by pasting `knowledge.md`. If it has a box for instructions, paste the block from `system-prompt.md` there. We did not check Tidio's set-up screens, so follow its own guide.
4. Run the ten tests.

The free plan's 50 AI conversations do not renew [S34]. After that you answer by hand or pay. Tidio's page does not say which countries it accepts sign-ups or payments from, so try the sign-up before you plan around it.

## People who message on Instagram

Meta Business Suite can send an automatic first reply: **Inbox**, then **Automations**, then **Instant reply**, turn it on, pick the channel, write the reply, **Save changes** [S33] (read 2026-12-01). The help page we could read shows this for Messenger. Meta's main page on Inbox automations could not be read on 2026-12-01 [S44], so open **Automations** yourself to see what it offers for Instagram today. The simplest route: put your WhatsApp link in your Instagram bio and say "message us on WhatsApp" in every caption, as the calendar already does.

## Before you switch anything on

1. Read `knowledge.md` out loud. Fix anything that is not true today.
2. For Option A, read each saved reply once more against `knowledge.md`.
3. For Options B and C, send all ten messages in `test-conversations.md` from a friend's phone and compare each answer with the good answer.
4. Check that tests 9 and 10 really reach Karim.

## Keep it honest

- Change `knowledge.md` and the saved replies the same day a price, an opening hour or a service changes.
- For Options B and C, read the bot's chats once a week for the first month.
- If it ever makes something up, switch it off, fix the knowledge file, and test again.
