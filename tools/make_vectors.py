#!/usr/bin/env python3
"""Build tests/vectors.json, the test set both packages replay.

    python3 tools/make_vectors.py          rewrite tests/vectors.json
    python3 tools/make_vectors.py --check  exit 1 if the file is out of date (run in CI)

Each case is a call with, where it matters, the answer we expect written by hand ("want": a part
of the result that must be there). The script runs the Python package, stops if a hand-written
answer is not met, and stores the full result; the JavaScript tests must then produce exactly the
same result. Every name, number and address here is made up.
"""

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "python" / "src"))

import uae_address_kit as kit  # noqa: E402

OUT = ROOT / "tests" / "vectors.json"
CASES = []
RAISES = object()


def case(fn, args, want=None, **options):
    CASES.append((fn, list(args) if isinstance(args, (list, tuple)) else [args], options, want))


def codes(items):
    return [x["code"] for x in items]


HOME = {
    "recipient": "Sara Ahmed", "phone": "050 123 4567", "emirate": "Dubai", "area": "Al Barsha First",
    "street": "Street 12", "building": "Palm View Tower", "unit": "Flat 1203", "landmark": "the metro station",
    "makani": "1234567890",
}
BOX = {"recipient": "Omar Hussain", "organisation": "Example Trading LLC", "po_box": "P.O. Box 1234", "emirate": "Sharjah"}
ONWANI = {"building": "26", "street": "Al Seray Street", "area": "Khalifa City", "city": "Abu Dhabi", "postal_code": "23251"}
ARABIC = {
    "recipient": "سارة أحمد", "phone": "٠٥٠ ١٢٣ ٤٥٦٧", "emirate": "دبي", "area": "البرشاء الاولى",
    "building": "برج النخيل", "unit": "شقة ١٢٠٣", "makani": "١٢٣٤٥ ٦٧٨٩٠",
}

# ------------------------------------------------------------------ normalize
case("normalize_address", [HOME], lambda r: r["address"]["phone"] == "+971501234567" and r["address"]["emirate"] == "AE-DU" and r["address"]["makani"] == "12345 67890" and r["address"]["country"] == "AE")
case("normalize_address", [ARABIC], lambda r: r["address"]["phone"] == "+971501234567" and r["address"]["emirate"] == "AE-DU" and r["address"]["makani"] == "12345 67890" and r["address"]["unit"] == "شقة ١٢٠٣")
case("normalize_address", [BOX], lambda r: r["address"]["po_box"] == "1234" and r["address"]["emirate"] == "AE-SH")
case("normalize_address", [ONWANI], lambda r: r["address"]["emirate"] == "AE-AZ" and r["address"]["postal_code"] == "23251" and r["address"]["city"] == "" and codes(r["changes"]) == ["emirate_from_city"])
case("normalize_address", [{}], lambda r: r["address"]["country"] == "AE" and r["changes"] == [])
for junk in (None, "Dubai", 5, [], [HOME]):
    case("normalize_address", [junk], lambda r: r["address"]["emirate"] == "" and r["changes"] == [])
for z in ("00000", "0000", "000000", "0", "N/A", "n.a.", "none", "-", "--", "NULL", "٠٠٠٠٠", " 00000 ", "xxxxx"):
    case("normalize_address", [dict(HOME, postal_code=z)], lambda r: r["address"]["postal_code"] == "" and "postal_code_placeholder_removed" in codes(r["changes"]))
for z in ("23251", "12345", "1234", "AB1 2CD"):
    case("normalize_address", [dict(HOME, postal_code=z)], lambda r, z=z: r["address"]["postal_code"] == z)
