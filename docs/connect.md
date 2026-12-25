# Connect your apps

Start the setup first: it turns on the "Ask first" rules before you connect anything. Then open **Connect apps**, find the app, add it and sign in. Or tell your bot: "Add QuickBooks." We checked this list on December 24, 2026, but haven't signed in to each app.

**Start with three: Gmail or Outlook, your calendar and your books.** (The app called **Email** is different. It gives your bot its own address.)

| You want | Apps in Grok Bot's list |
|---|---|
| Email, calendar, files | Gmail, Google Calendar, Google Drive, Outlook, Slack, Notion, Airtable |
| Books and money | Intuit QuickBooks, FreshBooks, Stripe, Gusto, **Finance** (your bank through Plaid, always read-only) |
| Customers and jobs | HubSpot, HighLevel, Jobber, Monday.com, ClickUp, Salesforce (your admin sets it up) |
| Shop and email lists | Shopify, Klaviyo, Mailchimp |
| Ads and website | Google Ads, Google Analytics, Google Search Console, TikTok for Business |
| Calls, meetings, papers | Quo, RingCentral, Calendly, Fireflies, Docusign (needs a key from your account) |
| Design | Canva |

**Most of these can change things, not only read.** QuickBooks can create and send invoices. So lock each app.

## Lock an app

You need a computer. Open **Connect apps**, click the number of connected apps at the top, choose the app, then **Tools**. Switch off everything that sends, posts, pays, invites, cancels or deletes. If you don't know which ones, ask your bot: "Which tools in Gmail can send or delete? Give me the exact names."

This is stronger than a rule: the app refuses, whichever bot asks. After that, you press send yourself, in Gmail or QuickBooks. The tools you leave on can still create and change things, such as invoices, so keep the "Ask first" rules too.

## Good to know

- **QuickBooks** opened to US companies first, in November 2026, with [no date given for Canada](https://teslanorth.com/2026/11/20/grok-bot-quickbooks-invoices-us/). If yours won't connect, use an export.
- **Jobber** can read your jobs, quotes and invoices and add a client, a request or a quote. It [can't change a job, an invoice or your schedule](https://help.getjobber.com/en/articles/connect-jobber-to-ai-assistants/). Connect it early: it knows which finished jobs were never billed. If you bill from Jobber, make the invoice there yourself, so nobody is billed twice.
- **A long list can come back empty.** When we tested, a reply of more than about 40,000 characters reached the bot blank, with no error. If your bot says there's nothing where you know there's something, tell it: "Ask for one month at a time."

## If your app isn't there

These weren't in the list when we looked: Xero, Wave, Sage, Square, Pipedrive, Housecall Pro, ServiceTitan, Meta Ads, Google Business Profile, Instagram and LinkedIn.

1. **Give it an export,** a file you download from the app. In QuickBooks Online: Settings, Export data. Drop it in the chat, but take out patient details first: your other bots can search that chat.
2. **Use Composio,** from Grok Bot's list. It reaches many more apps through one connection. Add only the app you need. We found no simple switch that makes it read-only, so keep the "Ask first" rules on and never tap **Always allow** for it. Don't use it for patient or client files without checking its privacy terms.

## Turn it off

Open **Connect apps**, choose the app and disconnect it. Then remove Grok Bot's access in the app's own settings too.
