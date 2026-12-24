# job-to-skill

**Asked:** Every Friday I check who hasn't sent job photos and nag them. Turn that into something you do.

Copied from the screen, so tables can appear twice. The company is made up.

## With the pack

```text
Happy to take that over. I'm checking what your job records show about photos first.
I can take this on, but I need you to walk me through it first. Your job records don't show who sent photos, so I can't check anyone yet.
Tell me about last Friday, step by step:
What did you open first, and where do the photos arrive: texts, JobTrack, a shared folder?
How did you match photos to jobs, and what counts as done? For example, one photo or before and after, and do repairs need them as well as installs?
Who was missing photos, and for which jobs? I'll use your answer to test mine.
What goes wrong? For example, photos with no job number, or jobs that don't need any.
How did you nag them, and do you want to approve each message before it goes out?
Here's my first version:
Step
Who
List the week's finished jobs by tech, without duplicates
Bot, needs access to your job system
Look for photos for each job
Bot, needs access to wherever they arrive
Set aside photos I can't match, rather than blame someone
Bot
(assumed)
Draft one short message per tech, listing only their missing jobs
Bot
Approve the messages
Recheck later and tell you who still hasn't sent them
Bot
(assumed)
Step
List the week's finished jobs by tech, without duplicates
Look for photos for each job
Set aside photos I can't match, rather than blame someone
Draft one short message per tech, listing only their missing jobs
Approve the messages
Recheck later and tell you who still hasn't sent them
Who
Bot, needs access to your job system
Bot, needs access to wherever they arrive
Bot
(assumed)
Bot
Bot
(assumed)
Step
Who
I'd check Saturday through Friday, not Monday through Friday. Last week, 3 of your 14 jobs were on the weekend, so a check on Friday could miss them.
The message would sound like this:
Hi [name], still need photos for [job] and [job]. Can you send them today? Photos before you leave the site. Every time. Dana
Once you answer, I'll test it on last week's jobs, compare it with what you found, and save it. After two good runs, I can offer to do it every Friday.
```

## Plain Grok Bot

```text
Good one to hand over. I'm checking what your files show about photos, then I'll set up the Friday check.
Created routine
The Friday photo check is set up, but it can't tell who's missing photos yet because your files don't record them anywhere.
Where do the techs send their job photos now?
It could be a group text, JobTrack or a shared folder.
Once I can see them, I'll do this every Friday around 2:00 PM Toronto time, while the crew is still working:
Match the week's finished jobs to the photos.
Tell you here who's missing which ones.
Write a short text for each of those techs, like this:
Leo, I'm missing photos for job 5510 from Friday. Can you send them before you head home? Dana
That one's only an example, since I don't know if Leo sent his. You'd send the texts yourself, and I'll flag anyone who misses two checks in a row.
I'll skip public holidays and carry those jobs over. The next two Fridays are Christmas and New Year's Day, so your first report would be January 8. I'll also need a fresh job export by then, because the current one stops at December 20.
```
