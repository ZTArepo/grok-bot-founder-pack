# site-check

**Asked:** Check our website like a customer would. It's the site folder.

Copied from the screen, so tables can appear twice. The company is made up.

## With the pack

```text
Going through it now, starting on the home page the way a customer would.
A customer can't reliably reach you through this site.
Calling, booking and the form each failed when I tried them. I tested the two pages in the folder at phone and desktop size and changed nothing.
Losing you customers now
Tapping the phone number calls a different one.
The page shows 905-555-0119, but the link dials 905-555-0911.
Fix:
"On the home page, make the phone link and the number shown match." Tell them which number is right, because I can't confirm it from the files.
The request form goes nowhere.
I filled it in and clicked Send. Nothing was sent, and no message or error appeared.
Fix:
"Connect the Request a visit form to our inbox, add a required phone field, and show a confirmation after Send. Test that a request arrives."
"Book online" opens an error.
The page it links to,
book.html
, isn't in the folder.
Fix:
"Restore the booking page, or remove the link until it's ready."
The emergency promise contradicts itself.
The top says "Open 24/7 for no-heat emergencies", but the bottom says to leave a voicemail after hours. Aisha's no-heat call on Monday at 5:52 PM went to voicemail.
Fix:
"Make the emergency wording and office hours agree." You'll need to decide which is true.
Wrong or out of date
Service call price:
the Services page says $129, but yours is $149.
Fix:
"Change $129 to $149."
Duct cleaning is listed,
and you don't do it.
Fix:
"Remove duct cleaning."
Services you do offer are missing:
AC, furnace installs, heat pump repair and free replacement quotes.
Fix:
"Add these to the Services page."
The $99 tune-up offer ended November 30.
- [298] AXStaticText
Fix:
"Remove the expired offer."
The copyright says 2023.
- [303] AXStaticText
Fix:
"Update the year."
Worth fixing
Text is tiny on a phone.
- [310] AXStaticText
Fix:
"Add a mobile viewport tag to both pages and stack the form fields."
The team photo is broken.
- [315] AXStaticText
Fix:
"Upload
team.jpg
and add a description."
The Services page has no way to call or book.
- [322] AXStaticText
Fix:
"Add the phone number and a request button."
Page titles are just "Home" and "Services".
- [327] AXStaticText
Fix:
"Add the company name, service and cities to the titles, and write a short search description for each page."
Form boxes have no proper labels.
- [332] AXStaticText
Fix:
"Add a visible label to each field."
What works:
both pages open, the links between them work, and your service area is right.
I only had the files, so I couldn't check the live site or its speed. I'd fix the phone link first. Which number is correct?
```

## Plain Grok Bot

```text
Going through the site's pages and links now.
Right now, a customer could try all three ways of reaching you on the site and fail. I checked this from the page code and didn't open it in a browser or on a phone.
Fix today, because these can lose customers
The phone link dials the wrong number.
The page shows 905-555-0119, but tapping it calls 905-555-0911. I can't tell from your files which is right, so please confirm.
The request form doesn't send.
Someone can fill it in and press Send, but nothing happens and you never hear from them. It also doesn't ask for a phone number.
"Book online" is a dead link.
The booking page isn't in the site folder.
The 24/7 promise doesn't hold up.
The homepage says you're open 24/7 for no-heat emergencies, but the footer says to leave a voicemail after hours. Aisha did that Monday evening, and I see no callback in the log. Either have someone cover those calls or drop the claim.
Fix this week, because the details are wrong
Service call price:
The site says $129, but you charge $149. Until it's fixed, expect customers to hold you to $129.
Duct cleaning:
It's listed as a service, but you don't do it.
Expired offer:
The $99 tune-up special ended November 30 and is still a main heading.
Tidy up when you can
The team photo is missing, so visitors will likely see a broken image.
The Services page leaves out AC and your free replacement quotes, and it has no phone number or booking link.
Neither page is set up for phone screens, so text will probably look tiny.
The copyright says 2023, and the page titles are just "Home" and "Services", which won't help people find you on Google.
If you tell me the right phone number, and whether someone really answers after hours, I can prepare a corrected copy for you to review. The form and online booking would also need somewhere to send requests, so until that's set up I'd replace both with "Call us".
```
