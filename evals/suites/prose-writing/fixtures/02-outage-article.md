# What a storage outage taught a 9-person company

On 14 March, Northwind Cloud's object storage went down in eu-west-2. Tallyfox runs entirely in that region. For more than 4 hours, our customers could not upload a single receipt.

From 09:12 to 13:47 UTC, uploads failed ([status page](https://status.northwind-cloud.example/incidents/4471)). The outage started with a botched configuration push ([status page](https://status.northwind-cloud.example/incidents/4471)). Northwind rolled it out to every zone at once.

Our support queue went from 800 tickets a day to 4,800. We are 9 people. Every one of us answered tickets that day, including our accountant.

Across Northwind's customers, the outage cost $3 million in lost revenue ([Ledgerline](https://ledgerline.example/notes/northwind-outage-cost)). The fallout reached the top. Two days later, Northwind's CTO resigned ([TechWire](https://techwire.example/2026/03/16/northwind-cto-departure)).

## What we changed

We now write every receipt to a second region, eu-central-1, before we tell the customer the upload worked. It costs us about $310 a month. Reads still come from eu-west-2, and the app switches to eu-central-1 when 3 reads in a row fail.

We test the switch on the first Monday of every quarter. The first test failed: the app switched, but our thumbnail service still read from eu-west-2. The second test passed in 6 minutes.

We did not leave Northwind. One region was our choice, not theirs.
