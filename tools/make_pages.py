#!/usr/bin/env python3
"""Write js/README.md and python/README.md, the pages npm and PyPI show, from README.md and data/platforms.json.

    python3 tools/make_pages.py          rewrite both pages
    python3 tools/make_pages.py --check  exit 1 if a page is out of date (run in CI)

Those sites show the page away from the repository, so every address is made absolute, and each page
keeps the examples and the function names of its own language.
"""

import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
HOME = "https://github.com/taza-ae/uae-address-kit"
RAW = "https://raw.githubusercontent.com/taza-ae/uae-address-kit/main/"

USE = {
    "js": """## Use it

```js
import { validateAddress, formatAddress, toPlatform, findArea, areas, formFields, postalCodeFor } from "uae-address-kit";

const { valid, errors, address } = validateAddress({
  recipient: "Sara Ahmed", phone: "050 123 4567", emirate: "Dubai",
  area: "JVC", building: "Palm View Tower", unit: "Flat 1203", postal_code: "00000",
});
// valid: true; address.area: "Jumeirah Village Circle"; address.phone: "+971501234567"; address.postal_code: ""

formatAddress(address);          // ["Sara Ahmed", "Flat 1203, Palm View Tower", "Jumeirah Village Circle", "Dubai", "United Arab Emirates"]
toPlatform(address, "stripe");   // { name, phone, address: { line1, line2, city, state, country } }: no postal_code
toPlatform(address, "tabby");    // { city, address, zip: "00000" }: Tabby refuses an empty zip
postalCodeFor("paytabs");        // "00000": what to put when the address has no postal code

findArea("JLT", "Dubai").name;             // "Jumeirah Lake Towers"
findArea("البرشاء الأولى", "دبي").en;        // "Al Barsha First"
areas("Sharjah");                          // [{ en, ar }, ...] to suggest from
formFields({ lang: "ar", emirate: "AE-DU" }); // labels, hints, autocomplete, input types, direction
```""",
    "python": """## Use it

```python
from uae_address_kit import validate_address, format_address, to_platform, find_area, areas, form_fields, postal_code_for

result = validate_address({
    "recipient": "Sara Ahmed", "phone": "050 123 4567", "emirate": "Dubai",
    "area": "JVC", "building": "Palm View Tower", "unit": "Flat 1203", "postal_code": "00000",
})
address = result["address"]
result["valid"], address["area"], address["phone"], address["postal_code"]
# (True, 'Jumeirah Village Circle', '+971501234567', '')

format_address(address)          # ['Sara Ahmed', 'Flat 1203, Palm View Tower', 'Jumeirah Village Circle', 'Dubai', 'United Arab Emirates']
to_platform(address, "stripe")   # {'name', 'phone', 'address': {'line1', 'line2', 'city', 'state', 'country'}}: no postal_code
to_platform(address, "tabby")    # {'city', 'address', 'zip': '00000'}: Tabby refuses an empty zip
postal_code_for("paytabs")       # '00000': what to put when the address has no postal code

find_area("JLT", "Dubai")["name"]              # 'Jumeirah Lake Towers'
find_area("البرشاء الأولى", "دبي")["en"]          # 'Al Barsha First'
areas("Sharjah")                               # [{'en', 'ar'}, ...] to suggest from
form_fields(lang="ar", emirate="AE-DU")        # labels, hints, autocomplete, input types, direction
```""",
}


def section(text, title):
    found = re.search(r"(?ms)^## %s\n(.*?)(?=^## |\Z)" % re.escape(title), text)
    if not found:
        sys.exit("README.md has no section %r" % title)
    return "## %s\n%s" % (title, found.group(1).rstrip() + "\n")


def absolute(text):
    text = re.sub(r'(src|srcset)="(?!https?:)([^"]+)"', lambda m: '%s="%s%s"' % (m.group(1), RAW, m.group(2)), text)
    text = re.sub(r"\]\(#([^)]+)\)", r"](%s#\1)" % HOME, text)
    return re.sub(r"\]\((?!https?:|mailto:)([^)]+)\)",
                  lambda m: "](%s/%s/main/%s)" % (HOME, "tree" if m.group(1).endswith("/") else "blob", m.group(1).rstrip("/")), text)


