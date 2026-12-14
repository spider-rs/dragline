# Policy

## The bar for a row

- One exact identifier. A host name, or a `chromium:` or `firefox:` extension id. No wildcards, patterns or IP addresses.
- A dated public source that names it. The source goes in `data/sources.tsv` with its URL, publisher, publish date, the date we read it, and what its terms allow.
- Facts only. Dragline stores the identifier and a link. It never copies report text.
- Two keys. `tools/check.py` must pass in CI, and a curator must approve the pull request. Most rows are proposed by a program that reads security teams' public reports. It opens a pull request like anyone else, and a curator approves or closes it.

A lookalike name, a young domain or odd page text may start a review. None of them adds a row by itself.

## Expiry

A host row expires at most 180 days after the source's date, because a domain can lapse and pass to a new owner. An extension row expires at most 365 days out and is then reviewed again. The check refuses expired rows, so nothing stays listed by default.

## Sources we do not use

We do not import rows from lists whose terms forbid commercial use or redistribution, or from lists under licenses that would bind this data, such as GPL. A row may cite a public report. It may not be copied from another blocklist.

## Removal

Anyone can ask to remove a row with the **Remove my site** issue form. If the source no longer supports the row, or the owner shows the host changed hands, the row comes out. Each removal is noted in the changelog.

A backup curator, the program `tools/curate.py`, makes sure every request is answered on time:

- It replies at once with the row, its source and the date it leaves the list.
- It removes the row right away if the name is no longer registered, or if the row would expire within 14 days anyway.
- If no person has answered after 48 hours, it decides: the row stays until its end date, because a dated public report names it, and the request stays open for a person.
- A maintainer can reply `/remove` or `/keep`, and it carries that out.

The program only ever removes rows. It never adds one.

## Conflicts of interest

Spider sells web scraping and residential proxy services, so we hold ourselves to these rules:

- Dragline has no category for VPN, proxy or bandwidth-sharing apps, so a miss on one says nothing about it. If such a category is ever added, it must list Spider's own apps on the same terms as everyone else's.
- Spider's apps get no early or private rows. They read the same public lists, at the same time, as everyone else.
- Spider staff do not propose or approve rows about companies in web data or proxies. An outside curator decides those, or they are declined.
- Every row shows who proposed it and who approved it in the pull request history.

## Privacy

Dragline receives only what people type into an issue. It runs no lookup server and logs no lookups. The list is never built from DNS data, crawl traffic or telemetry from any Spider product.

## Credit

Reporters whose rows land are listed in [CREDITS.md](CREDITS.md). There is no money, no points and no ranking. Regular reporters with verified rows may be invited to curate.
