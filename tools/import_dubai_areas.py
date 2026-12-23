#!/usr/bin/env python3
"""Write data/areas/dubai.csv from the open table taza-ae/dubai-area-names.

    python3 tools/import_dubai_areas.py                 read areas.csv from GitHub
    python3 tools/import_dubai_areas.py path/areas.csv  read a local copy

Kept: the areas that carry a Dubai Municipality community number, with the English and Arabic
names of the Dubai Land Department area list, and, where that table gives one without doubt, the
name the place is sold under ("Al Barsha South Fourth" is Jumeirah Village Circle).
Changed: words written in capitals in the source ("AL QUSAIS") are put in title case.
"""

import csv
import io
import pathlib
import sys
import urllib.request

URL = "https://raw.githubusercontent.com/taza-ae/dubai-area-names/main/data/areas.csv"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "areas" / "dubai.csv"


def title(text):
    words = []
    for w in text.split():
        words.append(w.capitalize() if w.isupper() and len(w) > 1 and w.isalpha() else w)
    return " ".join(words)


def main():
    if len(sys.argv) > 1:
        text = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
    else:
        with urllib.request.urlopen(URL, timeout=30) as r:
            text = r.read().decode("utf-8")
    rows = []
    for r in csv.DictReader(io.StringIO(text)):
        if not r["dm_community_no"]:
            continue
        rows.append({
            "en": title(r["name_en"].strip()),
            "ar": r["name_ar"].strip(),
            "also_en": title(r["master_community_en"].strip()),
            "also_ar": r["master_community_ar"].strip(),
            "level": "community",
            "source_name": "Dubai Land Department area list (Dubai open data), through taza-ae/dubai-area-names; community no. " + r["dm_community_no"],
            "source_url": "https://github.com/taza-ae/dubai-area-names",
        })
    rows.sort(key=lambda r: r["en"].lower())
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["en", "ar", "also_en", "also_ar", "level", "source_name", "source_url"], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    if not OUT.exists() or OUT.read_text(encoding="utf-8") != buf.getvalue():
        OUT.write_text(buf.getvalue(), encoding="utf-8")
    print("dubai.csv:", len(rows), "areas,", sum(1 for r in rows if r["also_en"]), "with a second name")


if __name__ == "__main__":
    sys.exit(main())
