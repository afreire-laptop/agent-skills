# The second pager

For 6 months, an agent has read every alert our payments platform raised before any person did. It closed 41% of them without paging anyone. It was wrong 3 times.

I call it the second pager. The first pager is still a person. The agent sits between the alert and that person, and its only job is to answer one question: does a human need to look at this now?

## What it does

When an alert fires, the agent reads the last hour of logs and metrics for the service, checks the deploy history, and compares the alert with the 2,300 incidents in our archive. If the pattern matches a known false alarm, it closes the alert and writes a note explaining why. If it does not, it pages the on-call engineer with a summary of what it found.

It cannot restart services, roll back deploys, or change configuration. We decided that on day 1, and we have not changed our minds.

## The 3 mistakes

All 3 times it closed an alert it should not have, the alert was a new failure that looked like an old false alarm. In the worst case, a certificate renewal failed in the same way a known flaky check fails, and we found out 50 minutes later from a customer.

After that, we added a rule: the agent pages a person for any alert on a service that deployed in the last 2 hours, whatever the pattern says.

## What changed for people

Our on-call engineers were paged 59% as often as before. The pages they did get came with the agent's summary, and our median time to acknowledge dropped from 11 minutes to 4.

The part I did not expect: engineers trust the pages more. When the second pager lets an alert through, it is usually real, so people get up.

The agent is not on call. It decides who gets woken up, and that turns out to be most of the job.
