#!/usr/bin/env python3
"""Writes PLATFORMS.md from data/platforms.json, so the table and the code cannot drift apart.

    python3 tools/make_docs.py          rewrite PLATFORMS.md
    python3 tools/make_docs.py --check  exit 1 if it is out of date (run in CI)
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python" / "src"))

import uae_address_kit as kit  # noqa: E402

POSTAL = {"absent": "no such field", "hidden": "hidden", "optional": "optional", "required": "**required**"}
EMIRATES = {"list": "built-in list", "none": "free text", "unknown": "not documented"}
KINDS = (("shop", "Shop systems"), ("payment", "Payment systems"), ("library", "Address data and libraries"))
SAMPLE = {
    "recipient": "Sara Ahmed", "phone": "050 123 4567", "emirate": "Dubai", "area": "Al Barsha First",
    "building": "Palm View Tower", "unit": "Flat 1203", "makani": "12345 67890",
}


def render():
    d = json.loads((ROOT / "data" / "platforms.json").read_text(encoding="utf-8"))
    out = [
        "# How shop and payment systems treat a UAE address",
        "",
        "Read on %s from each system's own source code, API specification or documentation; the link in the last" % d["checked"],
        "column is where. Systems change: if one behaves differently now,",
        "[tell us](https://github.com/taza-ae/uae-address-kit/issues/new/choose).",
        "",
        "This file is written by `tools/make_docs.py` from [`data/platforms.json`](data/platforms.json).",
        "",
        "**Send when empty** is what `toPlatform()` / `to_platform()` puts in the postal code field for an address",
        "that has none: nothing, or the stand-in `%s` where the system refuses an empty value." % kit.POSTAL_PLACEHOLDER,
        "",
    ]
    counts = {}
    for p in d["platforms"]:
        counts[p["postal_code"]] = counts.get(p["postal_code"], 0) + 1
    out += [
        "Of %d systems, %d require a postal code for the UAE by default, %d make it optional, and %d hide it or have no such field."
        % (len(d["platforms"]), counts.get("required", 0), counts.get("optional", 0), counts.get("hidden", 0) + counts.get("absent", 0)),
        "",
    ]
    for kind, title in KINDS:
        out += ["## " + title, "", "| System | Postal code | Emirate | Send when empty | What to know | Read in |", "|---|---|---|---|---|---|"]
        for p in d["platforms"]:
            if p["kind"] != kind:
                continue
            src = d["sources"][p["source"]]
            send = "`%s`" % kit.POSTAL_PLACEHOLDER if p["send"] == "placeholder" else "nothing"
            out.append("| %s (`%s`) | %s | %s | %s | %s | [%s](%s) |" % (
                p["name"], p["id"], POSTAL[p["postal_code"]], EMIRATES[p["emirates"]], send, p["note"], src["title"], src["url"]))
        out.append("")
    out += [
        "## Emirate codes that differ between systems",
        "",
        "The kit reads all of these and writes ISO 3166-2.",
        "",
        "| Emirate | ISO 3166-2 | Also found as |",
        "|---|---|---|",
    ]
    for e in kit.emirates():
        also = d["emirate_code_variants"].get(e["iso"], [])
        out.append("| %s | `%s` | %s |" % (e["en"], e["code"], ", ".join("`%s`" % a for a in also) or "none"))
    out += ["", "## Payloads", "", "One made-up address, as each mapper writes it.", "", "```json", json.dumps(SAMPLE, ensure_ascii=False), "```", ""]
    for p in kit.platforms():
        if p["has_payload"]:
            out += ["### %s" % p["name"], "", "```json", json.dumps(kit.to_platform(SAMPLE, p["id"]), ensure_ascii=False, indent=2), "```", ""]
    return "\n".join(out)


def main():
    text = render()
    path = ROOT / "PLATFORMS.md"
    if "--check" in sys.argv:
        if not path.exists() or path.read_text(encoding="utf-8") != text:
            print("PLATFORMS.md is out of date: run tools/make_docs.py")
            return 1
        print("PLATFORMS.md is current")
        return 0
    path.write_text(text, encoding="utf-8")
    print("wrote PLATFORMS.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
