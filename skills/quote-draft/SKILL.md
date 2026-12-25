---
name: quote-draft
description: Use to price a request, or write a quote, estimate or proposal.
---

# Quote draft

Never invent prices. Run `/workspace/founder-pack/tools/quote.py` in Grok Bot or `../../tools/quote.py` from this skill's folder in a plugin. Run it alone for examples.

1. Read the request and attachments. List quantities, location and deadline. Check the inbox, account and similar quotes for newer prices, promises, stock, delivery, setup and permits.
2. Search the original list with `quote.py lines`. Check dates, units and notes. Confirm close matches. Use each credit once. For percent fees use `"of":[1,2]` for the first two request lines or `"of":"all"` for all positive charges.
3. Mark missing prices `ask`. Only use an off-list price agreed in writing by the owner. Give item, unit, qty, price and a specific `agreed` source including who and when.
4. Set the owner's discount limit, colour and logo in `rules.json` beside the list, and the currency if the list shows none. Give tax names and rates. Each line gets all taxes unless its `taxes` lists names or `[]` for none. Use a deposit or a `schedule` totalling 100%. A quote can't outlast the stock hold or supplier price it depends on, so set `valid_for_days` to match.
5. Run `quote.py build`, then `quote.py verify`. Ask the owner about refusals. Never bypass them. Confirm every CHECK with the owner, and keep those notes off the customer's quote.

Show the owner the total, inclusions, exclusions, open questions and rule conflicts. Give them the customer PDF or HTML and draft email. Keep tool details and file paths private. Check attachments and get approval before sending.
