#!/usr/bin/env python3
"""Write data/areas/dubai.csv from the open table taza-ae/dubai-area-names.

    python3 tools/import_dubai_areas.py                 read areas.csv from GitHub
    python3 tools/import_dubai_areas.py path/areas.csv  read a local copy

Kept: the areas that carry a Dubai Municipality community number, with the English and Arabic
names of the Dubai Land Department area list, and, where that table gives one without doubt, the
name the place is sold under ("Al Barsha South Fourth" is Jumeirah Village Circle).
Changed: words written in capitals in the source ("AL QUSAIS") are put in title case, and Arabic is
put in ordinary spelling (tools/arabic_spelling.py), with the source's own spelling in `ar_source`.
"""

import csv
import io
import pathlib
import sys
import urllib.request

from arabic_spelling import ordinary

URL = "https://raw.githubusercontent.com/taza-ae/dubai-area-names/main/data/areas.csv"
OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "areas" / "dubai.csv"


# Slips of the source in names people will read on a label.
ENGLISH = {
    "Al Faga'A": "Al Faga'a", "Me'Aisem First": "Me'aisem First", "Me'Aisem Second": "Me'aisem Second",
    "Ghadeer Al tair": "Ghadeer Al Tair", "DownTown Dubai": "Downtown Dubai", "City Of Arabia": "City of Arabia",
    "Jabel Ali Hills": "Jebel Ali Hills", "Arabian Ranches - 1": "Arabian Ranches 1",
    "Festival City": "Dubai Festival City", "Silicon Oasis": "Dubai Silicon Oasis", "Damac Hills": "DAMAC Hills",
    "Damac Hills 2": "DAMAC Hills 2", "Jumeira Bay": "Jumeirah Bay",
}
ARABIC = {  # the name in use, where the register transliterates or shortens it (Wikidata, CC0)
    "المركز التجارى الاولى": "المركز التجاري الأول", "المركز التجارى الثانيه": "المركز التجاري الثاني",
    "واحة السيليكون": "واحة دبي للسيليكون", "فستيفال ستي": "دبي فيستيفال سيتي",
    "مدينة دبي للستديو": "مدينة دبي للاستوديوهات", "المرابع العربية - 1": "المرابع العربية 1",
}
NOT_A_NAME = {"Site A"}  # a plot label in the register, not a name anybody writes in an address


def title(text):
    words = []
    for w in text.split():
        words.append(w.capitalize() if w.isupper() and len(w) > 1 and w.isalpha() else w)
    text = " ".join(words)
    return ENGLISH.get(text, text)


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
        ar, also_en, also_ar = r["name_ar"].strip(), title(r["master_community_en"].strip()), r["master_community_ar"].strip()
        if also_en in NOT_A_NAME:
            also_en = also_ar = ""
        rows.append({
            "en": title(r["name_en"].strip()),
            "ar": ARABIC.get(ar) or ordinary(ar),
            "also_en": also_en,
            "also_ar": ARABIC.get(also_ar) or ordinary(also_ar),
            "ar_source": ar if ar != (ARABIC.get(ar) or ordinary(ar)) else "",
            "level": "community",
            "source_name": "Dubai Land Department area list (Dubai open data), through taza-ae/dubai-area-names; community no. " + r["dm_community_no"],
            "source_url": "https://github.com/taza-ae/dubai-area-names",
        })
    rows.sort(key=lambda r: r["en"].lower())
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=["en", "ar", "also_en", "also_ar", "ar_source", "level", "source_name", "source_url"], lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    if not OUT.exists() or OUT.read_text(encoding="utf-8") != buf.getvalue():
        OUT.write_text(buf.getvalue(), encoding="utf-8")
    print("dubai.csv:", len(rows), "areas,", sum(1 for r in rows if r["also_en"]), "with a second name")


if __name__ == "__main__":
    sys.exit(main())
