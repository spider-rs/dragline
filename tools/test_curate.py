"""Tests for the backup curator. No network, no GitHub.

    python3 -I -B -m unittest discover -s tools -p 'test_*.py'
"""

import datetime
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import curate  # noqa: E402

NOW = datetime.datetime(2026, 12, 20, 12, 0, tzinfo=datetime.timezone.utc)
ROWS = {
    "get7zipp.com": {"identifier": "get7zipp.com", "kind": "host", "category": "fake-download",
                     "source_id": "s1", "source_url": "https://sec.example.org/r", "date": "2026-12-01",
                     "expiry": "2027-05-20"},
    "old-lure.top": {"identifier": "old-lure.top", "kind": "host", "category": "phishing",
                     "source_id": "s1", "source_url": "https://sec.example.org/r", "date": "2026-07-01",
                     "expiry": "2026-12-28"},
    "chromium:abcdefghijklmnopabcdefghijklmnop": {
        "identifier": "chromium:abcdefghijklmnopabcdefghijklmnop", "kind": "ext-id",
        "category": "bad-extension", "source_id": "s1", "source_url": "https://sec.example.org/r",
        "date": "2026-12-01", "expiry": "2027-11-30"},
}
SOURCES = {"s1": {"source_id": "s1", "publisher": "Sec Team", "published": "2026-12-01"}}


def issue(ident, hours_old=1, comments=()):
    created = (NOW - datetime.timedelta(hours=hours_old)).isoformat().replace("+00:00", "Z")
    return {"number": 7, "title": "Remove: x", "createdAt": created, "comments": list(comments),
            "body": "### Listed host or extension id\n\n%s\n\n### Why it should come out\n\nsold" % ident}


def live(host):
    return True


def bot(step):
    return {"authorAssociation": "NONE", "author": {"login": "github-actions"}, "body": curate.MARK % step}


class IdentifierTest(unittest.TestCase):
    def test_forms_people_type(self):
        self.assertEqual(curate.identifier("https://Get7zipp.com/download?x=1"), "get7zipp.com")
        self.assertEqual(curate.identifier("get7zipp.com."), "get7zipp.com")
        self.assertEqual(curate.identifier("`get7zipp.com`"), "get7zipp.com")
        self.assertEqual(curate.identifier(
            "https://chromewebstore.google.com/detail/x/abcdefghijklmnopabcdefghijklmnop"),
            "chromium:abcdefghijklmnopabcdefghijklmnop")
        self.assertEqual(curate.identifier("abcdefghijklmnopabcdefghijklmnop"),
                         "chromium:abcdefghijklmnopabcdefghijklmnop")

    def test_untrusted_text_never_becomes_an_identifier(self):
        for raw in ("", "please remove my site", "$(rm -rf /).com", "192.0.2.1", "a.b"):
            self.assertIsNone(curate.identifier(raw), raw)


class DecideTest(unittest.TestCase):
    def test_first_reply_shows_the_row(self):
        self.assertEqual(curate.decide(issue("get7zipp.com"), ROWS, NOW, live), ("ack", ""))

    def test_not_listed(self):
        self.assertEqual(curate.decide(issue("fine.example.com"), ROWS, NOW, live), ("not-listed", ""))

    def test_unregistered_name_comes_out(self):
        self.assertEqual(curate.decide(issue("get7zipp.com"), ROWS, NOW, lambda h: False),
                         ("remove", "unregistered"))

    def test_unknown_dns_never_removes(self):
        self.assertEqual(curate.decide(issue("get7zipp.com"), ROWS, NOW, lambda h: None), ("ack", ""))

    def test_row_leaving_soon_comes_out(self):
        self.assertEqual(curate.decide(issue("old-lure.top"), ROWS, NOW, live), ("remove", "expiring"))

    def test_decides_after_48_hours_with_no_person(self):
        r = issue("get7zipp.com", hours_old=49, comments=[bot("ack")])
        self.assertEqual(curate.decide(r, ROWS, NOW, live), ("decide", ""))
        r = issue("get7zipp.com", hours_old=20, comments=[bot("ack")])
        self.assertEqual(curate.decide(r, ROWS, NOW, live), ("none", ""))

    def test_a_person_answering_stops_the_backup(self):
        person = {"authorAssociation": "OWNER", "author": {"login": "curator"}, "body": "Looking."}
        r = issue("get7zipp.com", hours_old=60, comments=[bot("ack"), person])
        self.assertEqual(curate.decide(r, ROWS, NOW, live), ("none", ""))

    def test_maintainer_commands_win_and_others_are_ignored(self):
        owner = {"authorAssociation": "OWNER", "author": {"login": "curator"}, "body": "/remove"}
        stranger = {"authorAssociation": "NONE", "author": {"login": "x"}, "body": "/remove"}
        self.assertEqual(curate.decide(issue("get7zipp.com", comments=[owner]), ROWS, NOW, live),
                         ("remove", "maintainer:curator"))
        self.assertEqual(curate.decide(issue("get7zipp.com", comments=[stranger]), ROWS, NOW, live),
                         ("ack", ""))

    def test_missing_name_asks_once(self):
        r = issue("please take my site off")
        self.assertEqual(curate.decide(r, ROWS, NOW, live), ("ask", ""))
        r["comments"] = [bot("ask")]
        self.assertEqual(curate.decide(r, ROWS, NOW, live), ("none", ""))

    def test_extensions_skip_dns(self):
        def boom(h):
            raise AssertionError("dns read for an extension")
        self.assertEqual(curate.decide(issue("abcdefghijklmnopabcdefghijklmnop"), ROWS, NOW, boom),
                         ("ack", ""))


class MessageTest(unittest.TestCase):
    def test_every_reply_carries_its_marker_and_no_dash_separators(self):
        cases = [("ack", ""), ("decide", ""), ("remove", "unregistered"), ("remove", "expiring"),
                 ("remove", "maintainer:curator"), ("keep", "maintainer:curator")]
        for action, why in cases:
            text = curate.message(action, why, "get7zipp.com", ROWS["get7zipp.com"], SOURCES, 7)
            self.assertIn("<!-- dragline-curator:", text)
            self.assertNotIn("—", text)
            self.assertIn("get7zipp.com", text)


if __name__ == "__main__":
    unittest.main()
