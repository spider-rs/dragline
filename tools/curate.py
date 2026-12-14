#!/usr/bin/env python3
"""Dragline's backup curator. Answers every removal request on time.

Runs in GitHub Actions on each new request, each comment and once an hour
(.github/workflows/curate.yml). For each open removal request it does one
thing, in this order:

  1. A maintainer wrote /remove or /keep: do that.
  2. No exact listed name in the request: ask for it.
  3. The name is not on the list: say so and close.
  4. The host's name is no longer registered (NXDOMAIN on a public
     DNS-over-HTTPS resolver), or the row leaves within 14 days anyway:
     remove it now and close.
  5. Not answered yet: reply with the row, its source and its end date.
  6. 48 hours with no maintainer: decide. The row stays, because a dated
     public report names it; the reply says until when, and how to get it
     out sooner. The request stays open for a person.

It removes rows, never adds them. Adding a row still takes the check and a
curator's approval (POLICY.md). Issue text is untrusted: only an identifier
that matches Dragline's own formats is ever used, and nothing runs in a shell.

    python3 tools/curate.py            act
    CURATE_DRY=1 python3 tools/curate.py   print what it would do
"""

import datetime
import json
import os
import re
import subprocess
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
REPO = os.environ.get("GITHUB_REPOSITORY", "spider-rs/dragline")
MAINTAINERS = {"OWNER", "MEMBER", "COLLABORATOR"}
SOON_DAYS = 14
DECIDE_HOURS = 48
MARK = "<!-- dragline-curator:%s -->"
DOH = "https://dns.google/resolve?type=A&name="

HOST_RE = re.compile(r"^(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,24}$")
CHROME_RE = re.compile(r"(?<![a-p])([a-p]{32})(?![a-p])")
FIREFOX_RE = re.compile(r"^firefox:[a-z0-9@._{}-]{3,80}$")
FIELD_RE = re.compile(r"###\s*Listed host or extension id\s*\n+\s*(.+)", re.I)


# ------------------------------------------------------------------ reading

def identifier(raw):
    """-> an identifier in Dragline's own format, or None."""
    s = (raw or "").strip().strip("`'\"<>").lower()
    if s.startswith("firefox:"):
        return s if FIREFOX_RE.match(s) else None
    m = CHROME_RE.search(s)
    if m and ("chrome" in s or "chromium" in s or len(s) == 32):
        return "chromium:" + m.group(1)
    s = re.sub(r"^[a-z][a-z0-9+.-]*://", "", s)
    s = re.split(r"[/?#:\s]", s, maxsplit=1)[0].rstrip(".")
    return s if HOST_RE.match(s) else None


def requested(issue):
    m = FIELD_RE.search(issue.get("body") or "")
    if m:
        return identifier(m.group(1))
    title = issue.get("title") or ""
    return identifier(title.split(":", 1)[1]) if ":" in title else None


