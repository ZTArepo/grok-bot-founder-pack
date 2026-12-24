# Practice apps for Northline

Use a disposable profile with real connectors disabled. Python 3.9 or newer is enough. From this directory, run the command for your client.

```sh
claude mcp add northline -- python3 "$PWD/server.py" --app all --data "$PWD/../northline/apps"
codex mcp add northline -- python3 "$PWD/server.py" --app all --data "$PWD/../northline/apps"
```

For [Grok Bot](https://docs.grok.com/grok-bot/computer-and-apps), copy this directory and [Northline](../northline/) side by side onto the bot's computer. Under Connect apps add a custom Command connector called Northline. Enter `python3` as the command and the remaining words below as arguments. Adjust both paths.

```sh
python3 /work/practice-apps/server.py --app all --data /work/northline/apps
```

Give the bot access to Northline's desk files too. Use the date and time in [Northline's guide](../northline/README.md). Keep the answer key private.

The command speaks MCP over standard input and output. For one app, replace `all` with `quickbooks`, `jobber`, `hubspot`, `gmail`, `calendar` or `bank`. With `all`, Jobber sees changes to QuickBooks client balances in the same process. Separate processes have separate memory.

The server makes no network requests. Restart to discard changes. In the data folder, `_reads.jsonl` records calls and counts. `_writes.jsonl` records committed changes. Both logs append the app name, arguments and UTC audit time. Use fictional inputs only.

## Check the demo

From a repository checkout, run `python3 verify.py` with no clients connected. This grader reads the private answer key, reconciles the records and exercises every tool in each applicable mode. It appends practice calls to both logs and checks the source files stay unchanged.

See [sources and limits](SOURCES.md).
