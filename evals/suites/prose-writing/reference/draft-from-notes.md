# The cheapest fix was a calendar

Most of our incidents are self-inflicted. In 2025, 23 of our 31 incidents started within 2 hours of a deploy. We didn't need a new tool to see that. We needed to read our own incident log.

## When, not what

The log told us something more specific. 14 of those 23 incidents followed a deploy after 16:00 or on a Friday.

You may have heard that 70% of incidents start with a change [verify]. Whatever the industry figure is, your own log tells you more about your team.

## What we changed

In January 2026 we introduced a deploy window: Tuesday to Thursday, 10:00 to 15:00. Outside it, a deploy needs a second approver. Security fixes and rollbacks can go out at any time.

The mobile team hated it at first. They ship on release-train days, which the window didn't fit, so we gave them their own: Wednesday, 09:00 to 12:00.

## What happened

From January to June 2026, 6 incidents started within 2 hours of a deploy. In the same months of 2025, 13 did. We kept shipping at about the same pace, around 85 deploys a week, so the drop doesn't come from deploying less.

I can't credit the window alone. In March 2026 we also added canary deploys, and our data can't separate the two.

## What to take away

Before you buy a tool, read your incident log. Ours didn't tell us what was breaking. It told us when.

The best deploy is a boring one on a Tuesday morning.

---

- The 70% figure is marked [verify]: your notes say it might be from DORA, so find the report before publishing, or cut that paragraph.
- I kept the canary deploys next to the results so readers don't credit the window with the whole drop.
