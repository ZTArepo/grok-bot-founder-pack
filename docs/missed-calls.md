# Catch missed calls

Grok Bot can't answer your phone or send texts by itself. Your phone service does that part. The bot does the follow-up.

**You need** a business phone service that texts back missed callers and emails you when a call is missed. We wrote this for [Quo](https://www.quo.com/pricing) (it used to be OpenPhone), from its help pages. We haven't run it with a live number. RingCentral and others have similar settings.

1. **In the phone service,** set your business hours and an automatic text for missed calls. For example: "Automated text from [business]. Sorry we missed you. Reply here and a person will get back to you by [time]. If it's an emergency, call [number]."
2. **Give your bot an email address.** Tell it: "Get yourself an email address."
3. **In the phone service,** send missed call and voicemail alerts to that address.
4. **Tell your bot:** "When a missed call email arrives from [the phone service's address], find out who it is and what they last asked for. Draft a reply and a call script. Send nothing." Name the exact sender, so that nobody else's email can start it.
5. **Test it.** Call your own number after hours, and check the text, the email and the draft.

**An AI that answers the call** is a separate paid add-on in most phone services. If you use one, it should say it's an assistant, say it's AI when asked, always offer a person, send emergencies to a real number, and book only open slots.

**The rules, in short.** Before you text people in the US, your phone service will ask you to register, which can take time. If you record calls, tell people first and say why. About a dozen US states, including California and Florida, need everyone's agreement, and Canadian privacy rules need you to tell them the purpose. Don't let an AI voice call people who haven't agreed to it. Check with a lawyer for your area.
