# Practice apps

Use a disposable test profile with real connectors disabled. Requires Python 3.9+ only. From this directory, choose one client and repeat for `quickbooks`, `jobber`, `hubspot`, `gmail`, `calendar` and `bank`.

```sh
app=quickbooks
claude mcp add "$app" -- python3 "$PWD/server.py" --app "$app" --data "$PWD/sample"
codex mcp add "$app" -- python3 "$PWD/server.py" --app "$app" --data "$PWD/sample"
```

For [Grok Bot](https://docs.grok.com/grok-bot/computer-and-apps), copy this directory onto the Bot’s computer. Under Connect apps, add a custom Command connector named for each app. Split this example into command `python3` and arguments, adjusting both absolute paths.

```sh
python3 /work/practice-apps/server.py --app quickbooks --data /work/practice-apps/sample
```

Each process keeps changes until restart. The server makes no network requests. Check `_reads.jsonl` for calls and record counts and `_writes.jsonl` for committed changes. Both append UTC audit timestamps.

## Another company

Copy `sample/` without logs or KEY.md. Set `now.txt` to an ISO timestamp. Each JSON file contains an array. Follow the first record’s fields and types. Use quoted IDs, YYYY-MM-DD dates, UTC timestamps and numeric dollars (deal amounts are strings).

- `customers` supplies clients. Match invoice CustomerRef.value, job client.id and deal properties.customer_id to customer Id.
- Match payments’ LinkedTxn.TxnId and jobs’ invoices.nodes[].id to invoice Id. Keep balances consistent.
- Match transactions.account_id to accounts. Deposits are negative. Reference bills and invoices by DocNumber.
- Group emails by threadId. Set mailbox address and events’ start/end dateTime.

See [sources and limits](SOURCES.md).
