import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from collections import Counter
from main import check, load_records


class TestDnsAaaaRecordChecker(unittest.TestCase):
    def no_dupes(self):
        return Counter()

    def test_valid_ipv6(self):
        verdict, _ = check({"name": "example.com", "value": "2001:db8::1"},
                           self.no_dupes())
        self.assertEqual(verdict, "VALID")

    def test_invalid_value(self):
        verdict, detail = check({"name": "api.example.com", "value": "not-an-ip"},
                                self.no_dupes())
        self.assertEqual(verdict, "INVALID")
        self.assertIn("not a valid IPv6 address", detail)

    def test_ipv4_mapped_warns(self):
        verdict, detail = check({"name": "mail.example.com",
                                 "value": "::ffff:192.0.2.1"}, self.no_dupes())
        self.assertEqual(verdict, "WARN")
        self.assertIn("IPv4-mapped", detail)

    def test_link_local_warns(self):
        verdict, detail = check({"name": "intranet.example.com", "value": "fe80::1"},
                                self.no_dupes())
        self.assertEqual(verdict, "WARN")
        self.assertIn("link-local", detail)

    def test_unique_local_warns(self):
        verdict, detail = check({"name": "shop.example.com", "value": "fd00::5"},
                                self.no_dupes())
        self.assertEqual(verdict, "WARN")
        self.assertIn("unique-local", detail)

    def test_duplicate_value_warns(self):
        counts = Counter({("www.example.com", "2001:db8::2"): 2})
        verdict, detail = check({"name": "www.example.com", "value": "2001:db8::2"},
                                counts)
        self.assertEqual(verdict, "WARN")
        self.assertIn("duplicate AAAA value", detail)

    def test_non_aaaa_record_skipped(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("record_name,record_type,record_value\n"
                    "example.com,A,192.0.2.1\nexample.com,AAAA,2001:db8::1\n")
            path = f.name
        records, skipped = load_records(path)
        self.assertEqual(len(records), 1)
        self.assertEqual(skipped, 1)
        os.unlink(path)


if __name__ == "__main__":
    unittest.main()
