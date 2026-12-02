# Platform teams and the adoption problem

At the end of the day, the raison d'être of a platform team is adoption, and adoption is precisely what most platform teams fail to achieve, notwithstanding the considerable resources that organizations utilize in standing them up. Our internal developer platform was a case in point: after 6 weeks of evangelism, only 37% of product teams had migrated, and the remaining teams regarded the platform as a fait accompli imposed upon them rather than a product designed for them.

The paradigm shift we needed was to stop treating the platform as infrastructure and start treating it as a product with users, which, heretofore, nobody on the team had seriously contemplated, in no small part because the team's incentives rewarded shipping capabilities rather than moving the needle on usage. We had built a plethora of features (a service template, a deploy pipeline, a secrets manager, and an observability bundle), yet the 14 services that had migrated used, on average, fewer than 2 of them.

Rather than attempting to boil the ocean, we went after the low-hanging fruit: we interviewed the leads of the 12 teams that had not migrated and asked what would make them switch. Their answers were remarkably consistent. They did not want more features; they wanted the existing ones documented, a migration that took an afternoon rather than a sprint, and a named person to ask when something broke.

We addressed all three of those requests within a quarter. We wrote a migration guide, cut the median migration time from 4 days to 5 hours, and put an engineer on a weekly rotation to answer questions. By the end of that quarter, 84% of product teams had migrated, and the platform team's quarterly survey score rose from 2.9 to 4.1 out of 5.

It was, in retrospect, a perfect storm of misaligned incentives, and the lesson, which in hindsight seems almost self-evident, is that a platform that nobody uses is not a platform but merely a cost centre.