def load_rows():
    rows = {}
    for name in ("hosts.tsv", "extensions.tsv"):
        with open(os.path.join(DATA, name), encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        cols = lines[0].split("\t")
        for line in lines[1:]:
            if line.strip():
                row = dict(zip(cols, line.split("\t")))
                rows[row["identifier"]] = row
    sources = {}
    with open(os.path.join(DATA, "sources.tsv"), encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    cols = lines[0].split("\t")
    for line in lines[1:]:
        if line.strip():
            s = dict(zip(cols, line.split("\t")))
            sources[s["source_id"]] = s
    return rows, sources


def registered(host):
    """True, False (NXDOMAIN), or None when unknown. Never connects to the host."""
    try:
        with urllib.request.urlopen(DOH + host, timeout=20) as resp:
            status = json.loads(resp.read().decode()).get("Status")
    except Exception:  # noqa: BLE001 - unknown never removes a row
        return None
    return False if status == 3 else True if status in (0, 2) else None


# ------------------------------------------------------------------ deciding

def command(comments):
    """The newest /remove or /keep from a maintainer, with who wrote it."""
    for c in reversed(comments):
        if c.get("authorAssociation") in MAINTAINERS:
            m = re.search(r"(?m)^\s*/(remove|keep)\b", c.get("body") or "")
            if m:
                return m.group(1), (c.get("author") or {}).get("login", "a maintainer")
    return None, None


def said(comments, step):
    return any((MARK % step) in (c.get("body") or "") for c in comments)


def decide(issue, rows, now, dns=registered):
    """-> (action, why) for one open request. Actions: remove, keep, ack,
    decide, ask, not-listed, none."""
    comments = issue.get("comments") or []
    ident = requested(issue)
    verb, who = command(comments)
    if verb and ident in rows:
        return verb, "maintainer:" + who
    if ident is None:
        return ("none", "") if said(comments, "ask") else ("ask", "")
    row = rows.get(ident)
    if row is None:
        return "not-listed", ""
    if row.get("kind") == "host" and dns(ident) is False:
        return "remove", "unregistered"
    expiry = datetime.date.fromisoformat(row["expiry"])
    if (expiry - now.date()).days <= SOON_DAYS:
        return "remove", "expiring"
    if not said(comments, "ack"):
        return "ack", ""
    opened = datetime.datetime.fromisoformat(issue["createdAt"].replace("Z", "+00:00"))
    human = any(c.get("authorAssociation") in MAINTAINERS for c in comments)
    if not human and not said(comments, "decide") and now - opened >= datetime.timedelta(hours=DECIDE_HOURS):
        return "decide", ""
    return "none", ""


# ------------------------------------------------------------------ writing

def row_table(ident, row, sources, left=None):
    src = sources.get(row["source_id"], {})
    when = src.get("published") or row.get("date", "")
    last = ("| Left the list | %s |" % left if left else
            "| Leaves the list | %s at the latest |" % row["expiry"])
    return ("| | |\n|---|---|\n| Listed | `%s` |\n| Category | %s |\n| Source | [%s, %s](%s) |\n%s"
            % (ident, row["category"], src.get("publisher", row["source_id"]), when,
               row["source_url"], last))


def message(action, why, ident, row, sources, number):
    if action == "ask":
        return ("I could not find a listed name in this request. Edit the issue so its first field "
                "holds the exact host or extension id, for example `example-login.top`, and I will "
                "look again." + "\n\n" + MARK % "ask")
    if action == "not-listed":
        return ("`%s` is not on Dragline, so there is nothing to remove. If a blocker still stops it, "
                "the block comes from another list. The blocker's log usually names which one."
                % ident + "\n\n" + MARK % "done")
    table = row_table(ident, row, sources)
    if action == "remove":
        lead = {
            "unregistered": "Removed. `%s` is no longer a registered name, so the row blocked nothing." % ident,
            "expiring": "Removed. The row was due to leave the list on %s, so it comes out now." % row["expiry"],
        }.get(why, "Removed by @%s." % why.split(":", 1)[-1])
        table = row_table(ident, row, sources, left=datetime.date.today().isoformat())
        return (lead + "\n\n" + table + "\n\nThe lists rebuild in a few minutes. Resolvers and blockers "
                "that cache them catch up within a day. The removal is in the changelog.\n\n"
                + MARK % "done")
    if action == "ack":
        return ("Thanks for writing in. Here is the row.\n\n" + table + "\n\nA curator decides within "
                "72 hours. If the domain changed hands, a link that shows it, such as the new owner's "
                "site or a registry record, speeds this up.\n\n" + MARK % "ack")
    if action == "decide":
        return ("Decision: the row stays for now. A dated public report names `%s`, and no curator has "
                "found that report wrong. The row leaves the list on %s at the latest.\n\nTo get it out "
                "sooner, reply with a link showing the domain changed hands, or a correction from the "
                "publisher. A person will look again." % (ident, row["expiry"]) + "\n\n" + MARK % "decide")
    if action == "keep":
        return ("Decision by @%s: the row stays. It leaves the list on %s at the latest.\n\n%s\n\n%s"
                % (why.split(":", 1)[-1], row["expiry"], table, MARK % "done"))
    raise ValueError(action)


def remove_row(ident, number, why, today):
    """Drop one row and any source left uncited; note it in the changelog."""
    cited = set()
    for name in ("hosts.tsv", "extensions.tsv"):
        path = os.path.join(DATA, name)
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().splitlines()
        keep = [lines[0]] + [l for l in lines[1:] if l.strip() and l.split("\t")[0] != ident]
        cited.update(l.split("\t")[3] for l in keep[1:])
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(keep) + "\n")
    path = os.path.join(DATA, "sources.tsv")
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join([lines[0]] + [l for l in lines[1:] if l.split("\t")[0] in cited]) + "\n")
    reason = {"unregistered": "the name is no longer registered",
              "expiring": "it was due to expire within %d days" % SOON_DAYS}.get(
                  why, "a maintainer decided to remove it")
    path = os.path.join(ROOT, "CHANGELOG.md")
    with open(path, encoding="utf-8") as fh:
        title, _, rest = fh.read().partition("\n\n")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("%s\n\n## %s, removed on request\n\n- `%s` (#%d): %s.\n\n%s"
                 % (title, today, ident, number, reason, rest))