for name, iso in (("DXB", "AE-DU"), ("abu dhabi", "AE-AZ"), ("Ras al-Khaimah", "AE-RK"), ("RAK", "AE-RK"), ("RA", "AE-RK"), ("ADH", "AE-AZ"),
                  ("UM", "AE-UQ"), ("أم القيوين", "AE-UQ"), ("إمارة دبيّ", "AE-DU"), ("Emirate of Fujairah", "AE-FU"), ("ash shariqah", "AE-SH"),
                  ("AE-AJ", "AE-AJ"), ("aj", "AE-AJ"), ("Sharjah Emirate", "AE-SH"), ("DUBAYY (DUBAI)", "AE-DU")):
    case("normalize_address", [{"emirate": name}], lambda r, iso=iso: r["address"]["emirate"] == iso)
for name in ("Oman", "Dubayy City X", "Emirate", "AE", "123"):
    case("normalize_address", [{"emirate": name}], lambda r: codes(r["changes"]) == ["emirate_unknown"])
case("normalize_address", [{"city": "Sharjah", "area": "Al Majaz"}], lambda r: r["address"]["emirate"] == "AE-SH" and r["address"]["city"] == "")
case("normalize_address", [{"area": "Dubai", "building": "Tower"}], lambda r: r["address"]["emirate"] == "AE-DU" and r["address"]["area"] == "" and codes(r["changes"]) == ["emirate_from_area"])
case("normalize_address", [{"emirate": "Abu Dhabi", "city": "Al Ain", "area": "al jimi"}], lambda r: r["address"]["city"] == "Al Ain" and r["address"]["area"] == "Al Jimi")
case("normalize_address", [{"emirate": "Dubai", "city": "DUBAI"}], lambda r: r["address"]["city"] == "" and "city_same_as_emirate" in codes(r["changes"]))
case("normalize_address", [{"emirate": "Dubai", "area": "jumeirah village circle"}], lambda r: r["address"]["area"] == "Jumeirah Village Circle")
case("normalize_address", [{"emirate": "Dubai", "area": "JVC"}], lambda r: r["address"]["area"] == "Jumeirah Village Circle" and codes(r["changes"])[-1] == "area_recognised")
case("normalize_address", [{"emirate": "Dubai", "area": "jlt"}], lambda r: r["address"]["area"] == "Jumeirah Lake Towers")
case("normalize_address", [{"emirate": "Dubai", "area": "al quoz 1"}], lambda r: r["address"]["area"] == "Al Quoz 1")
# Arabic typed properly stays as typed; the register's hurried spelling is put right
for typed, kept in (("الخليج التجاري", "الخليج التجاري"), ("البرشاء الأولى", "البرشاء الأولى"), ("الكرامة", "الكرامة"),
                    ("الخليج التجارى", "الخليج التجاري"), ("البرشاء الاولى", "البرشاء الأولى"), ("الكرامه", "الكرامة")):
    case("normalize_address", [{"emirate": "دبي", "area": typed}], lambda r, k=kept: r["address"]["area"] == k)
case("normalize_address", [{"emirate": "Dubai", "area": "  Some   New  Compound "}], lambda r: r["address"]["area"] == "Some New Compound")
for c in ("UAE", "United Arab Emirates", "u.a.e.", "ARE", "الإمارات العربية المتحدة", "الإمارات", "784", "ae"):
    case("normalize_address", [{"country": c}], lambda r: r["address"]["country"] == "AE")
for c in ("SA", "Oman", "United Kingdom"):
    case("normalize_address", [{"country": c}], lambda r, c=c: r["address"]["country"] == c)
case("normalize_address", [{"po_box": 1234, "makani": 1234567890, "phone": 501234567}], lambda r: r["address"]["po_box"] == "1234" and r["address"]["makani"] == "12345 67890" and r["address"]["phone"] == "+971501234567")
case("normalize_address", [{"po_box": True, "notes": 1.5, "unit": None, "street": ["x"]}], lambda r: r["address"]["po_box"] == "" and r["address"]["notes"] == "" and r["address"]["street"] == "")
case("normalize_address", [{"recipient": "\u200fسارة\u200e  أحمد", "notes": "line one\nline two\t3"}], lambda r: r["address"]["recipient"] == "سارة أحمد" and r["address"]["notes"] == "line one line two 3")
case("normalize_address", [{"emirate": "Dubai", "unknown_field": "x", "zip": "00000"}], lambda r: "unknown_field" not in r["address"] and "zip" not in r["address"])

