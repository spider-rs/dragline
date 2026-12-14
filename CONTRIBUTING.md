# Contributing

The easiest way to help is the **Report** issue form. Paste the host or extension id and a link to the public report that names it.

To send a pull request instead:

1. Add the source to `data/sources.tsv` if it is new.
2. Add one row per identifier to `data/hosts.tsv` or `data/extensions.tsv`. The columns are `identifier kind category source_id source_url date expiry`, separated by tabs.
3. Run `python3 tools/check.py`. It must print `0 refused`.
4. Do not edit `dist/`. CI builds it.

Read [POLICY.md](POLICY.md) first. A row without a public source will be declined, however sure you are.

Everyone here follows the [Code of Conduct](CODE_OF_CONDUCT.md).
