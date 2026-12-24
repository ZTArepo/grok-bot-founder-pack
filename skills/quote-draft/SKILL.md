---
name: quote-draft
description: Use to price a request, or write a quote, estimate or proposal.
---

# Quote draft

Prices come from the owner's price list, never from you. `tools/quote.py` in this pack does the sums: `/workspace/founder-pack/tools/quote.py` in Grok Bot, or `../../tools/quote.py` from this skill's folder in a plugin install.

1. Read the whole request, with its attachments and any earlier emails. List what they want, how much, where and by when. Check the customer's account and past quotes.
2. Find each item with `quote.py lines`. If it isn't in the list, mark it `ask`. Don't use a close match without saying so.
3. Look at two or three similar past quotes for things this one forgot: delivery, setup, disposal, permits, travel.
4. Run `quote.py build`, then `quote.py verify`. A refusal is right until the owner says otherwise. Don't work around it.

Show the total, what it includes and leaves out, what you still need to ask, and anything that breaks the owner's rules on discount, deposit or date. Then the quote and the email to go with it. Sending it needs a yes.