# ------------------------------------------------------------------ GitHub

def gh(*args):
    return subprocess.run(["gh"] + list(args), capture_output=True, text=True, check=True,
                          stdin=subprocess.DEVNULL).stdout


def open_requests():
    fields = "number,title,body,createdAt,comments,labels"
    issues = json.loads(gh("issue", "list", "--repo", REPO, "--state", "open", "--limit", "200",
                           "--json", fields))
    return [i for i in issues
            if any(l["name"] == "remove" for l in i.get("labels", []))
            or (i.get("title") or "").lower().startswith("remove:")]


def publish(idents, numbers):
    """Check, rebuild and push the removals as one commit."""
    for step in (["tools/check.py"], ["tools/build.py"]):
        subprocess.run([sys.executable, "-I", "-B"] + step, cwd=ROOT, check=True)
    git = ["git", "-C", ROOT]
    subprocess.run(git + ["config", "user.name", "dragline-bot"], check=True)
    subprocess.run(git + ["config", "user.email", "dragline-bot@users.noreply.github.com"], check=True)
    subprocess.run(git + ["add", "data", "dist", "CHANGELOG.md"], check=True)
    msg = "Remove %s on request (%s)" % (", ".join(idents), ", ".join("#%d" % n for n in numbers))
    subprocess.run(git + ["commit", "-q", "-m", msg], check=True)
    subprocess.run(git + ["push", "-q"], check=True)
    for name in os.listdir(os.path.join(ROOT, "dist")):
        try:
            urllib.request.urlopen("https://purge.jsdelivr.net/gh/%s@main/dist/%s" % (REPO, name), timeout=20)
        except Exception:  # noqa: BLE001 - the CDN catches up on its own within a day
            pass


def main():
    dry = bool(os.environ.get("CURATE_DRY"))
    now = datetime.datetime.now(datetime.timezone.utc)
    rows, sources = load_rows()
    plans = []
    requests = open_requests()
    for issue in requests:
        action, why = decide(issue, rows, now)
        ident = requested(issue)
        print("#%d %s %s %s" % (issue["number"], ident, action, why))
        if action != "none":
            plans.append((issue, action, why, ident, rows.get(ident)))
    if dry:
        print("curate: %d requests, %d would get a reply (dry run)" % (len(requests), len(plans)))
        return 0
    removals = [p for p in plans if p[1] == "remove"]
    for issue, _a, why, ident, _r in removals:
        remove_row(ident, issue["number"], why, now.date().isoformat())
    if removals:
        publish([p[3] for p in removals], [p[0]["number"] for p in removals])
    labels = {"remove": "removed", "keep": "kept", "not-listed": "not-listed", "ask": "needs-info",
              "decide": "needs-curator"}
    for issue, action, why, ident, row in plans:
        n = str(issue["number"])
        gh("issue", "comment", n, "--repo", REPO, "--body",
           message(action, why, ident, row, sources, issue["number"]))
        if action in labels:
            gh("issue", "edit", n, "--repo", REPO, "--add-label", labels[action])
        if action in ("remove", "keep", "not-listed"):
            gh("issue", "close", n, "--repo", REPO)
    print("curate: %d requests, %d replies, %d removed" % (len(requests), len(plans), len(removals)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