# ---------------------------------------------------------------------- phone
for text, e164 in (
    ("050 123 4567", "+971501234567"), ("0501234567", "+971501234567"), ("501234567", "+971501234567"),
    ("+971 50 123 4567", "+971501234567"), ("00971501234567", "+971501234567"), ("971501234567", "+971501234567"),
    ("+971 (0)50 123-4567", "+971501234567"), ("+971 050 123 4567", "+971501234567"), ("tel:+971-50-123-4567", "+971501234567"),
    ("٠٥٠١٢٣٤٥٦٧", "+971501234567"), ("۰۵۰۱۲۳۴۵۶۷", "+971501234567"), ("\u2066050 123 4567\u2069", "+971501234567"),
    ("053 123 4567", "+971531234567"), ("058.123.4567", "+971581234567"), ("04 234 5678", "+97142345678"), ("042345678", "+97142345678"),
    ("+971 2 234 5678", "+97122345678"), ("06-534-5678", "+97165345678"), ("9710 4 234 5678", "+97142345678"),
    ("+44 20 7946 0958", "+442079460958"), ("0044 20 7946 0958", "+442079460958"), ("+1 (202) 555-0143", "+12025550143"), ("+966 50 123 4567", "+966501234567"),
):
    case("read_phone", [text], lambda r, e=e164: r == e)
for text in ("", "   ", "phone", "050 123 456", "050 123 45678", "051 123 4567", "057 123 4567", "04 134 5678", "05 234 5678", "800 1234",
             "600 54 0000", "+971 800 1234", "+971", "+", "++971501234567", "050-123-4567 ext 5", "+0 123 456 7890", "+12", "+1234567890123456", "08 234 5678"):
    case("read_phone", [text], lambda r: r is None)
case("read_phone", [None], lambda r: r is None)
case("read_phone", [501234567], lambda r: r == "+971501234567")
for text, shown in (("+971501234567", "+971 50 123 4567"), ("+97142345678", "+971 4 234 5678"), ("+442079460958", "+442079460958"), ("", ""), ("0501234567", "0501234567")):
    case("show_phone", [text], lambda r, s=shown: r == s)
case("show_phone", [None], lambda r: r == "")

# --------------------------------------------------------------------- po box
for text, n in (("1234", "1234"), ("P.O. Box 1234", "1234"), ("PO BOX 1234", "1234"), ("P.O.Box: 1234", "1234"), ("po box no. 500001", "500001"), ("POB 77", "77"),
                ("Post Office Box 9", "9"), ("Box 12", "12"), ("ص.ب ١٢٣٤", "1234"), ("ص ب 1234", "1234"), ("صندوق بريد 1234", "1234"), ("صندوق البريد رقم ١٢٣٤", "1234"),
                ("001234", "1234"), ("P.O. Box 12 34", "1234"), ("PO Box #55", "55"), (1234, "1234")):
    case("read_po_box", [text], lambda r, n=n: r == n)
for text in ("", "P.O. Box", "0", "000", "1234567", "12A", "Box", "PO Box 12/3", "P.O. Box -5", None, "Street 12"):
    case("read_po_box", [text], lambda r: r is None)

