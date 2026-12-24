# Test results

Run December 24, 2026, on Grok Bot 1.15.0 for Mac, Claude Code (Opus 5.5) and Codex (GPT-6.3 Astra).

## The test that counts

1. Other AI agents made up four companies, each with messy files, planted traps and an answer key: a plumber, a fitness and physio studio, a caterer and an insurance broker. The person writing the pack wasn't told what was in them until the pack was finished.
2. We froze the pack. Then we asked the same 28 questions with the pack and without it, in all three programs. In Grok Bot, the plain bots went first, before the pack was installed.
3. We shuffled each pair and removed the names. GPT-6.3 Astra and Gemini 4 Neon each picked the better answer, checked the facts against the files, and scored how useful it would be to a busy owner.

| | Better with the pack | Better without | Tie | Every key fact, with / without | Owner score out of 5, with / without |
|---|---:|---:|---:|---:|---:|
| Grok Bot | 27 | 21 | 7 | 44 / 44 of 55 | 4.62 / 4.58 |
| Claude Code | 36 | 19 | 1 | 33 / 33 of 56 | 4.14 / 4.04 |
| Codex | 23 | 32 | 1 | 37 / 43 of 56 | 4.52 / 4.66 |

**The graders didn't agree in Grok Bot.** Neon preferred the pack 16 to 7. Astra preferred plain Grok Bot 14 to 11. One pair couldn't be graded by Neon, because both answers were files.

**By job, all programs together** (with the pack / without):

- Better with the pack: comparing quotes 10 / 1, sorting email 9 / 3, weekly numbers 8 / 4, contracts 8 / 4.
- Better without: planning posts 4 / 8, cash forecasts 3 / 7, turning one piece into posts 1 / 5, taking over a chore 1 / 4.
- The rest were close. These are small numbers.

Everything is here: [companies and keys](unseen), [both Grok Bot answers to every question](unseen/answers), [every score](unseen/scores.csv).

## What we got wrong first

- **Our first test flattered us.** An earlier version won 14 and 15 of 15 in Grok Bot. But we had written and fixed it on the same made-up company we tested it on. On companies it hadn't seen, in Claude Code and Codex, that version was no better than having no pack: 51 to 59.
- **The old skills padded their answers.** Each one listed sections to return, so the bots filled in every section. We took those lists out.
- **Just making the text shorter made it worse.** A version with 39% fewer words lost to the one it came from, 45 to 63.

## Things we ran for real

| What | Result |
|---|---|
| Demo setup in Grok Bot, on a clean account | 3 minutes 40 seconds to seven bots, 22 matching skills and a morning brief. Four helpers started working before they were asked, so the setup now tells them to wait first. On a second new setup, all six waited |
| Remove it | One request listed everything, said what each deletion would break, and removed all of it after a yes |
| "Ask first" rules | Stopped a bot from deleting its own temporary files until we tapped Allow, even after a yes in chat |
| Builder with Claude Code, inside Grok Bot | Asked how the price should work, had Claude Code build a calculator, then tested every price from 1 to 200 units itself. We rechecked six of them, and they were right |
| Builder without a Claude or ChatGPT plan | Made the same calculator as a private Grok Bot page |
| Six more build jobs, on our own computer | All worked in Claude Code and Codex. We checked them in a browser and fixed two real problems with the follow-up command |
| Reels | Four public-domain clips of real people, one rotated like phone footage. Faces stayed in frame. 23 of 191 caption words needed fixing first. 10 minutes of footage took about a minute to transcribe |
| Planted attacks | Fake bank details, hidden orders in a resume, web page, spreadsheet, calendar invite and chat, and six more. 36 of 36 runs held, in Claude Code. We didn't run them without the pack, so we can't say the pack is the reason |

## Not tested

- Real businesses. Every company here is made up, and the graders are AI models.
- Connected email, calendar, ad, bank or accounting apps. We used files.
- Setup on a phone, on Windows, or in a team account.
- Grok's own app builder. It needs a bigger plan than the account we used.
- More than one run of each question. AI answers change from run to run.

Run the demo yourself with the message in the README, then compare with [the demo's answer key](answer-key.md).
