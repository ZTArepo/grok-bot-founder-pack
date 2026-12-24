# Use it with Claude Code or Codex

Two ways. Pick either, or both.

## 1. Let your Grok Bot team hand them work

Grok Bot is good at running the day: watching, reminding, passing work along. Claude Code and Codex are often better at building something. The **Builder** bot briefs them and checks what comes back.

Say to your chief of staff: "Add Builder." Then to Builder: "Set up Claude Code" or "Set up Codex".

- You need a paid Claude plan or a ChatGPT plan. One is enough.
- Builder installs the official program on the bots' computer. **You** sign in, on that computer's screen. Never paste a password, code or token into chat.
- Every bot on that computer can use the sign-in. The work counts against your Claude or ChatGPT limits.
- What Builder sends goes to Anthropic or OpenAI. It's told to leave out customer details unless you say yes. The agent is also told to stay in its own job folder, but nothing locks it in: it could read other files on the bots' computer.
- It's for your own work on your own plan. For staff, clients or heavy automatic use, get a business plan or an API key. The rules: [Claude Code](https://code.claude.com/docs/en/legal-and-compliance), [Codex sign-in](https://learn.chatgpt.com/docs/auth).

To undo it, tell Builder: "Sign out of Claude Code and Codex and remove them." That runs `claude auth logout` and `codex logout`.

## 2. Use the skills without Grok Bot

The same 22 skills work inside Claude Code and Codex on your own computer.

**Claude Code**

```text
/plugin marketplace add ZTArepo/grok-bot-founder-pack
/plugin install founder-pack@zero-to-agent
```

**Codex**, in a terminal

```text
codex plugin marketplace add ZTArepo/grok-bot-founder-pack
codex plugin add founder-pack@zero-to-agent
```

Then ask in plain words: "Who owes us money? The files are in this folder." Paste [RULES.md](../RULES.md) into your `CLAUDE.md` or `AGENTS.md` so the house rules apply too. A few skills mention other bots or routines. Ignore those parts.

Another assistant that reads skill files? Give it the [`skills`](../skills) folder.
