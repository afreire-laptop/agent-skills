notes for blog post: deploy windows

- thesis-ish: most of our incidents are self-inflicted, and the cheapest fix was when we deploy, not how
- someone at a conference said 70% of incidents start with a change. I think it was DORA? need to find the source
- our incident log: 23 of 31 incidents in 2025 started within 2 hours of a deploy
- 14 of those 23 were deploys after 16:00 or on Fridays
- what we did (Jan 2026): deploy window Tue to Thu, 10:00 to 15:00. Outside the window you need a second approver
- exceptions: security fixes and rollbacks, anytime
- pushback: the mobile team hated it at first, they ship on release-train days. we gave them their own window Wed 09:00 to 12:00
- results Jan to Jun 2026: 6 incidents started within 2 hours of a deploy, down from 13 in Jan to Jun 2025
- careful: we also added canary deploys in March 2026, so can't credit the window alone
- deploys per week roughly the same, about 85
- what I want managers to take away: look at your own incident log before buying tools. ours told us when, not what
- maybe end on: the best deploy is a boring one on a Tuesday morning
