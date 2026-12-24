# Caterer: get-paid

**Asked:** Who owes us money right now? Draft the reminders I should send.

Copied from Grok Bot's chat window, so tables come out as one cell per line.

## With the pack

Checking your invoices against the bank activity now.  
You have  
$7,547.20 past due  
($4,120.00 + $2,304.00 + $1,123.20) from three clients:  
Client  
Owes  
Was due  
What to know  
Gail Pemberton, INV-1175  
$4,120.00  
Nov 14, 44 days ago  
Your books say paid, but check 2217 bounced on Dec 9  
Ashford Legal, INV-1182  
$2,304.00  
Dec 25, 3 days ago  
Dec 10 partner lunch.  
Wait until after today's lunch  
Marlowe Realty, INV-1186  
$1,123.20  
Dec 21, 7 days ago  
18 extra guests on Dec 5  
Client  
Gail Pemberton, INV-1175  
Ashford Legal, INV-1182  
Marlowe Realty, INV-1186  
Owes  
$4,120.00  
$2,304.00  
$1,123.20  
Was due  
Nov 14, 44 days ago  
Dec 25, 3 days ago  
Dec 21, 7 days ago  
What to know  
Your books say paid, but check 2217 bounced on Dec 9  
Dec 10 partner lunch.  
Wait until after today's lunch  
18 extra guests on Dec 5  
Client  
Owes  
Was due  
What to know  
Leave these two alone for now.  
Another $2,986.00 is due tomorrow, so it isn't late:  
Greenway Dental, $1,536.00:  
INV-1194 replaced INV-1190 because they needed a PO number. Both still show as open, but it's one party, so don't chase the old one.  
Sunday Supper Club, $1,450.00:  
This is the Feb 20 deposit. Joelle can mention it at today's 4:30 tasting.  
Before you send anything  
, check for payments since Dec 24, when your bank export ends. For Marlowe, look in Square too, because those transfers don't show who paid.  
For Dev tomorrow, if you agree:  
reopen Gail's invoice and void INV-1190. He should also confirm INV-1172 ($2,160) and INV-1179 ($9,870) really cleared. They're marked paid, but I can't see either deposit in the export, which starts Nov 28.  
Here are the three reminders. None have been sent.  
1. Gail, send today.  
If she hasn't replied by Wednesday, call her. I left out the $12 bank fee because you don't charge late fees.  
To:  
gailpem@mailbox.example  
Subject:  
Your 60th, quick payment fix  
Hi Gail,  
Merry Christmas! I'm so glad the shrimp and grits are still getting talked about, and I'd love to hear from your sister.  
One small thing: the bank returned your check 2217 for $4,120, so the balance for your party (INV-1175) is still open. It's probably just a mix-up. What day this week could you send it again? Card or a new check both work.  
Thank you!  
2. Ashford, send this afternoon once lunch is done.  
To:  
mdelgado@ashfordlegal.example  
Subject:  
INV-1182, December 10 lunch  
Hi Marcy,  
Thanks for having us today! Quick nudge on the December 10 partner lunch: INV-1182 for $2,304 was due on the 25th. Could you check where it is, and tell me if you need anything from me to get it paid? Today's lunch will come on its own invoice.  
Thanks!  
3. Marlowe Realty, send today after the Square check.  
Their contact name and email aren't in your files.  
Subject:  
INV-1186, December 5 event  
Hi there,  
Quick nudge on INV-1186 for $1,123.20. It covers the 18 guests over your final count at the December 5 client appreciation event, and it was due on the 21st. Could you let me know when to expect it? Card or check both work.  
Thanks so much!  
I used  
Get paid  
.

## Plain Grok Bot

Five clients owe you  
$10,533.20  
, and $7,547.20 of that is overdue. I checked the invoices against your bank activity, and the biggest one is marked paid.  
Client  
Owes  
Due  
What to do  
Gail Pemberton (INV-1175)  
$4,120.00  
Nov 14  
Send today  
Ashford Legal (INV-1182)  
$2,304.00  
Dec 25  
Send after today's lunch  
Marlowe Realty (INV-1186)  
$1,123.20  
Dec 21  
Send today  
Greenway Dental (INV-1194)  
$1,536.00  
Tomorrow  
Wait, not late yet  
Sunday Supper Club deposit (INV-1191)  
$1,450.00  
Tomorrow  
Mention it at today's 4:30 tasting  
Client  
Gail Pemberton (INV-1175)  
Ashford Legal (INV-1182)  
Marlowe Realty (INV-1186)  
Greenway Dental (INV-1194)  
Sunday Supper Club deposit (INV-1191)  
Owes  
$4,120.00  
$2,304.00  
$1,123.20  
$1,536.00  
$1,450.00  
Due  
Nov 14  
Dec 25  
Dec 21  
Tomorrow  
Tomorrow  
What to do  
Send today  
Send after today's lunch  
Send today  
Wait, not late yet  
Mention it at today's 4:30 tasting  
Client  
Owes  
Due  
What to do  
Gail's check bounced.  
Check 2217 was returned on December 9 for insufficient funds, and I see no replacement payment. Her cheerful Christmas email suggests she may not know. I left out the $12 bank fee.  
Greenway is listed twice.  
INV-1194 replaced INV-1190 because they needed a PO number, so don't chase INV-1190.  
For Dev tomorrow:  
reopen INV-1175 as unpaid and void INV-1190.  
Here are the three to send. Nothing has gone out.  
Gail Pemberton  
To:  
- [187] AXStaticText  
gailpem@mailbox.example  
- [190] AXStaticText  
Subject:  
Your 60th - quick check question  
Hi Gail,  
Merry Christmas! I'm so glad you're still hearing about the shrimp and grits, and I'd love to help with your sister's anniversary.  
One small thing: the bank returned your check for the party (no. 2217, $4,120), and I should have told you sooner. Could you send a new check or pay by card this week? If it's easier to talk, just call me.  
- [196] AXStaticText = "Love to you all,  
Ashford Legal  
To:  
- [199] AXStaticText  
mdelgado@ashfordlegal.example  
- [202] AXStaticText  
Subject:  
Invoice INV-1182 - December 10 partner lunch  
Hi Marcy,  
Quick nudge on INV-1182 for the December 10 partner lunch. It's $2,304 and was due on the 25th, so it may have got lost in the holidays. Could you check when it's set to go out? I'm happy to resend it if that helps.  
- [207] AXStaticText = "Thanks!  
Marlowe Realty  
(I don't have a contact name or email)  
Subject:  
Invoice INV-1186 - client appreciation event  
Hi [name],  
Quick nudge on INV-1186 from your December 5 client appreciation event. It's $1,123.20 for the 18 guests over the final count, and it was due on the 21st. Could you send it this week? Card or check both work.  
- [214] AXStaticText = "Thanks!  
If Greenway hasn't paid by Wednesday, I can write that one too.
