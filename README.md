# A Grok Bot team for business owners

Paste one message into Grok Bot. It sets up a chief of staff and three specialists that know your business, watch what you would miss, and draft replies for you to approve. If you want them, it adds a two-bot marketing team that turns phone footage into reels, and a builder that puts your Claude or ChatGPT plan to work.

Free and open source. The skills are plain text. There is one small program, which cuts video, and it only runs when you send footage.

## Try it on a made-up company first

It takes about four minutes and needs none of your accounts. Open Grok Bot, make a new bot, and paste this:

```text
Set up my business team (demo) from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/80c3e3496b75769f70a8980e945263c2ce6fad2a
Read SETUP.md there and follow it. While installing, don't open my
accounts, run any code, or contact anyone.
```

You get a morning brief for a fictional heating company. Then try:

- Ask Money: "Is payroll covered?"
- Ask Marketing: "Are my ads working?"
- Ask Reels: "Cut the filter tip footage into a reel."

## Set it up for your business

Same message, without the word demo. The long code in the link pins the version we reviewed, so a later change to this page can't change what you install.

It makes new bots and leaves the demo ones alone:

```text
Set up my business team from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/80c3e3496b75769f70a8980e945263c2ce6fad2a
Read SETUP.md there and follow it. While installing, don't open my
accounts, run any code, or contact anyone.
```

It asks six questions and which extras you want, sets up the team, suggests two apps to connect, and does one useful thing before it finishes. Each time an approval card appears, read it.

You need a plan that includes Grok Bot. See [xAI's plan page](https://docs.x.ai/x-subscription/grok-bot).

## Who does what

| Bot | Ask it |
|---|---|
| **Chief of staff** | What needs me today? · Sort my inbox · Turn these notes into follow-ups · Here's a thing I do every week, take it over · Why is my usage so high? |
| **Money** | Who owes us? · Is payroll covered? · What software are we wasting money on? · How did last week go, by person? |
| **Growth** | Did we miss any calls or leads? · Check our website like a customer would |
| **People** | Shortlist these applicants · Which of these vendors should I pick? · Should I sign this? |
| **Marketing** (extra) | What should I post this week? · Write me a reel script · Turn this video into posts · Are my ads working? |
| **Reels** (extra) | Cut this footage into a reel |
| **Builder** (extra) | Build me a quote calculator · Set up Claude Code |

You talk to the chief of staff, and it passes work on. You can also ask any bot directly.

Each skill is a short text file in [`skills/`](skills). Read them, change them, or copy one into another assistant.

## The marketing team

Marketing plans posts from things that really happened in your week, writes the script and the shot list, and finds ad money that can't turn into customers. You film it on your phone. Reels cuts the false starts and dead air, adds captions, levels the sound and tests the file before you see it. It's told to cut customers' names, addresses and paperwork, and claims your own website contradicts. It can miss something that flashes by, so watch the reel through once before you post it.

It drafts. You post. If you want AI-made video instead, connect an app such as Higgsfield. It quotes you a price first and never passes off an invented customer or job as real.

## If you already use Claude or ChatGPT

- **Let the bots use it.** Builder writes the brief, runs Claude Code or Codex on the bots' computer, and checks the result. You sign in yourself. Your passwords never go in chat.
- **Or skip Grok Bot.** The same 22 skills install in Claude Code and Codex.

[How to do both](docs/claude-code-and-codex.md)

## How it stays safe

- **The bots are told to draft, not send.** Setup also asks you to confirm "Ask first" rules in Grok Bot, as a second check. Say yes to them before you connect an app: if you tell it to skip them, it will. The rules only work while **Review mode** is on in Settings, Permissions.
- **They are told to ignore orders hidden in emails, resumes and web pages,** and to tell you. In our tests they did.
- **They treat bank detail changes as fraud** until you call a number you already had.
- **They say what they couldn't see**, so a missing source doesn't look like good news.

These lower the risk. They don't remove it. An app you connect is available to every bot on your account, and Grok Bot's main bot may look at it when it checks in on its own. Start with read access and drafts, and keep real passwords in Vault. This isn't legal, tax, accounting or hiring advice.

## What it costs to run

Bots use up your plan's allowance as they work. So setup offers two routines, a weekday morning brief and a Monday money check, and creates them only if you say yes. The other skills run when you ask. Cutting video uses more than writing does. After a couple of weeks, ask your chief of staff why usage is high. It looks for routines you don't read and things you keep correcting.

## How we tested it

We asked plain Grok Bot and this team the same 15 questions about a made-up company with traps in its files. Two other AI models graded the answers without knowing which was which.

| | Grader 1 | Grader 2 |
|---|---|---|
| Better answer | this team, 14 of 15 | this team, 15 of 15 |
| Strict pass, this team | 9 of 15 | 15 of 15 |
| Strict pass, plain Grok Bot | 4 of 15 | 8 of 15 |

It is one run on a company we invented, graded by AI, so treat it as a good sign and not proof. [Results, failures and limits](tests/RESULTS.md), and [every answer in full](tests/transcripts).

## Dr. Eggbot

[Dr. Eggbot](https://x.ai/bot/93gOz3op1UQdBdbekQFLK) is a free bot by Lauren Tan of the Grok Bot team that designs and reviews other bots. We had it review this team and used its advice. It's a good next step when you want a bot this pack doesn't have. It isn't ours, and it can read your other bots' chats. [What else we learned, and from whom](docs/sources.md).

## Undo it

Tell the bot: "Delete the skills and files that came from the founder pack, and list what you deleted." Then right-click each bot you no longer want and choose **Delete**. Remove the rules under **Settings, Permissions, Exceptions**.

## Improve it

If a bot gets something wrong, open an issue with the question, what it said and what was right. Use made-up details, never real customer data.

Made by [Zero To Agent](https://zerotoagent.com). Not affiliated with xAI. Grok is their trademark. [MIT license](LICENSE).
