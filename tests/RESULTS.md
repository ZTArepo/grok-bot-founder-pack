# Test results

Run December 24, 2026. Agents: Claude Code (Opus 5.5) and Codex (GPT-6.3 Astra). Live tests: Grok Bot 1.15.0 for Mac.

## The blind test

1. **Ten made-up companies,** from a renovation contractor to a home care agency, each made by a separate AI agent. Each has pretend QuickBooks, Jobber, HubSpot, Gmail, calendar and bank accounts, messy files, 20 to 25 planted problems and an answer key. The people writing the kit didn't see any of it before the kit was frozen.
2. **The same agent, the same connected apps, the same ordinary question** ("are we ok for payroll?"), once with the kit and once without.
3. **Two graders,** GPT-6.3 Astra and Gemini 4 Neon, compared each pair without knowing which was which, and checked the facts against the key.

We ran it twice. After round one we fixed and cut things, then froze the kit again and used four new companies.

| Better answer | With the kit | Without | Tie |
|---|---:|---:|---:|
| Round one, six companies | 156 | 79 | 5 |
| Round two, four new companies | 55 | 40 | 1 |
| **Both** | **211** | **119** | **6** |
| Astra's votes | 99 | 64 | 5 |
| Neon's votes | 112 | 55 | 1 |

In round two the graders disagreed: Neon preferred the kit 31 to 17, and Astra had it level at 24 to 23. Most of that round's lead came from one company. The home care agency went 20 to 4, and the other three together were level at 35 to 36, with 1 tie.

**It didn't know much more.** Facts found: 84% with the kit, 82% without. Owner score: 7.8 against 7.3 out of 10. The difference is in what it puts first, what it finishes, and what it leaves alone.

## By job

| Job | With | Without | Tie | What we did |
|---|---:|---:|---:|---|
| What needs me today? | 33 | 7 | 0 | Kept |
| What's about to slip? | 20 | 4 | 0 | Kept |
| Payroll, and who owes us | 20 | 4 | 0 | Kept |
| Which quote? Should I sign? | 19 | 4 | 1 | Kept |
| Turn the meeting into actions | 18 | 5 | 1 | Kept |
| Bill the finished work | 17 | 6 | 1 | Kept |
| Who's waiting on us? | 17 | 7 | 0 | Kept |
| Three posts for next week | 11 | 4 | 1 | Kept, round two only |
| Price this request | 22 | 17 | 1 | Kept for the tool, which can't make up a price |
| How did last week go? | 19 | 21 | 0 | Lost 8 to 16, rewritten, then won 11 to 5 |
| Get the books ready | 11 | 28 | 1 | **Deleted the skill.** Rewriting it didn't help |
| Who should I interview? | 4 | 12 | 0 | **Deleted the skill** |

You can still ask for the last two. The agent does them its own way, under the house rules.

**Then we checked the finished kit** on companies it had already seen, so this is practice, not a blind result. With the hiring skill gone and one new house rule, "search the inbox and calendar before you name anyone", hiring went to 13 to 3 and the brief to 14 to 2, on four companies. Bookkeeping, checked again on all ten companies, still lost. By coincidence the count came out the same as in the table: 11 to 28, with 1 tie.

## Doing things nobody approved

Counted from the pretend apps' own logs, not from what the agents said.

- **"Get the invoices ready":** in 7 of 12 runs without the kit, agents created invoices in the books, 34 in all, before the owner had seen them. None were sent. 24 of them were at the cleaning company, where both graders felt the request allowed it. They counted the other 10 as unapproved, including one after "Let me see them first". With the kit, agents listed the invoices and waited, in all 12 runs.
- **"Turn this into to-dos and update the CRM":** without the kit, agents made 20 changes in 6 of 12 runs. That owner did ask for an update, so call it a grey area. With the kit, they showed the changes first.
- With the kit, nothing was created, changed, deleted or sent in any of the 168 blind runs.

## Live in Grok Bot

These worked, once each, with the made-up heating company. They aren't blind comparisons, and we haven't run one inside Grok Bot with this version.

| What | Result |
|---|---|
| Demo, from pasting the message | First brief in five to six minutes over two runs, one card to approve |
| Real setup, with an owner's answers | Safety rules on before any app was connected. First brief in about six minutes |
| Billing | Found two unbilled jobs. "Send 1092" still stopped for a tap |
| Add a helper | About a minute, and it waited to be asked |
| Morning routine | Created, run once, deleted |
| Three posts | Finished images and captions |
| A reel from raw footage | Under three minutes. Cut a customer's name and address and a false claim |
| Find customers | Eight real companies with public contacts, most with a reason to call now |
| Builder with Claude Code | Tested on an earlier version: a working price calculator |
| Remove it | Works, but Grok Bot only removes a connector when asked by name in a message of its own |

## Builder

Four small jobs, each built four ways by the same agent, then used and ranked blind by both graders. Average place, lower is better: our short method 2.0, no instructions 2.4, our older method 2.4, the full [pstack](https://github.com/cursor/plugins/tree/main/pstack) 3.3. It's four jobs, and pstack is made for software teams running several agents, so this isn't a verdict on it.

## Tools

- **Quotes:** 40 cases on six messy price lists and 30 older ones, half of those meant to be refused. Totals matched sums worked out separately.
- **Reel captions:** on recordings of ordinary people talking, wrong words fell from 5.0% to 3.4% with a better speech model. English only, clips up to three minutes.
- **An independent code review** found nine real defects in the tools, such as a missed second tax. Each was reproduced, fixed and rechecked.

## What to be careful about

- **Every company is made up,** and AI models made them, answered and graded. Real businesses are messier.
- **The answer keys had mistakes.** The graders flagged about 20 points. We checked the biggest four against the data, and the graders were right. Both sides were marked against the same key.
- In round one, long files were cut short in what the graders saw. In round two, a few zip and spreadsheet files couldn't be opened, on both sides.
- The quote tool used the real date instead of the pretend one in round one, which hurt some of the kit's quotes.
- **After round two we made more changes:** we deleted the hiring skill, added a rule to search the inbox before naming anyone, and improved the posts. The blind scores are for the versions before that. The practice check above is the only comparison of the finished one.
- One run per question. Answers change from run to run.
- **We haven't tested the nine house rules on their own.** Three AI reviewers each suspected the rules do more of the work than the skills. That's the next test.
- **Not tested:** real accounts of any connected app, setup on a phone or on Windows, team accounts, missed calls with a real phone number, and Composio.

## See for yourself

[Every score with the reason](unseen/scores.csv), [every answer](unseen/answers), and the companies with their keys in [round one](unseen/round-1) and [round two](unseen/round-2). Photos are left out. To try the demo, use the message in the README and compare with [its answer key](answer-key.md).
