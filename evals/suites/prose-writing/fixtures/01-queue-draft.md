# 1,200 messages nobody read

In this post I want to talk about something that happened to my team last year and what I learned from it. It is a story about a queue.

## The queue nobody owned

For 14 months, our payments service sent failed webhooks to a dead-letter queue. Nobody owned it. 3 teams wrote to it and 0 teams read from it. By the time we looked, it held 1,200 messages, and 37 of them were refunds that customers never got.

We found out because a customer emailed our CEO. That feedback reached my team on a Friday at 5 p.m., which is the worst possible time to learn that you own something. I spent the weekend reading messages one by one. Some were 9 months old. Some were duplicates. Some had already been retried by hand by someone who had since left the company, and nobody had written that down anywhere. Most of them were fine, but 37 were not, and those 37 were the only ones that mattered.

## Boring on purpose

The fix was not clever. We made the DLQ boring on purpose. Every message now has an owner, and the owner is the team that wrote it. An alert fires when a message is older than 2 hours. The alert goes to the owning team's pager, not to a shared channel that 40 people mute.

We also wrote a runbook that passes what I call the 3 a.m. test: someone who has never seen the retry queue can drain it, half asleep, in under 40 minutes. We timed it. The first try took 95 minutes. The third took 32.

This was honestly a game-changing moment for our team.

## What it cost us

It cost us 2 sprints. It cost one engineer about 30% of her time for a quarter. It also cost us the illusion that shared infrastructure owns itself.

What it saved is harder to count. Since the change, the dead-letter queue has never held more than 15 messages, and none has waited more than 3 hours.

In conclusion, unowned queues are a problem, ownership fixes them, and boring is good. If you have a queue that nobody owns, you should give it an owner, make it boring on purpose, and test your runbook at 3 a.m.
