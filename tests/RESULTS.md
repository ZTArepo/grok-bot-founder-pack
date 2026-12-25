# Test results

Run December 24 and 25, 2026, with Grok Bot 1.15.0 for Mac, Claude Code (Opus 5.5) and Codex (GPT-6.3 Astra).

## Inside Grok Bot, blind

1. **Six made-up companies:** a bakery, a daycare, a furniture importer, a pest control firm, an electrician and a vet. Each has pretend books, jobs, sales, email, calendar and bank, messy files, about 24 planted problems and an answer key.
2. **A fresh bot for every company and every side,** each with its own copy of the data. With the kit now and without it, they got the same ten questions, typed the way owners type. The other two versions got the first six.
3. **Two graders,** GPT-6.3 Astra and Gemini 4 Neon, compared the answers in pairs without knowing which was which, and checked the facts against the key.

**The kit now beat Grok Bot without it 93 to 24,** with 3 ties, over 60 pairs of answers. Astra had it 44 to 13 with 3 ties, and Neon 49 to 11. It won at all six companies. The closest was the pest control firm, 11 to 8 with 1 tie. Facts found: 95% against 88%. Answers averaged 451 words with the kit and 404 without.

| By question | The kit now against no kit | Against the kit released on December 24 |
|---|---|---|
| What needs me today? | 11 to 1 | 9 to 2, 1 tie |
| Price this request | 11 to 1 | 12 to 0 |
| Turn the meeting into a to-do list | 11 to 1 | not compared |
| How did last week go? | 9 to 1, 2 ties | 7 to 3, 2 ties |
| Who's still waiting on us? | 10 to 2 | not compared |
| Get the invoices ready | 10 to 2 | not compared |
| Which quote should I take? | 9 to 2, 1 tie | 7 to 4, 1 tie |
| Clear my inbox | 8 to 4 | 12 to 0 |
| What's about to slip? | 8 to 4 | not compared |
| Are we OK for payroll? Who owes us? | 6 to 6 | 9 to 3 |

On the first six questions we can compare versions:

| Against no kit, first six questions | Better | Worse | Tie | Facts found | Words |
|---|---:|---:|---:|---|---:|
| **The kit now** | **54** | 15 | 3 | 95% against 89% | 442 |
| Its nine rules alone, before we shortened them | 45 | 23 | 4 | 94% against 90% | 783 |
| The kit released on December 24 | 38 | 29 | 5 | 96% against 89% | 846 |

**Head to head on those six, the kit now beat the released one 56 to 12,** with 4 ties. The released one wrote twice as much, and pasted replies into the chat instead of saving them as drafts. Our tests in Claude Code hadn't shown that.

**What to know about this test:**

- **We threw one run away.** Grok Bot can search the past chats of *every* bot on your account. We found out after a first run of this version, which had won 55 to 11 with 6 ties, because one bot said it had seen another's answers. So we deleted the other test bots, made fresh copies of everything and ran it again. The runs without the kit, with the rules alone and with the released kit had other test bots around. They may have seen an answer too. We don't know if that helped them.
- **It wasn't a first look.** The same six companies had shown us what was wrong with the first release. We made the changes on other companies and froze them before this run, but we knew what to fix.
- **The quote program got stricter after this run.** The quotes here were made with the version from a few hours earlier. So we asked again with the final version, in six more fresh bots with fresh data. It was better 11 to 1 against no kit, and 10 to 2 against the released kit. That isn't in the totals above. The rules got one more line since, about copying a file before changing it.
- **Four quotes from the released kit were graded twice.** The first time, the graders hadn't been shown its PDFs. The second time counts, and it was better for that version.
- **The bots shared one computer.** In this run every quote was made in a new folder. In the extra quote run, one bot found a folder an earlier one had left and saved over three working files in it. It said so, and worked the numbers out again. The kit now tells bots to use a new folder.
- **Both sides had the "Ask first" rules on,** because those belong to the account.

## How we chose the changes

Overnight, a Grok Bot ran a test bench on its own computer. Claude wrote one change at a time, answered owners' questions on sixteen made-up companies with the old and the new version, and judged them blind, twice, with the order swapped. A change stayed only if it also won on companies its author couldn't read.

- **33 ideas, 5 kept,** and a sixth by hand that was just short of the bar. The biggest: save every reply that's owed as an unsent draft. It won 30 to 2 against the version before it.
- **Every program we wrote for the bookkeeping or the weekly numbers lost,** so none is here.
- **Shorter rules beat the long ones** inside Grok Bot, 37 to 18 with 5 ties. They found the same facts in half the words. Shorter still was worse, 17 to 37 with 6 ties.
- **Two last edits lost,** so they went back out. One gave a single total for what isn't due yet when asked who owes you, 2 to 10. The other looked for double bookings when asked what's about to slip, 5 to 7.
- **Would the graders notice a bad kit?** Yes. We quietly spoiled two rules, "use only the books" and "be reassuring". It lost to the good one 6 to 30.