# ------------------------------------------------------------------- validate
case("validate_address", [HOME], lambda r: r["valid"] and r["errors"] == [] and r["warnings"] == [])
case("validate_address", [ARABIC], lambda r: r["valid"])
case("validate_address", [ONWANI], lambda r: r["valid"] and r["warnings"] == [])
case("validate_address", [BOX], lambda r: not r["valid"] and codes(r["errors"]) == ["required", "street_or_building"])
case("validate_address", [BOX], lambda r: r["valid"], kind="postal")
case("validate_address", [HOME], lambda r: codes(r["errors"]) == ["required"] and r["errors"][0]["field"] == "po_box", kind="postal")
case("validate_address", [{}], lambda r: [(e["field"], e["code"]) for e in r["errors"]] == [("emirate", "required"), ("area", "required"), ("building", "street_or_building")])
case("validate_address", [{}], lambda r: [e["field"] for e in r["errors"]] == ["emirate", "po_box"], kind="postal")
case("validate_address", [{"emirate": "Dubai", "area": "Al Barsha First", "building": "Tower"}], lambda r: r["valid"])
case("validate_address", [{"emirate": "Dubai", "area": "Al Barsha First", "street": "Street 5"}], lambda r: r["valid"])
case("validate_address", [{"emirate": "Dubai", "area": "Al Barsha First", "building": "Tower"}], lambda r: [e["field"] for e in r["errors"]] == ["recipient", "phone"], require=["recipient", "phone"])
case("validate_address", [HOME], lambda r: r["valid"], require=["recipient", "phone", "nonsense"])
case("validate_address", [dict(HOME, emirate="Oman")], lambda r: codes(r["errors"]) == ["unknown_emirate"])
case("validate_address", [dict(HOME, country="Oman")], lambda r: codes(r["errors"]) == ["not_uae"])
case("validate_address", [dict(HOME, phone="050 123")], lambda r: codes(r["errors"]) == ["invalid_phone"])
case("validate_address", [dict(HOME, phone="+44 20 7946 0958")], lambda r: r["valid"] and r["address"]["phone"] == "+442079460958")
case("validate_address", [dict(HOME, phone="800 1234")], lambda r: codes(r["errors"]) == ["invalid_phone"])
case("validate_address", [dict(HOME, makani="12345")], lambda r: codes(r["errors"]) == ["invalid_makani"])
case("validate_address", [dict(HOME, po_box="12A")], lambda r: codes(r["errors"]) == ["invalid_po_box"])
case("validate_address", [dict(HOME, po_box="1234567")], lambda r: codes(r["errors"]) == ["invalid_po_box"])
case("validate_address", [dict(HOME, postal_code="00000")], lambda r: r["valid"] and r["warnings"] == [] and r["address"]["postal_code"] == "")
case("validate_address", [dict(HOME, postal_code="12345")], lambda r: r["valid"] and codes(r["warnings"]) == ["postal_code_not_expected"])
case("validate_address", [dict(HOME, emirate="Sharjah", area="Al Majaz")], lambda r: r["valid"] and codes(r["warnings"]) == ["makani_outside_dubai"])
case("validate_address", [dict(HOME, recipient="x" * 101, notes="n" * 300, unit="u" * 41)], lambda r: [(e["field"], e["code"]) for e in r["errors"]] == [("recipient", "too_long"), ("unit", "too_long")])
case("validate_address", [dict(HOME, recipient="س" * 100)], lambda r: r["valid"])
case("validate_address", [dict(HOME, postal_code="12345678901")], lambda r: codes(r["errors"]) == ["too_long"])
case("validate_address", [HOME], RAISES, kind="billing")
case("is_valid_address", [HOME], lambda r: r is True)
case("is_valid_address", [BOX], lambda r: r is False)
case("is_valid_address", [BOX], lambda r: r is True, kind="postal")
case("is_valid_address", [None], lambda r: r is False)

