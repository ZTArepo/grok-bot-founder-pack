---
name: quote-draft
description: Use to price a request, or write a quote, estimate or proposal.
---

# Quote draft

Prices come from the owner's price list, never from you. `tools/quote.py` in this pack does the sums: `/workspace/founder-pack/tools/quote.py` in Grok Bot, or `../../tools/quote.py` from this skill's folder in a plugin install.

1. Read the whole request, with its attachments, and search the inbox for the customer and the item: a newer price, a stock limit or a promise may be in another thread. List what they want, how much, where and by when. Check the customer's account and past quotes.
2. Run `quote.py` alone to see the format. Put the owner's discount limit, colour and logo in `rules.json` beside the list. If it can't read their list, make a copy with Item, Unit and Price columns, change no price, and say so.
3. Find each item with `quote.py lines`. If it isn't in the list, mark it `ask`. Don't use a close match without saying so.
4. Look at two or three similar past quotes for things this one forgot: delivery, setup, disposal, permits, travel.
5. Run `quote.py build`, then `quote.py verify`. A refusal is right until the owner says otherwise. Don't work around it.

Give the owner the finished quote file itself, and never tell the customer something is attached unless it is. Say nothing about the tool or where files are kept.

Show the total, what it includes and leaves out, what you still need to ask, and anything that breaks the owner's rules on discount, deposit or date. Then the quote and the email to go with it. Sending it needs a yes.
