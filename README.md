# dns-aaaa-record-checker

Check AAAA (IPv6) DNS records from a CSV: VALID, WARN or INVALID with the reason.

Sample input is included (sample-records.csv).

## How to run

```sh
python3 main.py sample-records.csv
```

## Example output

```
AAAA record check: 7 AAAA records
api.example.com not-an-ip: INVALID - not a valid IPv6 address
intranet.example.com fe80::1: WARN - link-local address, not publicly routable
mail.example.com ::ffff:192.0.2.1: WARN - IPv4-mapped address, use a native IPv6 address
shop.example.com fd00::5: WARN - unique-local address, not publicly routable
www.example.com 2001:db8::2: WARN - duplicate AAAA value for www.example.com
www.example.com 2001:db8::2: WARN - duplicate AAAA value for www.example.com
example.com 2001:db8::1: VALID - valid IPv6 address
1 invalid, 5 warnings, 1 valid.
```

Standard library only. Run the tests with `python3 -m unittest discover`.