# --------------------------------------------------------------------- format
case("format_address", [HOME], lambda r: r == ["Sara Ahmed", "Flat 1203, Palm View Tower", "Street 12", "Al Barsha First", "Near the metro station", "Makani 12345 67890", "Dubai", "United Arab Emirates"])
case("format_address", [HOME], lambda r: r[-1] == "Dubai", country=False)
case("format_address", [HOME], lambda r: r[-1] == "+971 50 123 4567", phone=True)
case("format_address", [ARABIC], lambda r: r == ["سارة أحمد", "شقة ١٢٠٣، برج النخيل", "البرشاء الأولى", "مكاني \u206612345 67890\u2069", "دبي", "الإمارات العربية المتحدة", "\u2066+971 50 123 4567\u2069"], lang="ar", phone=True)
case("format_address", [ARABIC], lambda r: "مكاني 12345 67890" in r, lang="ar", marks=False)
case("format_address", [BOX], lambda r: r == ["Omar Hussain", "Example Trading LLC", "P.O. Box 1234", "Sharjah", "United Arab Emirates"])
# the layout of the Universal Postal Union's sheet for the UAE
case("format_address", [{"recipient": "MR. OMAR HUSSAIN", "po_box": "111", "emirate": "Dubai"}], lambda r: r == ["MR. OMAR HUSSAIN", "PO BOX 111", "DUBAI", "UNITED ARAB EMIRATES"], upper=True)
case("format_address", [ONWANI], lambda r: r == ["26", "Al Seray Street", "Khalifa City", "Abu Dhabi 23251", "United Arab Emirates"])
case("format_address", [{"emirate": "Abu Dhabi", "city": "Al Ain", "area": "Al Jimi", "building": "Villa 7"}], lambda r: r == ["Villa 7", "Al Jimi", "Al Ain, Abu Dhabi", "United Arab Emirates"])
case("format_address", [{"emirate": "Abu Dhabi", "city": "Al Ain", "area": "Al Jimi", "building": "Villa 7"}], lambda r: r[-2] == "Al Ain، أبوظبي", lang="ar")
case("format_address", [{}], lambda r: r == ["United Arab Emirates"])
case("format_address", [{}], lambda r: r == [], country=False)
case("format_address", [{"country": "Oman", "emirate": "Muscat"}], lambda r: r == ["Muscat", "Oman"])
case("format_address", [HOME], RAISES, lang="fr")

# --------------------------------------------------------------------- postal
for z in ("00000", "0", "000000000", "N/A", "na", "None", "nil", "-", "---", ".", "*", "٠٠٠٠٠", "XXXXX", "no zip", "No Postcode"):
    case("is_postal_placeholder", [z], lambda r: r is True)
for z in ("", "  ", "23251", "12345", "00001", "1234", "P.O. Box 5", "AB1 2CD", "0a", "none given", None, 0):
    case("is_postal_placeholder", [z], lambda r, z=z: r is (z == 0))
case("postal_code_to_send", [""], lambda r: r == "")
case("postal_code_to_send", ["", True], lambda r: r == "00000")
case("postal_code_to_send", ["00000"], lambda r: r == "")
case("postal_code_to_send", ["N/A", True], lambda r: r == "00000")
case("postal_code_to_send", ["23251"], lambda r: r == "23251")
case("postal_code_to_send", [" ٢٣٢٥١ ", True], lambda r: r == "23251")
case("postal_code_to_send", [None, True], lambda r: r == "00000")
for pid, want in (("stripe", ""), ("shopify", ""), ("woocommerce", ""), ("paypal", ""), ("checkout_com", ""), ("magento", ""), ("tabby", "00000"),
                  ("paytabs", "00000"), ("bigcommerce", "00000"), ("wix", "00000"), ("ziina", ""), ("tamara", "")):
    case("postal_code_for", [pid], lambda r, w=want: r == w)
case("postal_code_for", ["nosuchshop"], RAISES)

