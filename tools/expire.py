#!/usr/bin/env python3
"""Drop rows whose expiry has come, and sources no row cites any more.

A row stays on the list only until its expiry date (POLICY.md). check.py
refuses any row whose expiry is today or earlier, so CI runs this first,
every day, and the lists keep rebuilding.

    python3 -I -B tools/expire.py [YYYY-MM-DD]

Each run that removes rows adds a dated line to CHANGELOG.md. The run
prints one summary line. Standard library only.
"""

import datetime
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
TABLES = ("hosts.tsv", "extensions.tsv")


def read(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    return lines[0], [l for l in lines[1:] if l.strip()]


def write(name, header, rows):
    path = os.path.join(DATA, name)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write("\n".join([header] + rows) + "\n")
    os.replace(tmp, path)


def expire(today):
    """-> {table: removed count, "sources": removed count}."""
    removed, cited = {}, set()
    for name in TABLES:
        header, rows = read(name)
        cols = header.split("\t")
        exp, sid = cols.index("expiry"), cols.index("source_id")
        keep = [r for r in rows if r.split("\t")[exp] > today]
        removed[name] = len(rows) - len(keep)
        cited.update(r.split("\t")[sid] for r in keep)
        if removed[name]:
            write(name, header, keep)
    header, sources = read("sources.tsv")
    keep = [s for s in sources if s.split("\t")[0] in cited]
    removed["sources"] = len(sources) - len(keep)
    if removed["sources"]:
        write("sources.tsv", header, keep)
    return removed


def note(today, removed):
    path = os.path.join(ROOT, "CHANGELOG.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    title, _, rest = text.partition("\n\n")
    parts = []
    if removed["hosts.tsv"]:
        parts.append("%d host rows" % removed["hosts.tsv"])
    if removed["extensions.tsv"]:
        parts.append("%d extension rows" % removed["extensions.tsv"])
    line = "## %s, expired\n\n- %s reached their expiry date and left the list." % (today, " and ".join(parts))
    if removed["sources"]:
        n = removed["sources"]
        line += (" The one source no longer cited left with them." if n == 1 else
                 " %d sources no longer cited left with them." % n)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(title + "\n\n" + line + "\n\n" + rest)


def main():
    today = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
    datetime.date.fromisoformat(today)
    removed = expire(today)
    if removed["hosts.tsv"] or removed["extensions.tsv"]:
        note(today, removed)
    print("expire: %d hosts, %d extensions, %d sources removed" % (
        removed["hosts.tsv"], removed["extensions.tsv"], removed["sources"]))


if __name__ == "__main__":
    main()
