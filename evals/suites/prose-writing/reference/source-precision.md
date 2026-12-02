# What a storage outage taught a 9-person company

On 14 March, Northwind Cloud's object storage went down in eu-west-2. Tallyfox runs entirely in that region. For more than 4 hours, our customers could not upload a single receipt.

From 09:12 to 13:47 UTC, uploads failed ([status page](https://status.northwind-cloud.example/incidents/4471)). The outage started with a botched configuration push ([post-incident review](https://northwind-cloud.example/blog/march-14-postmortem)). Northwind rolled it out to every zone in the region at once, instead of one zone at a time as its own process requires.

On the day of the outage, our support queue peaked at 4,800 tickets, against an average of 800 a day for the rest of March. We are 9 people. Every one of us answered tickets that day, including our accountant.

Across Northwind's customers, analysts estimate the outage cost roughly $3 million in lost revenue, extrapolating from a survey of 42 customers ([Ledgerline](https://ledgerline.example/notes/northwind-outage-cost)).

## What we changed

We now write every receipt to a second region, eu-central-1, before we tell the customer the upload worked. It costs us about $310 a month. Reads still come from eu-west-2, and the app switches to eu-central-1 when 3 reads in a row fail.

We test the switch on the first Monday of every quarter. The first test failed: the app switched, but our thumbnail service still read from eu-west-2. The second test passed in 6 minutes.

We did not leave Northwind. One region was our choice, not theirs.

---

- The status page doesn't name a cause, so the configuration claim now links to Northwind's post-incident review; the status page stays on the time window.
- I cut the CTO's departure: TechWire says it was agreed in January and Northwind didn't connect it to the outage, so placing it after the outage implied a cause no source states.
- 4,800 is now the peak day against the March average, and $3 million is Ledgerline's estimate, as its note says.
