---
name: reel
description: Use when the owner sends video or phone footage, or wants a reel, clip, TikTok, Short, captions, a script or a shot list.
---

# Reel

Turn raw footage into one vertical reel. `tools/reel.py` in this pack does the cutting on the computer you run on: `/workspace/founder-pack/tools/reel.py` in Grok Bot, or `../../tools/reel.py` from this skill's folder when the pack is installed as a plugin. It sends the footage nowhere else and never changes the original. In Grok Bot that computer is in the cloud, so say so if the footage is sensitive. Run `reel.py ready` first. If speech to text is missing, say it's free and needs about 2 GB (most of it the speech model, downloaded once on the first `words`), and install it after a yes.

1. **Listen and look.** Run `reel.py words FOOTAGE NAMES.txt`, where NAMES.txt holds the business name, staff, places and products from the company profile, one per line. Read all of it, including any "Check" lines, and look at a frame every two seconds.
2. **Choose.** Keep the best take of each point. Cut false starts, repeats, long pauses and talk about filming. Open on the strongest line. Aim for 15 to 45 seconds. Never join pieces so that someone says something they didn't mean.
3. **Protect people.** Cut any customer's name, address, face, plate, home, screen or paperwork, seen or heard, unless the owner says they agreed.
4. **Check the claims.** Cut prices, hours, services or offers that conflict with the company profile or the website, and say so.
5. **Fix the words.** Expect some to be wrong, mostly names, places, trade words and other languages. Correct them in the words file before you cut. A "Check" line from `words` is only a guess; nothing is changed until you edit the file.
6. **Get a yes on the cut:** what stays, what goes and why. In the Northline demo, go straight on. Then run `reel.py cut` and `reel.py check`, with a new file name each time. Fix a FAIL, twice at most. If only the speech check fails and you're sure of the wording, keep it and say so.
7. **Watch the finished reel** at two frames a second. Check that captions are there and right, that no face is cut off, and look again for step 3. The checks can't see any of that.

Hand over the reel, its length, what you cut and why, and a caption. Ask them to watch it through once, reading every caption, before they post. Never call it safe to post, and never post it.

**No footage yet?** Write something they can film alone in ten minutes. One point from something real, two or three true openings under 12 words, 60 to 110 words the way they talk, the useful part in the first ten seconds, one next step at the end, and up to five phone shots with the words for each. Check every claim, price and promise against the company profile.