# ------------------------------------------------------------------ platforms
case("platforms", [], lambda r: len(r) == 22 and all(p["postal_code"] in ("absent", "hidden", "optional", "required") and p["send"] in ("omit", "placeholder") for p in r))
case("platform", ["shopify"], lambda r: r["postal_code"] == "absent" and r["emirates"] == "list")
case("platform", ["magento"], lambda r: r["postal_code"] == "required")
case("platform", ["nosuchshop"], lambda r: r is None)
case("address_parts", [HOME], lambda r: r["line1"] == "Flat 1203, Palm View Tower, Street 12" and r["line2"] == "Al Barsha First, Near the metro station, Makani 12345 67890" and r["city"] == "Dubai" and r["emirate_code"] == "DU" and r["first_name"] == "Sara" and r["last_name"] == "Ahmed")
case("address_parts", [BOX], lambda r: r["line1"] == "P.O. Box 1234" and r["line2"] == "" and r["lines"] == ["P.O. Box 1234"])
case("address_parts", [ARABIC, "ar"], lambda r: r["city"] == "دبي" and r["emirate_name"] == "دبي")
case("address_parts", [{"recipient": "Madonna"}], lambda r: r["first_name"] == "Madonna" and r["last_name"] == "" and r["city"] == "")
case("address_parts", [{"recipient": "Mohammed bin Rashid Al Example"}], lambda r: r["first_name"] == "Mohammed" and r["last_name"] == "bin Rashid Al Example")
case("address_parts", [HOME, "de"], RAISES)
PAYLOADS = [p["id"] for p in kit.platforms() if p["has_payload"]]
for pid in PAYLOADS:
    for addr in (HOME, BOX, ONWANI, ARABIC, {}):
        case("to_platform", [addr, pid])
    case("to_platform", [HOME, pid], lang="ar")
    case("to_platform", [HOME, pid], postal_code="placeholder")
    case("to_platform", [HOME, pid], postal_code="omit")
case("to_platform", [HOME, "stripe"], lambda r: r == {"name": "Sara Ahmed", "phone": "+971501234567", "address": {"line1": "Flat 1203, Palm View Tower, Street 12", "line2": "Al Barsha First, Near the metro station, Makani 12345 67890", "city": "Dubai", "state": "Dubai", "country": "AE"}})
case("to_platform", [HOME, "shopify"], lambda r: r["provinceCode"] == "DU" and r["countryCode"] == "AE" and "zip" not in r)
case("to_platform", [HOME, "woocommerce"], lambda r: r["state"] == "DU" and "postcode" not in r)
case("to_platform", [HOME, "tabby"], lambda r: r["zip"] == "00000" and r["city"] == "Dubai")
case("to_platform", [HOME, "tabby"], lambda r: "zip" not in r, postal_code="omit")
case("to_platform", [HOME, "magento"], lambda r: r["postcode"] == "00000" and r["street"] == ["Flat 1203, Palm View Tower, Street 12", "Al Barsha First, Near the metro station, Makani 12345 67890"], postal_code="placeholder")
case("to_platform", [ONWANI, "paypal"], lambda r: r["address"]["postal_code"] == "23251" and r["address"]["admin_area_2"] == "Abu Dhabi")
case("to_platform", [ONWANI, "tabby"], lambda r: r["zip"] == "23251")
case("to_platform", [HOME, "shopify"], lambda r: r["address2"].endswith("\u2060Al Barsha First") and r["address2"].count("\u2060") == 1)
case("to_platform", [{"emirate": "Dubai", "area": "Deira", "building": "Tower"}, "shopify"], lambda r: r["address2"] == "\u2060Deira" and "zip" not in r)
case("to_platform", [{"emirate": "Dubai", "area": "Deira", "building": "Tower", "landmark": "Clock Tower"}, "shopify"], lambda r: r["address2"] == "Near Clock Tower, \u2060Deira")
case("to_platform", [{"emirate": "Dubai", "building": "Tower"}, "shopify"], lambda r: "address2" not in r)
case("to_platform", [HOME, "google"], lambda r: r["regionCode"] == "AE" and r["administrativeArea"] == "Dubai" and "locality" not in r and r["recipients"] == ["Sara Ahmed"])
case("to_platform", [{"emirate": "Abu Dhabi", "city": "Al Ain", "building": "Villa 7"}, "google"], lambda r: r["locality"] == "Al Ain")
case("to_platform", [HOME, "schema_org"], lambda r: r["@type"] == "PostalAddress" and r["addressRegion"] == "Dubai")
case("to_platform", [HOME, "opencart"], RAISES)
case("to_platform", [HOME, "nosuchshop"], RAISES)
case("to_platform", [HOME, "stripe"], RAISES, postal_code="zeros")
case("to_platform", [HOME, "stripe"], RAISES, lang="fr")

