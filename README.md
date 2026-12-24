# A Grok Bot team for business owners

Paste one message into a new Grok Bot. It becomes your chief of staff, learns your business, and adds a helper for the thing that ruins your week. It finds missed leads, late invoices and today's problems, and drafts the replies. It's told never to send, pay or post without your yes.

Free and open source. You need a [plan that includes Grok Bot](https://docs.grok.com/x-subscription/grok-bot).

## Try it on a made-up company first

It takes about four minutes and touches none of your accounts. In Grok Bot, tap **+**, choose **New Bot**, and paste this:

```text
Set up my business team (demo) from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/8af36f4dbc817085dce9e910afc4383194792ad2
Read SETUP.md there and follow it. While installing, don't open my
accounts, run any code from it, or contact anyone.
```

You get a morning brief for a fictional heating company. Then open one of the new bots in the sidebar and ask:

- **Money:** "Is payroll covered?"
- **Marketing:** "Are my December 1 to 22 ads working?"
- **Reels:** "Cut the filter tip footage into a reel."

## Set it up for your business

**Make another new bot first**, so made-up facts stay out of your real team. Then paste this:

```text
Set up my business team from this exact version:
https://github.com/ZTArepo/grok-bot-founder-pack/tree/8af36f4dbc817085dce9e910afc4383194792ad2
Read SETUP.md there and follow it. While installing, don't open my
accounts, run any code from it, or contact anyone.
```

It asks four questions, starts with the one helper you need most, and does one useful job before it finishes. Say "add Marketing" or "add the whole team" whenever you want more. Read each approval card before you tap it.

The long code in the link pins the version we reviewed. A later change here can't change what you install.

## Who does what

| Bot | Ask it |
|---|---|
| **Chief of staff** | What needs me today? · Who do I owe a reply? · Turn these notes into follow-ups · I do this every week, take it over |
| **Money** | Who owes us? · Is payroll covered? · What are we wasting on software? · How did last week go, by person? |
| **Growth** | Did we miss any calls or leads? · Write my after-hours call script · Check our website like a customer would |
| **People** | Shortlist these applicants · Which of these quotes should I take? · Should I sign this? |
| **Marketing** | What should I post this week? · Write me a reel script · Turn this video into posts · Are my ads working? |
| **Reels** | Cut this footage into a reel |
| **Builder** | Build me a quote calculator · Set up Claude Code |

**Which apps can it use?** The ones Grok Bot connects to. Look under **Connect apps** in the sidebar: Gmail, Outlook, Google Calendar, Drive, Slack, Notion and Stripe are there, with many more. If yours isn't, give it an export or a file.

**Reels:** you film on your phone. It cuts the false starts and dead air, adds captions, levels the sound, and is told to leave out customers' names and paperwork. About one caption word in eight needed fixing in our tests, so read them and watch the reel once before you post.

**Builder:** it writes the brief, runs Claude Code or Codex on the bots' computer, and tests the result. You need Claude Pro or ChatGPT Plus, or higher. You sign in yourself, from a computer or the phone app. Without either plan, it can make a private page in Grok Bot. You can also [use the skills in Claude Code without Grok Bot](docs/claude-code-and-codex.md).

## How it stays safe

- **It drafts. You send.** Setup also has you turn on five "Ask first" rules in Grok Bot, as a second check. In our test, they stopped a bot from deleting its own temporary files until we tapped Allow. If you tell it to skip them, it will.
- **It's told to ignore orders hidden in emails, resumes, web pages and files,** and to warn you.
- **It treats new bank details as fraud** until you call a number you already had.

These lower the risk. They don't remove it.

- An app you connect is open to **every** bot on your account, and your main bot may look at it on its own. Start with one app and read-only access where it's offered.
- Grok Bot has a data sharing switch, **Improve Grok Bot and more**, under Settings, Permissions. Check it before you connect client or patient files, and check your own privacy rules.
- Keep passwords in Vault.
- This isn't legal, tax, accounting or hiring advice.

## Does it give better answers?

A little. We made up four companies the pack had never seen and asked 28 questions, with the pack and without it. Two other AI models picked the better answer without knowing which was which.

| Better answer | With the pack | Without it | Tie |
|---|---:|---:|---:|
| Grok Bot | 27 | 21 | 7 |
| Claude Code | 36 | 19 | 1 |
| Codex | 23 | 32 | 1 |

In Grok Bot, both got every key fact equally often: 44 of 55. Across all three programs, the pack did best at comparing quotes, sorting email, weekly numbers and contracts, and worse at planning posts and cash forecasts.

So don't install it for smarter answers. Install it for a team that's set up in minutes, knows your rules, asks before it acts, and comes with the reel cutter and Builder. [Every question, answer and score](tests/RESULTS.md).

## Usage

Every run uses your plan's allowance. Setup offers one routine and creates it only if you say yes. If usage climbs, ask your chief of staff why.

## Want a bot this pack doesn't have?

[Dr. Eggbot](https://grok.com/marketplace/bots/dr-eggbot-v2), by Lauren Tan of the Grok Bot team, designs and reviews bots. **It can read your other bots' chats**, and it isn't ours. It reviewed this team, and we used its advice. [Who else we learned from](docs/sources.md).

## Undo it

Tell the bot: "List the skills and files that came from the founder pack, then delete the ones I approve." To remove a bot, right-click it on a computer, or press and hold it on a phone, and choose **Delete**. The rules are under **Settings, Permissions, Exceptions**, or on a phone **Settings, Bot, Custom rules**.

## Improve it

If a bot gets something wrong, open an issue with the question, what it said and what was right. Use made-up details, never real customer data.

Made by [Zero To Agent](https://zerotoagent.com). Independent. Not connected with the makers of Grok, Claude or ChatGPT. [MIT license](LICENSE).