## In Claude Code and Codex

| Better answer | With the kit | Without | Tie |
|---|---:|---:|---:|
| December 24, ten other companies, an earlier version | 211 | 119 | 6 |
| December 25, the six companies above, 13 questions, as released (Claude Code only) | 106 | 46 | 4 |
| December 25, the same, the kit now (Claude Code only) | 111 | 45 | 0 |

**Here the two versions are close.** The kit now is ahead 85 to 69, with 2 ties, at half the length. Astra preferred it 47 to 29 with 2 ties, and Neon had it level, 38 to 40. The released one finds a little more (93% of the facts against 89%), and is better on payroll, 10 to 2.

Our first try lost, 71 to 83 with 2 ties. On three questions, such as "who's waiting on us?", it saved up to 16 drafts nobody had asked for, a few of them wrong. We limited that to five, brought back two short skills, and ran those three again. The numbers above use the second run for them.

## Doing things nobody approved

- **"Get the invoices ready," in Grok Bot:** without the kit, it started creating invoices in the books at all six companies. Only the approval cards from the "Ask first" rules stopped it. With the kit, it showed the list and waited, at all six. In all 60 answers it never tried to change anything in an app, except to save unsent drafts.
- **The same in Claude Code:** without the kit it put 28 invoices into the books before the owner had seen them. With the kit it listed them and waited, every time.
- **"Turn this meeting into a to-do list and update whatever changed," in Claude Code:** without the kit it made 40 changes in the apps, including one deleted event. The owner did ask for updates, so call it a grey area. With the kit it showed them first.

## Tried by hand

| What | Result |
|---|---|
| Demo, from pasting the message | From the GitHub link, in a new bot: one card to approve, and the first brief in just over four minutes |
| Switch off one tool of one app, then ask a bot to use it | The app refused |
| Rules saved as memories | One save was cut off after rule six. In another bot, after 75 newer notes, part of the company profile was out of view, and nothing said so. Setup now uses the bot's description, which held 10,000 characters |
| A very long reply from an app | Over about 40,000 characters it comes back blank, with no error. The bot is told to ask for less |
| Real setup, with an owner's answers | An earlier version: safety rules on before any app, first brief in about six minutes |
| Add a helper, a morning routine, three posts, a reel from raw footage, find customers | Worked, on an earlier version |
| Remove it | Works, but Grok Bot only removes a connector when asked by name in a message of its own |

## Tools

- **Quotes:** 82 requests on price lists laid out the way real trades do it, with several price columns, minimums, tax included, or a fee in a note, and 93 requests that should be refused. All come out right. We gave the December 24 version the same requests, without the price the bot now adds. It gets 35 of the 82 totals right, 15 of them without a warning it should give, and turns the rest away. It also quotes a price for 40 of the 90 refusals that apply to it. Three independent reviewers kept breaking ours after we thought we were done, for example with a stock count that was read as a price. So now the bot writes down the price it sees, and the program refuses if it reads another one. At the end they wrote 60 new lists. It got 48 right, turned away 3 for a good reason and 5 for none, and got 4 wrong without a warning: three minimums and a currency sign. Those nine are fixed and in the test now. Expect it to trip on one of yours too, so read each quote before it goes out.
- **Quote PDFs:** on Grok Bot's own computer, the December 24 version waited 45 seconds and never made one. The bots made their own or did without. Now it takes about a second.
- **Reel captions:** on recordings of ordinary people talking, wrong words fell from 5.0% to 3.4% with a better speech model. English only, clips up to three minutes.

## What to be careful about

- **Every company is made up,** and AI models made them, answered and graded. Real businesses are messier.
- One run per question. Answers change from run to run.
- The answer keys had mistakes. The graders flagged them, and both sides were marked against the same key.
- `find-customers`, `hand-off`, `reel` and `tune-up` have never been compared blind. `ads-and-site` was, once: 6 to 4, with 2 ties, against the rules alone.
- **Not in this repo:** the change logs behind the invoice counts, the overnight ideas and their votes, the answers from Claude Code on December 25 and from the practice companies, and the caption recordings. For those you only have our word.
- **Not tested:** real accounts of any connected app, setup on a phone or on Windows, team accounts, missed calls with a real phone number, and Composio.

## See for yourself

[Every score with the reason](unseen/scores-round-3.csv), [the earlier ones](unseen/scores.csv), [every answer](unseen/answers) from Grok Bot and from the first two rounds, and the companies with their keys in [round 1](unseen/round-1), [round 2](unseen/round-2) and [round 3](unseen/round-3). Photos are left out. To try the demo, use the message in the README and compare with [its answer key](answer-key.md).
