"""check.py refuses a host that does not end in a real top-level domain.

    python3 -I -B -m unittest discover -s tools -p 'test_*.py'
"""
import datetime
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check  # noqa: E402

HEAD = "\t".join(check.ROW_HEADER)


class TldTest(unittest.TestCase):
    def rows(self, *idents):
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "hosts.tsv"
            path.write_text("\n".join([HEAD] + ["%s\thost\ttyposquat\ts1\thttps://r.example\t2026-12-01\t2027-05-01"
                                               % i for i in idents]) + "\n", encoding="utf-8")
            return check.check_rows(path, "host", {"s1": "https://r.example"}, datetime.date(2026, 12, 15), {})

    def test_a_made_up_tld_is_refused(self):
        (line,) = self.rows("casino.atlascore")
        self.assertIn("does not end in a top-level domain", line)

    def test_real_tlds_pass(self):
        self.assertEqual(self.rows("get7zipp.com", "a.b.xyz", "example.xn--p1ai"), [])


if __name__ == "__main__":
    unittest.main()
