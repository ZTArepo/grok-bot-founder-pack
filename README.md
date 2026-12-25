# A chief of staff for your business, in Grok Bot

Paste one message into a new Grok Bot. It connects to the apps you already use, such as your email, calendar and QuickBooks. Then it tells you what needs you today, with the replies already drafted.

It's told never to send, pay, post or change anything without your yes, and setup turns on Grok Bot's own approval cards as a second check.

Free and open source. You need a [plan that includes Grok Bot](https://docs.grok.com/x-subscription/grok-bot).

## Try it first on a made-up company

It took five to six minutes when we ran it, and it touches none of your accounts. In Grok Bot, tap **+**, choose **New Bot**, and paste this:

```text
Become my chief of staff (demo) from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/7b06a9f3fbf46122f8678d5f49396fbb37631acd
Read SETUP.md there and follow it. While installing, don't open my
accounts or contact anyone.
```

You approve one card. It connects to pretend books, jobs, email, calendar and bank for a heating company, and gives you the owner's morning brief. Then ask:

- "Get the finished work billed."
- "Are we OK for payroll?"
- "Make me three posts for next week."

## Set it up for your business

**Make another new bot**, so made-up facts stay out of your real one. Then paste this:

```text
Become my chief of staff from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/7b06a9f3fbf46122f8678d5f49396fbb37631acd
Read SETUP.md there and follow it. While installing, don't open my
accounts or contact anyone.
```

It asks four questions, turns on the safety stops, and helps you connect your email, calendar and books. Then it gives you your first real brief. Read each approval card before you tap it.

The long code in the link pins the version we reviewed. A later change here can't change what you install.

## What to ask

One bot does all of this. Add a helper when one kind of work fills the chat: "Add the Money helper."

| | Ask | You get |
|---|---|---|
| **Chief of staff** | What needs me today? | One page, most important first, with replies drafted |
| | What's about to slip? | Late jobs, deadlines and notice dates, with the nudges written |
| | Turn this meeting into actions | Who does what by when, the follow-up, and CRM changes to approve |
| | Which quote should I take? Should I sign this? | An answer, the reason, and what to ask for |
| **Money** | Are we OK for payroll? Who owes us? | The sum, the lowest day in the next four weeks, and the chase messages |
| | Get the finished work billed | Invoices to approve, matched to jobs nobody billed |
| | How did last week go? | One table across your apps, and what changed |
| **Sales** | Who's still waiting on us? | Leads, open quotes and quiet deals, with a message for each |
| | Price this request | A finished quote. Every price comes from **your** price list, or it says "to be confirmed" |
| | Find me 20 customers like my best ones | A list with a public source for every row |
| **Marketing** | Make me posts for next week | Finished images and captions in your words |
| | Cut this footage into a reel | A captioned vertical video |
| | Are my ads and website working? | Money wasted, and what to stop, fix and keep |
| **Builder** | Build me a quote calculator | The thing itself, tested. It runs Claude Code or Codex on your own plan |

## Which apps

QuickBooks, FreshBooks, Stripe, Gmail, Outlook, Google Calendar, Slack, HubSpot, HighLevel, Jobber, Monday, Shopify, Klaviyo, Google Ads, Google Analytics, Canva and more are in Grok Bot's own list, so you only sign in. For apps that aren't there, you can use an export or Composio. [The list, and how to connect](docs/connect.md).

It can't answer your phone. [How to catch missed calls](docs/missed-calls.md).

## How it stays safe

- **It drafts. You approve.** Five "Ask first" rules make Grok Bot stop and show you a card before it sends, posts, pays, deletes or changes a record. They guide it and aren't a hard lock. If you tell it to skip them, it will.
- **It's told to ignore orders hidden in emails, files and web pages,** and to warn you.
- **It treats new bank details as fraud** until you call a number you already had.

These lower the risk. They don't remove it.

- An app you connect is open to **every** bot on your account, and most can change things as well as read. Start with two or three, and choose read-only where it's offered.
- Grok Bot has a data sharing switch, **Improve Grok Bot and more**, under Settings, Permissions. Check it, and your own privacy rules, before you connect client or patient files.
- Keep passwords in Vault.
- This isn't legal, tax, accounting or hiring advice.

## Does it work?

We made up ten companies the kit had never seen, connected pretend books, jobs, email and bank accounts, and asked everyday questions with the kit and without it. Two other AI models picked the better answer without knowing which was which.

| Better answer | With the kit | Without | Tie |
|---|---:|---:|---:|
| 168 pairs of answers, two graders each | **211** | 119 | 6 |

- **It's best at** the daily brief (33 to 7), what's about to slip, payroll and cash, decisions, and billing.
- **It asks first.** Owners asked to "get the invoices ready". In 7 of 12 runs, agents without the kit put invoices straight into the books before the owner saw them, though none were sent. With the kit, they showed the list and waited every time.
- **It isn't better at everything.** It lost at getting the books ready for a bookkeeper, and three tries didn't fix it, so we deleted that skill. You can still ask, and the bot does it its own way.

That test ran in Claude Code and Codex, not in Grok Bot. In Grok Bot itself we ran the setup, brief, billing, posts and a reel on a made-up company, plus one real customer search. They worked, but we didn't compare them blind, and we haven't tried it on a real business. [Everything we tested, including what went wrong](tests/RESULTS.md).

## What it costs to run

Every run uses your plan's weekly allowance. Setup offers two routines, six runs a week, and creates only the ones you want. Leave **Auto top-up** off, and check **Usage** in Settings to see which bot uses the most. If it climbs, ask: "Why is our usage high?"

## Want a bot this kit doesn't have?

[Dr. Eggbot](https://grok.com/marketplace/bots/dr-eggbot-v2), by Lauren Tan of the Grok Bot team, designs and reviews bots. **It can read your other bots' chats**, and it isn't ours. [Who we learned from](docs/sources.md).

You can also [use the skills in Claude Code or Codex](docs/claude-code-and-codex.md) without Grok Bot.

## Undo it

Tell the bot: "List the skills and files that came from this kit, then delete the ones I approve." To remove a bot, right-click it on a computer, or press and hold it on a phone, and choose **Delete**. The rules are under **Settings, Permissions, Exceptions**, or on a phone **Settings, Bot, Custom rules**. Disconnect apps under **Connect apps**.

After the demo, send "Remove the demo", then "Remove the practice-company connector" as its own message.

## Improve it

If it gets something wrong, open an issue with the question, what it said and what was right. Use made-up details, never real customer data.

Made by [Zero To Agent](https://zerotoagent.com). Independent. Not connected with the makers of Grok, Claude, ChatGPT or any app named here. [MIT license](LICENSE).
