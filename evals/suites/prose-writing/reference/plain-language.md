# Platform teams and the adoption problem

A platform team exists to be used, and that is where most platform teams fail, even when a company spends a lot to set them up. Ours was no different. After 6 weeks of promoting our internal developer platform, only 37% of product teams had moved to it. The other teams saw it as a decision made for them, not a product made for them.

We had to stop treating the platform as infrastructure and start treating it as a product with users. Nobody on the team had really thought of it that way, partly because we were rewarded for shipping features, not for getting people to use them. We had built many features: a service template, a deploy pipeline, a secrets manager, and an observability bundle. Yet the 14 services that had moved used fewer than 2 of them on average.

So we did not try to fix everything at once. We started with the easiest step: we asked the leads of the 12 teams that had not moved what would make them switch. Their answers were almost the same. They did not want more features: they wanted the existing ones documented, a move that took an afternoon instead of a sprint, and a named person to ask when something broke.

We did all three within a quarter. We wrote a migration guide, cut the median migration time from 4 days to 5 hours, and put an engineer on a weekly rotation to answer questions. By the end of that quarter, 84% of product teams had moved, and the platform team's survey score rose from 2.9 to 4.1 out of 5.

Looking back, our incentives pointed the wrong way. A platform that nobody uses is not a platform. It is a cost.

---

- I replaced the idioms and the French phrases with plain words, and split the longest sentences.
