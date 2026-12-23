"""Replays tests/vectors.json, the test set shared with the JavaScript package."""

import copy
import json
import pathlib
import unittest

import uae_address_kit as kit

VECTORS = json.loads((pathlib.Path(__file__).resolve().parents[2] / "tests" / "vectors.json").read_text(encoding="utf-8"))


class SharedVectors(unittest.TestCase):
    def test_every_case(self):
        self.assertGreater(len(VECTORS["cases"]), 300)
        for c in VECTORS["cases"]:
            fn = getattr(kit, c["fn"])
            args = copy.deepcopy(c["args"])
            options = c.get("options", {})
            with self.subTest(fn=c["fn"], args=str(c["args"])[:120], options=options):
                if c.get("raises"):
                    with self.assertRaises(ValueError):
                        fn(*args, **options)
                else:
                    self.assertEqual(fn(*args, **options), c["out"])

    def test_every_function_has_cases(self):
        seen = {c["fn"] for c in VECTORS["cases"]}
        for name in kit.__all__:
            if callable(getattr(kit, name)):
                self.assertIn(name, seen)

    def test_inputs_are_not_changed(self):
        given = {"emirate": "dubai", "phone": "050 123 4567", "postal_code": "00000"}
        before = dict(given)
        kit.validate_address(given)
        self.assertEqual(given, before)
        listed = kit.areas("Dubai")
        listed[0]["en"] = "changed"
        self.assertNotEqual(kit.areas("Dubai")[0]["en"], "changed")


if __name__ == "__main__":
    unittest.main()
