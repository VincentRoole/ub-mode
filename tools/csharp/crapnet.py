#!/usr/bin/env python3
"""crapnet - CRAP gate for C#/.NET.

Reads a Cobertura coverage XML report and scores every method as
CRAP = CC * CC * (1 - coverage)^3 + CC, the formula crapper uses.
The Cobertura report carries both inputs per method: the ``complexity``
attribute and ``line-rate``. ``dotnet-coverage collect --output-format
cobertura`` and ``dotnet test --collect:"XPlat Code Coverage"`` both
write them.

Exits 1 when any method reaches the threshold, so it works as a gate:

    python crapnet.py TestResults/<id>/coverage.cobertura.xml
    python crapnet.py cov.cobertura.xml --threshold 10
"""

import argparse
import sys
import xml.etree.ElementTree as ET


def iter_methods(path):
    root = ET.parse(path).getroot()
    for cls in root.iter("class"):
        cname = cls.get("name") or "?"
        fname = cls.get("filename") or ""
        for method in cls.findall("./methods/method"):
            name = method.get("name") or "?"
            try:
                cc = float(method.get("complexity") or 1)
            except ValueError:
                cc = 1.0
            try:
                cov = float(method.get("line-rate") or 0)
            except ValueError:
                cov = 0.0
            yield cname, fname, name, cc, cov


def is_test(cname, fname):
    lowered = (cname + " " + fname).lower()
    return ".tests." in lowered or ".test." in lowered or "tests." in lowered


def main():
    parser = argparse.ArgumentParser(description="CRAP gate for C#/.NET Cobertura reports")
    parser.add_argument("reports", nargs="+", help="Cobertura XML report(s)")
    parser.add_argument(
        "--threshold", type=float, default=10.0, help="fail when CRAP >= threshold (default 10)"
    )
    parser.add_argument("--include-tests", action="store_true", help="score test assemblies too")
    args = parser.parse_args()

    rows = []
    for report in args.reports:
        for cname, fname, name, cc, cov in iter_methods(report):
            if not args.include_tests and is_test(cname, fname):
                continue
            crap = cc * cc * (1.0 - cov) ** 3 + cc
            rows.append((crap, cc, cov, cname, name))

    if not rows:
        print("crapnet: no methods found in the report(s); pass a Cobertura XML with <method> entries")
        return 1

    rows.sort(key=lambda row: row[0], reverse=True)
    failures = 0
    for crap, cc, cov, cname, name in rows:
        mark = "FAIL" if crap >= args.threshold else "ok  "
        if mark == "FAIL":
            failures += 1
        print(f"{mark}  CRAP {crap:7.1f}  CC {cc:4.0f}  cov {cov * 100:5.1f}%  {cname}.{name}")
    print()
    print(f"{failures} of {len(rows)} methods at or above CRAP {args.threshold:g}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
