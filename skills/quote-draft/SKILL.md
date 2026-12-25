---
name: quote-draft
description: Use to price a request, or write a quote, estimate or proposal.
---

# Quote draft

Never invent prices. Run `/workspace/founder-pack/tools/quote.py` in Grok Bot or `../../tools/quote.py` from this skill's folder in a plugin. Run it alone for examples. Work in a new folder, on a copy of the list.

1. Read the request and attachments. List quantities, location and deadline. Check the inbox, account and similar quotes for newer prices, promises, stock, delivery, setup and permits.
2. Search the original list with `quote.py lines`. If it asks about headings, name them in `rules.json` as it says, **every price column included**, and never skip one to make it pass. Check dates, units and notes. Confirm close matches. Use each credit once.
3. **Read the price yourself too.** For each line, find the row and its headings in the file and put the `price` you see there on the line. The program stops if it reads another one. Then look at the row again. Don't copy the program's number.
4. Take a row's price `column` from the request (trade, size, quantity), or ask the owner. Mark missing prices `ask`. Use an off-list price only if the owner agreed it in writing, with an `agreed` source naming who and when.
5. Set the owner's discount limit, colour and logo in `rules.json`, and the currency if the list shows none. Give tax names and rates. Use a deposit or a `schedule` totalling 100%. Set `valid_for_days` so the quote can't outlast a stock hold or supplier price.
6. Run `quote.py build`, then `quote.py verify`. Fix refusals about columns, taxes or a price you misread; ask the owner about the rest. Never bypass them. Take every CHECK to the owner, and keep those notes off the customer's quote. When a charge applies, add its row, or an `agreed` line with the owner's answer as the source, then build and verify again.

Show the owner the total, inclusions, exclusions, open questions and rule conflicts. Give them the customer PDF or HTML and the email. The email has to work without the attachment: every line with its price, tax, the total, the deposit and the date it's good until.
