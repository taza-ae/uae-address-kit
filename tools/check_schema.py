#!/usr/bin/env python3
"""Checks that schema/uae-address.schema.json and the code agree on the test vectors.

Needs the jsonschema package: pip install jsonschema
Every address that validate_address() accepts (as a delivery or as a postal address) must pass
the schema after normalising, and every address it rejects must fail the schema.
"""

import json
import pathlib
import sys

import jsonschema

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python" / "src"))

import uae_address_kit as kit  # noqa: E402


def main():
    schema = json.loads((ROOT / "schema" / "uae-address.schema.json").read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(schema)
    vectors = json.loads((ROOT / "tests" / "vectors.json").read_text(encoding="utf-8"))
    seen = accepted = wrong = 0
    for c in vectors["cases"]:
        if not c["args"] or not isinstance(c["args"][0], dict):
            continue
        given = c["args"][0]
        seen += 1
        by_code = any(kit.validate_address(given, kind=k)["valid"] for k in ("delivery", "postal"))
        by_schema = validator.is_valid(kit.normalize_address(given)["address"])
        accepted += by_code
        if by_code != by_schema:
            wrong += 1
            print("DISAGREE code=%s schema=%s %s" % (by_code, by_schema, json.dumps(given, ensure_ascii=False)[:200]))
    print("%d addresses, %d accepted, %d disagreements between code and schema" % (seen, accepted, wrong))
    return 1 if wrong or not seen else 0


if __name__ == "__main__":
    sys.exit(main())
