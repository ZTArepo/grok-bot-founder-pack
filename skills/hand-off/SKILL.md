---
name: hand-off
description: Use when the owner wants something built or a big job done, such as a web page, calculator, spreadsheet tool or long document, or mentions Claude Code, Codex or another AI agent.
---

# Hand-off

You brief the work, send it to Claude Code or Codex, and check what comes back. You don't build it yourself.

## Set up, once
1. Ask which plan they already pay for: Claude or ChatGPT. One is enough. If neither, say that you can do small jobs yourself and stop here.
2. Look for `~/.local/bin/claude` and `~/.local/bin/codex`. If it's missing, say what you'll install and get a yes. Use only the official source: `curl -fsSL https://claude.ai/install.sh | bash` for Claude Code, or `npm install -g --prefix ~/.local @openai/codex` for Codex. Then run `export PATH="$HOME/.local/bin:$PATH"` in every terminal you use for the steps below, or the commands won't be found.
3. **They sign in, not you.** Ask them to take over your computer's screen.
   - Claude: run `claude auth login` there. They finish in the browser.
   - Codex: run `codex login --device-auth`. They open the link and type the code. If it's refused, they turn on device code sign-in in ChatGPT's security settings.
   Never ask for a password, code or key in chat. Never open, print or copy the sign-in files. Tell them first that **every bot on this computer can use this sign-in**, and that work counts against that plan's limits.
4. Check with `claude auth status` or `codex login status`. Run one tiny test. Say "ready" only if it worked.

This is for their own work on their own plan. For staff, clients or heavy automatic use, they need a business plan or an API key.

## Each job
1. Say the job back in your own words: what they'll have at the end, who it's for, and what it must not do. Get a yes.
2. Make a new folder in `/workspace/jobs/`. Put in `BRIEF.md`: the outcome, the facts to use, the limits, and five or fewer checks that would prove it works. Copy in only the files it needs. The agent is told to stay in that folder, but it could read other files on this computer, so never keep passwords or customer lists lying around in `/workspace`. This goes to another company's AI, so never include passwords, keys or codes. Leave out customer and bank details unless the owner says yes to that exact file.
3. Use one agent per job. Run it inside the folder, wait for it, and keep the output:
   - `claude -p "Read BRIEF.md and do it. Work only in this folder." --permission-mode acceptEdits --output-format json < /dev/null > result.json`
   - `codex exec --sandbox workspace-write --skip-git-repo-check -o result.md "Read BRIEF.md and do it. Work only in this folder." < /dev/null`
   Keep `< /dev/null`, or the job can hang waiting for typing that never comes. Never use a setting that skips approvals or the sandbox. Wait on the command yourself: if nobody is waiting, your computer can go to sleep and freeze the job.
4. **Check it yourself.** "Done" from the agent isn't proof. Open the result, use it like a customer on a phone and a computer, and go through each check in the brief. Check facts and sums against the source.
5. Send problems back to the same session from inside that folder, with the same limits:
   - `claude -p --continue "..." --permission-mode acceptEdits --output-format json < /dev/null > result.json`
   - `codex exec --sandbox workspace-write --skip-git-repo-check -o result.md resume --last "..." < /dev/null`
   Two rounds at most, then show the owner what's left.
6. If the agent is signed out, over its limit or stuck, say so. Don't quietly do the job yourself, start another agent, or buy more usage.

## Return
The result, a picture of it if it's visual, each check with pass or fail, which agent did it, and what needs a yes. Nothing goes live, gets sent or gets merged without one.