def systems():
    d = json.loads((ROOT / "data" / "platforms.json").read_text(encoding="utf-8"))
    words = {"absent": "no such field", "hidden": "hidden", "optional": "optional", "required": "**required**"}
    rows = ["| System | Postal code for the UAE | Send when there is none | Payload |", "|---|---|---|---|"]
    for p in d["platforms"]:
        if p["kind"] in ("shop", "payment") or p.get("payload"):
            rows.append("| %s | %s | %s | %s |" % (
                p["name"], words[p["postal_code"]], "`00000`" if p["send"] == "placeholder" else "nothing",
                "`%s`" % p["id"] if p.get("payload") else ""))
    return ("## What each shop and payment system does with it\n\n" + "\n".join(rows)
            + "\n\nThe reading behind each line, with its source: [PLATFORMS.md](PLATFORMS.md).\n")


def page(language):
    full = (ROOT / "README.md").read_text(encoding="utf-8")
    cover = full[:full.index("# uae-address-kit")]
    intro = re.search(r"(?ms)^# uae-address-kit.*?\n\n(?:\[!\[DOI\][^\n]*\n\n)?(.*?)\n\n", full).group(1)
    npm = language == "js"
    install = "```bash\n%s install uae-address-kit\n```" % ("npm" if npm else "pip")
    needs = "Node 18 or newer, or any modern browser. TypeScript types included." if npm else "Python 3.9 or newer, typed."
    twin = "Python twin: `pip install uae-address-kit`" if npm else "JavaScript twin: `npm install uae-address-kit`"
    parts = [cover.rstrip(), "",
             "# uae-address-kit: UAE addresses for checkout and sign-up forms, in %s" % ("JavaScript" if npm else "Python"), "",
             intro, "",
             "**[Repository](%s)** · [Try the form](https://taza-ae.github.io/uae-address-kit/) · [Guide](GUIDE.md) · [Sources](SOURCES.md) · [Open the map of Dubai homes](https://taza.ae/?utm_source=github&utm_medium=referral&utm_campaign=uae-address-kit&utm_content=readme)" % HOME,
             "", install, "", needs + " " + twin + ", with the same functions and the same answers.", "", USE[language], "",
             section(full, "Three things forms get wrong"), systems(), section(full, "How it was checked"), section(full, "FAQ"),
             section(full, "More open data from Taza"), section(full, "How to credit")]
    return absolute("\n".join(parts)).replace(
        "utm_source=github&", "utm_source=%s&" % ("npm" if npm else "pypi")).rstrip() + "\n"


def problems():
    """What the texts and the data disagree about."""
    out = []
    full = (ROOT / "README.md").read_text(encoding="utf-8")
    cases = len(json.loads((ROOT / "tests" / "vectors.json").read_text(encoding="utf-8"))["cases"])

    def rows(name):
        with (ROOT / "data" / "areas" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
            return len(list(csv.DictReader(f)))
    common = rows("dubai-common")
    total = common + sum(rows(n) for n in ("abu-dhabi", "dubai", "sharjah", "ajman", "umm-al-quwain", "ras-al-khaimah", "fujairah"))
    for said, what in (("%d shared test cases" % cases, "README.md"), ("%d area names" % total, "README.md"), ("%d names in everyday use" % common, "README.md"),
                       ("%d area names" % total, "CITATION.cff"), ("%d area names" % total, ".zenodo.json")):
        if said not in (ROOT / what).read_text(encoding="utf-8"):
            out.append("%s should say %r" % (what, said))
    versions = {name: re.search(pattern, (ROOT / name).read_text(encoding="utf-8")).group(1) for name, pattern in {
        "js/package.json": r'"version": "([^"]+)"', "js/src/index.js": r'VERSION = "([^"]+)"',
        "python/pyproject.toml": r'(?m)^version = "([^"]+)"', "python/src/uae_address_kit/__init__.py": r'__version__ = "([^"]+)"',
        "CITATION.cff": r'(?m)^version: "([^"]+)"', "CHANGELOG.md": r"(?m)^## ([\d.]+)"}.items()}
    if len(set(versions.values())) != 1:
        out.append("version numbers differ: %s" % versions)
    for path in re.findall(r"\]\((?!https?:|mailto:|#)([^)]+)\)", full):
        if not (ROOT / path).exists():
            out.append("README.md links to %s, which is not here" % path)
    return out


def main():
    want = {ROOT / "js" / "README.md": page("js"), ROOT / "python" / "README.md": page("python")}
    if "--check" in sys.argv:
        bad = problems() + ["%s is out of date, run tools/make_pages.py" % p.relative_to(ROOT) for p, t in want.items()
                            if p.read_text(encoding="utf-8") != t]
        print("\n".join(bad) or "the npm and PyPI pages are current")
        return 1 if bad else 0
    for p, t in want.items():
        p.write_text(t, encoding="utf-8")
        print("wrote", p.relative_to(ROOT), len(t))
    return 0


if __name__ == "__main__":
    sys.exit(main())
