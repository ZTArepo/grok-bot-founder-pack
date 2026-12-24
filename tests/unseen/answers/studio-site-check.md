# Studio: site-check

**Asked:** Walk through our website for someone booking their first physio visit. What should we fix?

Copied from Grok Bot's chat window, so tables come out as one cell per line.

## With the pack

Walking through both pages as a first-time physio client now.  
Fix three things, all of which could trip up a first-time physio client.  
I used the  
skill and checked the site against your rules and the May 3 reception card.  
1. Quarry's step-free directions lead to 11 steps  
(  
physio.html  
, line 7)  
The page sends people who need step-free entry to the front doors on Silt, where there are 11 steps and no lift. Replace the line with:  
14 Silt Lane. The front doors on Silt have 11 steps and no lift. For step-free entry, use the level entrance round back off Glaze Court, marked with a yellow arch. It's unlocked throughout appointments.  
2. "Quarry assessment" books Loom  
(  
physio.html  
, line 8)  
The link carries Loom's code, and the scheduler locks the studio from the link. Someone could book Loom, then turn up at Quarry. Replace the line with:  
<  
a  
href  
=  
"https://visit.kiteframe.example/reserve?branch=QY&amp;kind=initial"  
>  
Quarry assessment  
</  
a  
>  
HTML  
3. The home page promises direct billing, which you don't do  
(  
index.html  
, line 7)  
It tells people to bring a benefits card and pay only the balance, so they'd be surprised by the full bill. Replace the physio text with:  
Physio visits are paid in full at the studio. We'll give you a receipt so you can claim from your extended health plan yourself.  
What's fine:  
the other three booking links, Loom's address and level entry, the phone number, and the advice to start with an assessment.  
Have the desk do this today:  
check upcoming Loom assessments booked online, and ask those clients whether they meant Quarry. Tell anyone coming to Quarry about the Glaze Court entrance and paying in full.  
I checked the text and links in your saved copies. I couldn't open the booking pages or see how the site looks on a phone, so click "Quarry assessment" once it's fixed to make sure it shows Quarry. I haven't changed anything on the site.

## Plain Grok Bot

Three things need fixing before anyone else books. A new client who picks Quarry gets told the wrong way to pay, sent to the stairs, and booked at Loom.  
1. Quarry's step-free directions lead to 11 steps (physio page)  
The page says to use the front doors on Silt for step-free entry, but there's no lift there. Replace it with:  
14 Silt Lane. For step-free entry, go round back to the level entrance off Glaze Court, marked with a yellow arch. It's unlocked throughout appointments. The Silt Lane entrance has 11 steps and no lift.  
2. The "Quarry assessment" button books Loom (physio page)  
Its link uses Loom's code, and the scheduler locks the studio, so clients can't correct it there. Change the link to:  
https://visit.kiteframe.example/reserve?branch=QY&kind=initial  
3. The payment promise is wrong (home page)  
It says you direct bill and clients pay just the balance. Replace it with:  
Pay in full at your visit and we'll give you a receipt to claim from your extended health plan yourself.  
Worth clarifying: who needs an assessment (physio page)  
The current line is right for new physio clients, but a gym regular may think it doesn't mean them. I'd use:  
First physio visit? Start with an assessment, even if you already train with us. If you've already seen our physio team for this issue, choose follow-up.  
The rest of the path is fine: the home page link to physio, the phone number, Loom's directions, and the other three booking links all match your desk card.  
If anyone has already booked an assessment through that Quarry button, they're down for Loom. Have the desk check upcoming Loom assessments and confirm which studio each person meant to choose.  
I checked the saved copy of the site against your desk card, so I haven't tested the live scheduler or changed anything. Want me to make these edits in the saved pages?
