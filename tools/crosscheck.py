#!/usr/bin/env python3
"""Reads the lines of tools/crosscheck.mjs and checks that the Python package answers the same.

    node tools/crosscheck.mjs 2000 | python3 tools/crosscheck.py
"""

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "python" / "src"))

import uae_address_kit as kit  # noqa: E402


def main():
    total = different = 0
    for line in sys.stdin:
        if not line.strip():
            continue
        c = json.loads(line)
        got = getattr(kit, c["fn"])(*c["args"], **(c.get("options") or {}))
        total += 1
        if got != c["out"]:
            different += 1
            if different <= 10:
                print("DIFFERENT", c["fn"], json.dumps(c["args"], ensure_ascii=False)[:300], c.get("options"))
                print("  js:", json.dumps(c["out"], ensure_ascii=False)[:300])
                print("  py:", json.dumps(got, ensure_ascii=False)[:300])
    print("%d calls, %d different answers" % (total, different))
    return 1 if different or not total else 0


if __name__ == "__main__":
    sys.exit(main())
