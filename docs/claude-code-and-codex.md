# Use it with Claude Code or Codex

## Let your Grok Bot team hand them work

Tell your chief of staff: "Add the Builder helper." Then tell Builder what you want built, or "Set up Claude Code".

- You need Claude Pro or ChatGPT Plus, or higher. One is enough.
- Builder installs the official program on the bots' computer. **You** sign in, by taking over its screen from a computer or the phone app. Never paste a password or code into chat.
- Every bot on that computer can use the sign-in, and the work counts against your Claude or ChatGPT limits.
- What Builder sends goes to Anthropic or OpenAI. It's told to leave out customer details unless you say yes. The agent is told to stay in its job folder, but it could read other files on that computer.
- It's for your own work on your own plan. For staff, clients or heavy automatic use, get a business plan or an API key. The rules: [Claude Code](https://code.claude.com/docs/en/legal-and-compliance), [Codex](https://learn.chatgpt.com/docs/auth).

To undo it, tell Builder: "Sign out of Claude Code and Codex and remove them."

## Use the skills in Claude Code, without Grok Bot

The skills work in Claude Code on your own computer, and use whatever apps you've connected there. Two of the 14, `tune-up` and `hand-off`, are mostly for Grok Bot. The code at the end pins the version we reviewed:

```text
/plugin marketplace add https://github.com/ZTArepo/grok-bot-founder-pack.git#ffa599932d51db2b88adcef8c957238cf3ccf4c4
/plugin install founder-pack@zero-to-agent
```

Check the address before you install. A plugin can run programs on your computer, and a copy under another name may not be ours. This one has no `hooks` folder. If you see one, stop. The `tools` folder holds three small programs the skills run: quotes, posts and reels.

Then ask in plain words: "Who owes us money? The files are in this folder." Paste [RULES.md](../RULES.md) into your `CLAUDE.md` so the house rules apply too.

To remove it, run `/plugin uninstall founder-pack@zero-to-agent` and take the house rules back out of `CLAUDE.md`. Claude Code may keep an unused copy in its cache.

## Use the skills in Codex, without Grok Bot

Use a work folder that has no `.agents` folder yet, so your own skills and the kit's never mix. Copy `skills`, `tools` and `docs` from this repo into a new folder there called `.agents`, and paste [RULES.md](../RULES.md) into your `AGENTS.md`. That's how we tested it. Codex blocks the browser that the post maker needs, so posts may come out in its own style instead.

To remove it, delete that `.agents` folder and take the house rules out of `AGENTS.md`. If you've added skills of your own to it since, move them out first.