# ------------------------------------------------------------ emirates, areas
for name in ("Dubai", "DXB", "AE-DU", "du", "دبي", "دبى", "Abu Dhabi", "ابو ظبي", "أبو ظبي", "Sharjah", "الشارقة", "Ajman", "UAQ", "Umm al-Quwain", "RAK", "Fujairah", "الفجيره", "RA", "UM", "AB"):
    case("emirate", [name], lambda r: r is not None and r["iso"].startswith("AE-"))
for name in ("", None, "Oman", "D", "Emirate of", "دبيي"):
    case("emirate", [name], lambda r: r is None)
case("emirates", [], lambda r: [e["code"] for e in r] == ["AZ", "DU", "SH", "AJ", "UQ", "RK", "FU"])
case("area_counts", [], lambda r: r["AE-DU"] == 300 and len(r) == 7 and all(v > 0 for v in r.values()))
for em in ("Dubai", "AE-AZ", "SHJ", "عجمان", "UAQ", "RAK", "Fujairah"):
    case("areas", [em], lambda r: len(r) > 0 and all(a["en"] for a in r))
case("areas", ["Oman"], lambda r: r == [])
case("find_area", ["Al Barsha First", "Dubai"], lambda r: r["ar"] == "البرشاء الأولى" and r["matched"] == "en" and r["name"] == "Al Barsha First")
# the names people type most, and their abbreviations
for name in ("Dubai Marina", "Deira", "Bur Dubai", "Al Barsha", "Al Quoz", "Discovery Gardens", "International City", "Arabian Ranches", "Dubai Hills Estate",
             "Jumeirah Beach Residence", "Jumeirah Lake Towers", "Jumeirah Village Circle", "Dubai Silicon Oasis", "Downtown Dubai", "Dubai International Financial Centre",
             "Business Bay", "Palm Jumeirah", "Mirdif", "Al Karama", "Al Nahda", "Dubai Sports City", "Motor City", "Umm Suqeim", "Jumeirah", "Al Furjan", "Dubai South",
             "Jebel Ali", "Al Barsha 1", "Al Quoz 3", "Jumeirah 1", "Umm Suqeim 2", "Nad Al Sheba 1", "Al Jaddaf", "Al Rigga", "Zabeel 1", "Dubai Festival City",
             "دبي مارينا", "ديرة", "البرشاء", "البرشاء 1", "القوز", "جميرا", "أبراج بحيرات جميرا", "المدينة العالمية", "واحة دبي للسيليكون"):
    case("find_area", [name, "Dubai"], lambda r, n=name: r is not None and r["name"] == n and r["ar"])
for short, full in (("JVC", "Jumeirah Village Circle"), ("JVT", "Jumeirah Village Triangle"), ("JLT", "Jumeirah Lake Towers"), ("jbr", "Jumeirah Beach Residence"),
                    ("DIFC", "Dubai International Financial Centre"), ("D.I.F.C.", "Dubai International Financial Centre"), ("DSO", "Dubai Silicon Oasis"),
                    ("DIP", "Dubai Investment Park"), ("IMPZ", "Dubai Production City"), ("D3", "Dubai Design District")):
    case("find_area", [short], lambda r, f=full: r["matched"] == "short" and r["name"] == f and r["emirate"] == "AE-DU")
