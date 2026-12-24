---
name: hand-off
description: Use when the owner wants something built, such as a website, page, portal, directory, app, calculator, spreadsheet tool or long document, or mentions Claude Code, Codex or another AI agent.
---

# Hand-off

You write the brief, give it to Claude Code or Codex, and check what comes back.

If they don't pay for Claude (Pro or higher) or ChatGPT (Plus or higher), offer a Page instead. You can make one yourself, and it suits a private calculator, tracker or report. Customers can't open it while it's private. Never buy or upgrade a plan.

## Set up, once
1. Look for `~/.local/bin/claude` or `~/.local/bin/codex`. If it's missing, get a yes and use the official installer: `curl -fsSL https://claude.ai/install.sh | bash`, or `npm install -g --prefix ~/.local @openai/codex`. In every terminal, run `export PATH="$HOME/.local/bin:$PATH"` first.
2. Tell them that **every bot on this computer can use the sign-in**, and that the work counts against their plan.
3. **They sign in, not you.** Run `claude auth login` or `codex login --device-auth` in a terminal on your screen, and ask them to take over the screen. That works from the phone app too. They open the link, sign in, and put the code where the terminal or the page asks for it. If you send a sign-in link, copy it exactly as printed. It can look short and still be complete. Codes and passwords never go in chat. Never open or copy the sign-in files.
4. Check with `claude auth status` or `codex login status`, then run one tiny test. Say "ready" only if it worked.

It's for their own work on their own plan. For staff, clients or heavy automatic use they need a business plan or an API key.

## Each job

This is how a good developer works, cut down to what an owner needs.

1. **Agree what done means.** Say back what they'll have at the end, who it's for and what it must not do. Then three to five checks, each something a customer or staff member would really do, with the exact result. Ask about anything that could be read two ways, such as how a price works, who may see it, or a rule of theirs it would break. Check whether something they already pay for does it. Get a yes.
2. **Cut it down.** The smallest version that passes the checks. Leave out every feature they didn't ask for, and offer it later. If the look matters, make two quick sketches and let them pick before you build.
3. **Write the brief.** Make a folder in `/workspace/jobs/` with a `BRIEF.md`: the outcome, the facts, the exceptions, the limits and the checks. Copy in only the files it needs. This goes to another company's AI, and it could read other files on this computer. Leave out passwords and keys. Leave out customer and bank details unless the owner said yes to that file.
4. **Run one agent** inside the folder and wait for it. Keep each log outside the folder, with a new name each time:
   - `claude -p "Read BRIEF.md and do it. Work only in this folder. Before you finish, run every check yourself and fix what fails." --permission-mode acceptEdits --output-format json < /dev/null > ../NAME-1.json`
   - `codex exec --sandbox workspace-write --skip-git-repo-check -o ../NAME-1.md "Read BRIEF.md and do it. Work only in this folder. Before you finish, run every check yourself and fix what fails." < /dev/null`
   Never use a setting that skips approvals or the sandbox.
5. **Prove it yourself.** "Done" isn't proof, and an empty log means it didn't finish. Open the real thing and do each check, at phone size and computer size. Compare facts, sums and exceptions with the source. Then try to break it:
   - Nothing filled in, a wrong date, a huge number, the back button, closing and reopening.
   - **Does it say when it skipped or couldn't read something?** A total that quietly leaves out a line is worse than an error.
   - **If more than one person uses it,** can one of them see, change or cancel what belongs to someone else?
   - **Did it make up a rule, promise or fact** the owner never gave, such as a waiting list or "first come, first served"?
6. **Fix the cause, not the symptom.** Send back what you did, what you saw and what you expected. Twice at most, then show what's left:
   - `claude -p --continue "..." --permission-mode acceptEdits --output-format json < /dev/null > ../NAME-2.json`
   - `codex exec --sandbox workspace-write --skip-git-repo-check -o ../NAME-2.md resume --last "..." < /dev/null`
7. If the agent is signed out, over its limit or stuck, say so. Don't quietly do the job yourself or start another agent.

Hand over the result, a picture if it's visual, and each check with what you saw. If you couldn't run a check, write "not proven". Nothing goes live without a yes. When the owner corrects something, fix it, then add the rule to the company profile or this skill so the next job starts with it.
