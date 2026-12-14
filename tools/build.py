#!/usr/bin/env python3
"""Build the published Dragline lists from data/*.tsv into dist/.

Outputs:
  dist/hosts.txt       hosts format (0.0.0.0 host), for Pi-hole and hosts files
  dist/domains.txt     one host per line
  dist/adblock.txt     ||host^ rules, for uBlock Origin and AdGuard
  dist/rpz.txt         a DNS response policy zone
  dist/extensions.txt  one extension id per line
  dist/dragline.json   every row with its source, for tools that want provenance

Run tools/check.py first. No network calls, no third-party packages.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DIST = ROOT / "dist"
HEADER = "Dragline: https://github.com/spider-rs/dragline (CC0-1.0). Every row is cited; see dragline.json."


def rows(name):
    lines = [l for l in (DATA / name).read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]
    head = lines[0].split("\t")
    return [dict(zip(head, l.split("\t"))) for l in lines[1:]]


def write(name, body):
    tmp = DIST / (name + ".tmp")
    tmp.write_text(body, encoding="utf-8")
    tmp.replace(DIST / name)


def main():
    DIST.mkdir(exist_ok=True)
    sources = {s["source_id"]: s for s in rows("sources.tsv")}
    hosts = sorted(rows("hosts.tsv"), key=lambda r: r["identifier"])
    exts = sorted(rows("extensions.tsv"), key=lambda r: r["identifier"])
    names = [r["identifier"] for r in hosts]

    write("hosts.txt", "# %s\n" % HEADER + "".join("0.0.0.0 %s\n" % h for h in names))
    write("domains.txt", "# %s\n" % HEADER + "".join("%s\n" % h for h in names))
    write("adblock.txt", "! Title: Dragline\n! %s\n" % HEADER + "".join("||%s^\n" % h for h in names))
    rpz = ["$TTL 300", "@ SOA localhost. root.localhost. 1 3600 600 86400 300", "  NS localhost.", "; %s" % HEADER]
    rpz += ["%s CNAME .\n*.%s CNAME ." % (h, h) for h in names]
    write("rpz.txt", "\n".join(rpz) + "\n")
    write("extensions.txt", "# %s\n" % HEADER + "".join("%s\n" % r["identifier"] for r in exts))
    doc = {
        "name": "Dragline",
        "license": "CC0-1.0",
        "homepage": "https://github.com/spider-rs/dragline",
        "sources": list(sources.values()),
        "hosts": hosts,
        "extensions": exts,
    }
    write("dragline.json", json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    print("build: %d hosts, %d extensions" % (len(hosts), len(exts)))


if __name__ == "__main__":
    main()
