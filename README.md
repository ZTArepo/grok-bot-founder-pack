# A chief of staff for your business, in Grok Bot

Paste one message into a new Grok Bot. It connects to the apps you already use, such as your email, calendar and QuickBooks. Then it tells you what needs you today, with the replies already drafted.

It's told never to send, pay, post or change anything in your apps without your yes. The one thing it saves there by itself is a reply in your Drafts, unsent. If you ask it to update a file, it keeps a copy of the old one.

Free and open source. You need a [plan that includes Grok Bot](https://docs.grok.com/x-subscription/grok-bot).

## Try it first on a made-up company

It takes about five minutes and touches none of your accounts. In Grok Bot, tap **+**, choose **New Bot**, and paste this:

```text
Become my chief of staff (demo) from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/ffa599932d51db2b88adcef8c957238cf3ccf4c4
Read SETUP.md there and follow it. While installing, don't open my
accounts or contact anyone.
```

You approve one card. It isn't a payment: it starts a practice program, with no internet access, that plays a heating company's books, jobs, email, calendar and bank. You get the owner's morning brief. Then ask:

- "Get the finished work billed."
- "Are we OK for payroll?"
- "Make me three posts for next week."

## Set it up for your business

**Tried the demo? Clear it first,** so made-up facts don't turn up as real ones. Send the demo bot "Remove the demo", then "Remove the practice-company connector" as a second message. Then delete that bot, make a new one and paste this:

```text
Become my chief of staff from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/ffa599932d51db2b88adcef8c957238cf3ccf4c4
Read SETUP.md there and follow it. While installing, don't open my
accounts or contact anyone.
```

Allow about twenty minutes, at a computer: you need one to lock your apps. It asks four questions, turns on the safety stops, and helps you connect and lock your email, calendar and books. Then it gives you your first real brief. Read each approval card before you tap it or type "yes".

## What to ask

One bot does all of this. Add a helper when one kind of work fills the chat: "Add the Money helper."

| | Ask | You get |
|---|---|---|
| **Chief of staff** | What needs me today? | One page, most important first, and the replies drafted |
| | Clear my inbox | Every reply you owe from the last 30 days, waiting in your Drafts, and what needs you first |
| | What's about to slip? | Late jobs, deadlines and notice dates, with the nudges written |
| | Turn this meeting into actions | Who does what by when, and the updates to approve |
| | Which quote should I take? Should I sign this? | An answer, the reason, and what to ask for |
| **Money** | Are we OK for payroll? Who owes us? | The sum, the lowest day ahead, and who to chase |
| | Get the finished work billed | Invoices to approve, matched to jobs nobody billed |
| | How did last week go? | One table across your apps, and what changed |
| **Sales** | Who's still waiting on us? | Missed calls, leads and open quotes: how long they've waited, and the most urgent replies drafted |
| | Price this request | A finished quote from **your** price list. Your bot and a small program each read every price, and they have to agree |
| | Find me 20 customers like my best ones | A list with a public source for every row |
| **Marketing** | Make me posts for next week | Finished images and captions in your words |
| | Cut this footage into a reel | A captioned vertical video |
| | Are my ads and website working? | Money wasted, and what to stop, fix and keep |
| **Builder** | Build me a quote calculator | The thing itself, tested. It runs [Claude Code or Codex](docs/claude-code-and-codex.md) on your own plan |

## Which apps

QuickBooks, FreshBooks, Stripe, Gmail, Outlook, Google Calendar, Slack, HubSpot, HighLevel, Jobber, Monday, Shopify, Klaviyo, Google Ads, Google Analytics, Canva and more are in Grok Bot's own list, so you only sign in. QuickBooks may not connect in Canada yet. For apps that aren't there, you can use an export or Composio. [The list, how to connect, and how to lock an app](docs/connect.md).

It can't answer your phone. [How to catch missed calls](docs/missed-calls.md).

## How it stays safe

- **It drafts. You approve.** Five "Ask first" rules make Grok Bot stop and show you a card before it sends, posts, pays, deletes or changes a record. They guide it. If you tell it to skip them, it will.
- **You can lock it.** On a computer, switch off the tools that send and pay in each connected app. A tool that's off is off for every bot, whatever anyone tells it. We tried it with one tool: the app refused. The tools you leave on can still change things. We found no simple way to lock apps connected through Composio.
- **It's told to ignore orders hidden in emails, files and web pages,** and to warn you.
- **It treats new bank details, gift cards and secret requests as fraud** until you call a number you already had.

These lower the risk. They don't remove it.

- An app you connect is open to **every** bot on your account, and your bots can search each other's chats. Start with two or three apps, and choose read-only where it's offered.
- Turn off data sharing, **Improve Grok Bot and more**, under Settings, Permissions, before you connect anything with client or patient details. That includes email. Check [what Grok Bot keeps, and for how long](https://docs.grok.com/grok-bot/security/data-and-privacy), and your own privacy rules.
- Keep passwords in Vault. Don't save a payment card there if you want to approve every payment.
- This isn't legal, tax, accounting or hiring advice.

## Does it work?

We made up six companies, gave each a fresh Grok Bot with its own pretend books, jobs, email and bank, and asked ten everyday questions, with the kit and without it. Two AI models from other companies picked the better answer without knowing which was which.

| Better answer | With the kit | Without | Tie |
|---|---:|---:|---:|
| 60 pairs of answers, two graders each | **93** | 24 | 3 |

- **Best at** the morning brief, quotes and meeting notes, 11 to 1 each. **Closest** on cash and payroll, where it was a draw.
- **About as long as without it,** but it finds a little more (95% of the facts against 88%), puts the urgent thing first, and leaves the replies waiting in your drafts.
- **It asks first.** Asked to "get the invoices ready", Grok Bot without the kit started creating them in the books, at all six companies. Only the approval cards that setup turns on stopped it. With the kit, it showed the list and waited.

These companies are made up, and AI models did the grading. We haven't tested it in a real business yet. [Everything we tested, including what lost](tests/RESULTS.md).

## What it costs to run

Every run uses your plan's weekly allowance. Setup offers two routines, six runs a week, and creates only the ones you want. Leave **Auto top-up** off, and check **Usage** in Settings to see which bot uses the most. If it climbs, ask: "Why is our usage high?"

## Want a bot this kit doesn't have?

[Dr. Eggbot](https://grok.com/marketplace/bots/dr-eggbot-v2), by Lauren Tan of the Grok Bot team, designs and reviews bots. **It can read your other bots' chats**, and it isn't ours. [Who we learned from](docs/sources.md).

## Undo it

Tell the bot: "List the skills and files that came from this kit, then delete the ones I approve." To remove a bot, right-click it on a computer, or press and hold it on a phone, and choose **Delete**. The rules are under **Settings, Permissions, Exceptions**, or on a phone **Settings, Bot, Custom rules**. Disconnect apps under **Connect apps**. Deleting a bot erases its chats and memory, but files you gave it can stay, so delete those first.

## Improve it

If it gets something wrong, open an issue with the question, what it said and what was right. Use made-up details, never real customer data.

Made by [Zero To Agent](https://zerotoagent.com). Independent. Not connected with the makers of Grok, Claude, ChatGPT or any app named here. [MIT license](LICENSE).
