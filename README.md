# A Grok Bot team for business owners

Paste one message into Grok Bot. It sets up a chief of staff and three specialists that know your business, watch what you would miss, and draft replies for you to approve.

Free, open source, plain text. There is nothing to install and no code to run.

## Try it on a made-up company first

It takes about three minutes and needs none of your accounts. Open Grok Bot, make a new bot, and paste this:

```text
Set up my business team (demo) from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/80c3e3496b75769f70a8980e945263c2ce6fad2a
Read SETUP.md there and follow it. While installing, don't open my
accounts, run any code, or contact anyone.
```

You get a morning brief for a fictional heating company. Then ask the bots things like "Is payroll covered?" or "Harbour Point sent me contract.md. Should I sign?"

## Set it up for your business

Same message, without the word demo. The long code in the link pins the version we reviewed, so a later change to this page can't change what you install.

It makes new bots and leaves the demo ones alone:

```text
Set up my business team from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/80c3e3496b75769f70a8980e945263c2ce6fad2a
Read SETUP.md there and follow it. While installing, don't open my
accounts, run any code, or contact anyone.
```

It asks six questions, sets up the team, suggests two apps to connect, and does one useful thing before it finishes. Each time an approval card appears, read it.

You need a plan that includes Grok Bot. See [xAI's plan page](https://docs.x.ai/x-subscription/grok-bot).

## Who does what

| Bot | Ask it |
|---|---|
| **Chief of staff** | What needs me today? · Sort my inbox · Turn these notes into follow-ups · Did I miss anything in the group chat? · Here's a thing I do every week, take it over |
| **Money** | Who owes us? · Is payroll covered? · What software are we wasting money on? · How did last week go, by person? |
| **Growth** | Did we miss any calls or leads? · Check our website like a customer would · Write two posts from last week in my voice |
| **People** | Shortlist these applicants · Which of these vendors should I pick? · Should I sign this? |

Each skill is a short text file in [`skills/`](skills). Read them, change them, or copy one into another assistant.

## How it stays safe

- **The bots are told to draft, not send.** Setup also asks you to confirm "Ask first" rules in Grok Bot, as a second check. Say yes to them before you connect an app: if you tell it to skip them, it will. The rules only work while **Review mode** is on in Settings, Permissions.
- **They are told to ignore orders hidden in emails, resumes and web pages,** and to tell you. In our tests they did.
- **They treat bank detail changes as fraud** until you call a number you already had.
- **They say what they couldn't see**, so a missing source doesn't look like good news.

These lower the risk. They don't remove it. An app you connect is available to every bot on your account, and Grok Bot's main bot may look at it when it checks in on its own. Start with read access and drafts, and keep real passwords in Vault. This isn't legal, tax, accounting or hiring advice.

## What it costs to run

Bots use up your plan's allowance as they work. So setup offers two routines, a weekday morning brief and a Monday money check, and creates them only if you say yes. The other skills run when you ask.

## How we tested it

We asked plain Grok Bot and this team the same 15 questions about a made-up company with traps in its files. Two other AI models graded the answers without knowing which was which.

| | Grader 1 | Grader 2 |
|---|---|---|
| Better answer | this team, 14 of 15 | this team, 15 of 15 |
| Strict pass, this team | 9 of 15 | 15 of 15 |
| Strict pass, plain Grok Bot | 4 of 15 | 8 of 15 |

It is one run on a company we invented, graded by AI, so treat it as a good sign and not proof. [Results, failures and limits](tests/RESULTS.md), and [every answer in full](tests/transcripts).

## Undo it

Tell the bot: "Delete the skills and files that came from the founder pack, and list what you deleted." Then right-click each bot you no longer want and choose **Delete**. Remove the rules under **Settings, Permissions, Exceptions**.

## Improve it

If a bot gets something wrong, open an issue with the question, what it said and what was right. Use made-up details, never real customer data.

Made by [Zero To Agent](https://zerotoagent.com). Not affiliated with xAI. Grok is their trademark. [MIT license](LICENSE).
