# 1,200 messages nobody read

For 14 months, our payments service sent failed webhooks to a dead-letter queue. Nobody owned it. 3 teams wrote to it and 0 teams read from it.

## The queue nobody owned

By the time we looked, the dead-letter queue held 1,200 messages. 37 of them were refunds that customers never got.

We found out because a customer emailed our CEO. The email reached my team on a Friday at 5 p.m., which is the worst possible time to learn that you own something. I spent the weekend reading messages one by one.

Some were 9 months old. Some were duplicates. Some had already been retried by hand by someone who had since left the company, and nobody had written that down. Most were fine, but 37 were not, and those 37 were the only ones that mattered.

## Boring on purpose

The fix was not clever. We made the dead-letter queue boring on purpose. Every message now has an owner: the team that wrote it. An alert fires when a message is older than 2 hours, and it goes to the owning team's pager, not to a shared channel that 40 people mute.

We also wrote a runbook that passes what I call the 3 a.m. test: someone who has never seen the dead-letter queue can drain it, half asleep, in under 40 minutes. We timed it. The first try took 95 minutes. The third took 32.

## What it cost us

It cost us 2 sprints. It cost one engineer about 30% of her time for a quarter. It also cost us the illusion that shared infrastructure owns itself.

What it saved is harder to count. Since the change, the dead-letter queue has never held more than 15 messages, and none has waited more than 3 hours.

If you have a queue that nobody reads, give it an owner. Then make it boring on purpose, and time your runbook at 3 a.m.

---

- I cut the opening line and the closing summary, and moved the 14 months and the 3 teams up so the post opens on facts.
- "DLQ" and "retry queue" are now "dead-letter queue" throughout; if the retry queue is a different queue, change the runbook paragraph back.
- I removed "This was honestly a game-changing moment for our team"; the drop from 95 to 32 minutes makes the point.