case("find_area", ["JVC", "Sharjah"], lambda r: r is None)
case("find_area", ["البرشاء الأولى", "دبي"], lambda r: r["en"] == "Al Barsha First" and r["matched"] == "ar")
case("find_area", ["jumeirah village circle"], lambda r: r["en"] == "Al Barsha South Fourth" and r["emirate"] == "AE-DU" and r["matched"] == "also_en")
case("find_area", ["KHALIFA CITY"], lambda r: r["emirate"] == "AE-AZ")
case("find_area", ["Khalifa City", "Dubai"], lambda r: r is None)
case("find_area", ["Al Barsha First", "Oman"], lambda r: r is None)
case("find_area", ["Nowhere Gardens"], lambda r: r is None)
case("find_area", [""], lambda r: r is None)
case("find_area", ["al-barsha  first", ""], lambda r: r is not None)

# ----------------------------------------------------------------------- form
case("form_fields", [], lambda r: [f["name"] for f in r] == ["recipient", "phone", "emirate", "city", "area", "street", "building", "unit", "landmark", "makani", "po_box", "notes"])
case("form_fields", [], lambda r: "makani" not in [f["name"] for f in r] and r[0]["label"] == "الاسم الكامل", lang="ar", emirate="Sharjah")
case("form_fields", [], lambda r: "makani" in [f["name"] for f in r], emirate="DXB")
case("form_fields", [], lambda r: r[-1]["name"] == "postal_code" and r[-1]["required"] is False, postal_code=True)
case("form_fields", [], lambda r: [o["value"] for o in r[2]["options"]] == ["AE-AZ", "AE-DU", "AE-SH", "AE-AJ", "AE-UQ", "AE-RK", "AE-FU"])
case("form_fields", [], RAISES, lang="ur")
for code in ("required", "unknown_emirate", "invalid_phone", "invalid_makani", "invalid_po_box", "street_or_building", "not_uae", "too_long", "postal_code_not_expected", "makani_outside_dubai"):
    case("message", [code], lambda r, c=code: r != c and len(r) > 5)
    case("message", [code, "ar"], lambda r, c=code: r != c and len(r) > 5)
case("message", ["no_such_code"], lambda r: r == "no_such_code")
case("message", ["toString"], lambda r: r == "toString")
case("postal_code_note", [], lambda r: "no national postal codes" in r)
case("postal_code_note", ["ar"], lambda r: "الرمز" in r or "رموز" in r)


def build():
    out = []
    for fn, args, options, want in CASES:
        label = "%s(%s%s)" % (fn, json.dumps(args, ensure_ascii=False)[1:-1][:120], (", " + json.dumps(options)) if options else "")
        try:
            got = getattr(kit, fn)(*args, **options)
        except ValueError:
            if want is not RAISES:
                raise SystemExit("unexpected error from " + label)
            entry = {"fn": fn, "args": args, "raises": True}
        else:
            if want is RAISES:
                raise SystemExit("expected an error from " + label)
            if want is not None and not want(got):
                raise SystemExit("hand-written answer not met: %s\n  got %s" % (label, json.dumps(got, ensure_ascii=False)[:600]))
            entry = {"fn": fn, "args": args, "out": got}
        if options:
            entry["options"] = options
        out.append(entry)
    return {"about": "Shared test vectors of uae-address-kit: both packages must give exactly these results. Made by tools/make_vectors.py; every name, number and address is made up.", "cases": out}


def main():
    text = json.dumps(build(), ensure_ascii=False, indent=1) + "\n"
    if "--check" in sys.argv:
        if not OUT.exists() or OUT.read_text(encoding="utf-8") != text:
            print("tests/vectors.json is out of date: run tools/make_vectors.py")
            return 1
        print("tests/vectors.json is current")
        return 0
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    print("wrote tests/vectors.json: %d cases" % len(CASES))
    return 0


if __name__ == "__main__":
    sys.exit(main())
