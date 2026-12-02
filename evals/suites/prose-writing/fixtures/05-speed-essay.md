# Machine speed, human speed

Last quarter our coding agents opened 1,140 pull requests. Our reviewers merged 212.

The agents were not the bottleneck. Each one could draft a change in about 9 minutes. Our median review took 2 days, and the queue grew every week. We had built a factory that ran at machine speed and fed it into a process that ran at human speed.

At first we tried to make people faster. We added review rotations, set a 24-hour review target, and wrote a checklist. The median review dropped to a day and a half. The queue kept growing.

Then we tried the opposite: we slowed the agents down. Each agent now works on one change at a time and cannot open a new pull request until the last one is merged or closed. We also asked the agents to write a 3-line summary of the risk at the top of every pull request, so reviewers know where to look.

The queue shrank from 380 open pull requests to 41 in 5 weeks. We merged fewer changes per week, 14 instead of 16, but almost none of them were reverted. Before the change, 1 in 6 merged agent changes was reverted within a month. After it, 1 in 40.

The lesson I keep coming back to is that delivery runs at the speed of its slowest honest step. For us, that step is a person reading a change and deciding they understand it. You can make that step faster, a little. You cannot make it disappear, and every change you push past it is a change nobody really reviewed.

So we stopped measuring how fast the agents write code. We measure how much of it a person can stand behind.
