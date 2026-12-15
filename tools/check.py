#!/usr/bin/env python3
"""Check every Dragline row against the rules in POLICY.md.

Reads data/*.tsv, prints one line per refused row, exits 1 if any row is refused.
No network calls, no third-party packages.
"""
import datetime
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

ROW_HEADER = ["identifier", "kind", "category", "source_id", "source_url", "date", "expiry"]
SOURCE_HEADER = ["source_id", "url", "publisher", "published", "read", "licence"]

HOST_RE = re.compile(r"^(?=.{1,253}$)(?!-)([a-z0-9-]{1,63}\.)+(xn--[a-z0-9-]+|[a-z]{2,63})$")
IP_RE = re.compile(r"^\d+(\.\d+){3}$")
CHROMIUM_RE = re.compile(r"^chromium:[a-p]{32}$")
FIREFOX_RE = re.compile(r"^firefox:(\{[0-9a-f-]{36}\}|[A-Za-z0-9._+-]+@[A-Za-z0-9.-]+)$")
CATEGORY_RE = re.compile(r"^[a-z][a-z0-9-]{1,31}$")
HOST_MAX_DAYS = 180
EXT_MAX_DAYS = 365
# The IANA root zone list, kept in the repo so the check makes no network call.
TLDS = {l.strip() for l in (ROOT / "tools" / "tlds.txt").read_text(encoding="utf-8").splitlines()
        if l.strip() and not l.startswith("#")}


def read_tsv(path, header):
    lines = [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    if not lines:
        raise SystemExit("%s is empty" % path.name)
    got = lines[0].split("\t")
    if got[: len(header)] != header:
        raise SystemExit("%s header is %r, want %r first" % (path.name, got, header))
    return [(n, l.split("\t")) for n, l in enumerate(lines[1:], start=2)]


def day(s):
    return datetime.date.fromisoformat(s)


def check_rows(path, kind, sources, today, seen):
    bad = []
    for n, cols in read_tsv(path, ROW_HEADER):
        where = "%s:%d" % (path.name, n)
        if len(cols) < len(ROW_HEADER):
            bad.append("%s too few columns" % where)
            continue
        ident, rkind, cat, sid, surl, date, expiry = cols[:7]
        if rkind != kind:
            bad.append("%s kind %r, want %r" % (where, rkind, kind))
        if kind == "host" and (not HOST_RE.match(ident) or IP_RE.match(ident)):
            bad.append("%s %r is not a lowercase host name" % (where, ident))
        elif kind == "host" and ident.rsplit(".", 1)[-1] not in TLDS:
            bad.append("%s %r does not end in a top-level domain" % (where, ident))
        if kind == "ext-id" and not (CHROMIUM_RE.match(ident) or FIREFOX_RE.match(ident)):
            bad.append("%s %r is not a chromium: or firefox: extension id" % (where, ident))
        if not CATEGORY_RE.match(cat):
            bad.append("%s category %r" % (where, cat))
        if sid not in sources:
            bad.append("%s source %r is not in sources.tsv" % (where, sid))
        elif sources[sid] != surl:
            bad.append("%s source_url differs from sources.tsv" % where)
        try:
            d, e = day(date), day(expiry)
        except ValueError:
            bad.append("%s date or expiry is not YYYY-MM-DD" % where)
            continue
        if d > today:
            bad.append("%s date is in the future" % where)
        if e <= today:
            bad.append("%s expired on %s" % (where, expiry))
        if kind == "host" and (e - d).days > HOST_MAX_DAYS:
            bad.append("%s host expiry is more than %d days after date" % (where, HOST_MAX_DAYS))
        if kind == "ext-id" and (e - today).days > EXT_MAX_DAYS:
            bad.append("%s extension expiry is more than %d days out" % (where, EXT_MAX_DAYS))
        if ident in seen:
            bad.append("%s duplicate of %s" % (where, seen[ident]))
        seen[ident] = where
    return bad


def main():
    today = day(sys.argv[1]) if len(sys.argv) > 1 else datetime.date.today()
    sources = {}
    bad = []
    for n, cols in read_tsv(DATA / "sources.tsv", SOURCE_HEADER):
        if len(cols) < len(SOURCE_HEADER) or not all(c.strip() for c in cols[:6]):
            bad.append("sources.tsv:%d every column is required" % n)
            continue
        if not cols[1].startswith("https://"):
            bad.append("sources.tsv:%d url must be https" % n)
        sources[cols[0]] = cols[1]
    seen = {}
    bad += check_rows(DATA / "hosts.tsv", "host", sources, today, seen)
    bad += check_rows(DATA / "extensions.tsv", "ext-id", sources, today, seen)
    for line in bad:
        print(line)
    print("check: %d refused, %d rows" % (len(bad), len(seen)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
