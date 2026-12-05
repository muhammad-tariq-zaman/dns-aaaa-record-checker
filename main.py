"""Check AAAA (IPv6) DNS records from a CSV.

Usage: python3 main.py sample-records.csv
The CSV holds: record_name, record_type, record_value. Only AAAA
records are checked; other record types are counted and skipped. An
AAAA value must be a valid IPv6 address:
- an unparseable value is INVALID;
- an IPv4-mapped address (::ffff:a.b.c.d) is a WARN;
- a link-local (fe80::/10) or unique-local (fc00::/7) address is a WARN;
- a value repeated for the same name is a WARN (duplicate);
- anything else is VALID. Problems come first (INVALID, then WARN),
then VALID records.
"""
import argparse
import csv
import ipaddress
import sys
from collections import Counter

UNIQUE_LOCAL = ipaddress.IPv6Network("fc00::/7")


def load_records(path):
    records = []
    skipped = 0
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["record_type"].strip().upper() != "AAAA":
                skipped += 1
                continue
            records.append({
                "name": row["record_name"].strip(),
                "value": row["record_value"].strip(),
            })
    return records, skipped


def check(record, value_counts):
    value = record["value"]
    try:
        address = ipaddress.IPv6Address(value)
    except ValueError:
        return ("INVALID", "not a valid IPv6 address")
    if address.ipv4_mapped is not None:
        return ("WARN", "IPv4-mapped address, use a native IPv6 address")
    if address.is_link_local:
        return ("WARN", "link-local address, not publicly routable")
    if address in UNIQUE_LOCAL:
        return ("WARN", "unique-local address, not publicly routable")
    if value_counts[(record["name"], value)] > 1:
        return ("WARN", f"duplicate AAAA value for {record['name']}")
    return ("VALID", "valid IPv6 address")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", help="DNS records CSV file")
    args = parser.parse_args(argv)
    records, skipped = load_records(args.path)
    value_counts = Counter((r["name"], r["value"]) for r in records)
    results = [(r, *check(r, value_counts)) for r in records]
    order = {"INVALID": 0, "WARN": 1, "VALID": 2}
    results.sort(key=lambda r: (order[r[1]], r[0]["name"], r[0]["value"]))
    print(f"AAAA record check: {len(results)} AAAA records")
    for record, verdict, detail in results:
        print(f"{record['name']} {record['value']}: {verdict} - {detail}")
    counts = {v: sum(1 for _, verdict, _ in results if verdict == v)
              for v in ("INVALID", "WARN", "VALID")}
    print(f"{counts['INVALID']} invalid, {counts['WARN']} warnings, "
          f"{counts['VALID']} valid.")
    if skipped:
        print(f"Skipped {skipped} non-AAAA record(s).", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
