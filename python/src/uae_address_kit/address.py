"""The UAE address object: clean it, check it, print it.

Field names are the same in both languages and in schema/uae-address.schema.json.
Source: Taza (https://taza.ae), uae-address-kit. MIT licence.
"""

import re

from ._data import COUNTRY, EMIRATES, PHONE, POSTAL
from ._util import WS, name_key, one_line, plain, squeeze, tidy
from .areas import find_area
from .emirates import emirate as _find_emirate
from .postal import is_postal_placeholder

#: Every field of the address object. All are strings; "" means absent.
FIELDS = (
    "recipient", "organisation", "phone", "unit", "building", "street", "area", "city", "landmark",
    "makani", "po_box", "emirate", "postal_code", "country", "notes",
)

#: Longest value of each free-text field, in characters.
MAX_LENGTH = {
    "recipient": 100, "organisation": 100, "unit": 40, "building": 100, "street": 100, "area": 80,
    "city": 60, "landmark": 100, "postal_code": 10, "notes": 300,
}

_UAE_PHONE = re.compile("(?:%s|%s)" % (PHONE["mobile"], PHONE["landline"]))
_PHONE_PUNCT = re.compile("[" + WS + "\\-\u2010-\u2015\u2212.()/]")
_SPACES = re.compile("[" + WS + "]")
_PO_PREFIX = re.compile(
    "^(?:p[" + WS + ".]*o[" + WS + ".]*b(?:ox)?|post[" + WS + "]*office[" + WS + "]*box|box|"
    "\u0635[" + WS + ".]*\u0628|\u0635\u0646\u062f\u0648\u0642[" + WS + "]*(?:\u0627\u0644)?\u0628\u0631\u064a\u062f)"
    "[" + WS + ".:#]*(?:(?:no|number|\u0631\u0642\u0645)[" + WS + ".:#]*)?",
    re.I | re.A,
)
_PO_BOX = re.compile("[1-9][0-9]{0,%d}" % (POSTAL["po_box_max_digits"] - 1))
_LEADING_ZEROS = re.compile("^0+(?=[0-9])")
_TEL = re.compile("^tel:", re.I | re.A)
_DIALLED = re.compile("\\+?[0-9]+")
_FOREIGN = re.compile("\\+[1-9][0-9]{6,14}")
_MAKANI = re.compile("[0-9]{10}")
_SHOW_MOBILE = re.compile("\\+971(5[0-9])([0-9]{3})([0-9]{4})")
_SHOW_LANDLINE = re.compile("\\+971([234679])([0-9]{3})([0-9]{4})")
_COUNTRY_KEYS = frozenset(name_key(x) for x in (
    "AE", "ARE", "UAE", "U.A.E.", "United Arab Emirates", "The United Arab Emirates", "Emirates", "784",
    COUNTRY["ar"], "\u0627\u0644\u0625\u0645\u0627\u0631\u0627\u062a",
    "\u062f\u0648\u0644\u0629 \u0627\u0644\u0625\u0645\u0627\u0631\u0627\u062a \u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u0627\u0644\u0645\u062a\u062d\u062f\u0629",
))
_ISOS = frozenset(e["iso"] for e in EMIRATES)


def read_phone(text):
    """Read a phone number typed in a UAE form. Returns E.164 ("+971501234567") for a UAE mobile
    or landline however it was typed, the cleaned "+..." form for a number of another country,
    or None when it is neither. Service numbers (800 and the like) are not contact numbers and
    give None; the uae-validators package covers every range."""
    s = _PHONE_PUNCT.sub("", _TEL.sub("", tidy(text)).replace("(0)", ""))
    if not _DIALLED.fullmatch(s):
        return None
    if s.startswith("00"):
        s = "+" + s[2:]
    if s.startswith("+") and not s.startswith("+971"):
        return s if _FOREIGN.fullmatch(s) else None
    if s.startswith("+971"):
        nsn = s[4:]
        if nsn.startswith("0"):
            nsn = nsn[1:]  # "+971 050 ..." is typed often
    elif s.startswith("0"):
        nsn = s[1:]
    elif _UAE_PHONE.fullmatch(s):
        nsn = s
    elif s.startswith("971"):
        nsn = s[3:]
        if nsn.startswith("0"):
            nsn = nsn[1:]
    else:
        nsn = s
    return "+971" + nsn if _UAE_PHONE.fullmatch(nsn) else None


def show_phone(e164):
    """'+971 50 123 4567' for a UAE number in E.164; any other text comes back unchanged."""
    s = e164 if isinstance(e164, str) else ""
    m = _SHOW_MOBILE.fullmatch(s) or _SHOW_LANDLINE.fullmatch(s)
    return "+971 %s %s %s" % m.groups() if m else s


def _read_makani(text):
    s = squeeze(text)
    return s[:5] + " " + s[5:] if _MAKANI.fullmatch(s) else None


def read_po_box(text):
    """The number of a P.O. Box from "P.O. Box 1234", "PO BOX: 1234", "ص.ب ١٢٣٤" or "1234"; None if it is not one."""
    s = _LEADING_ZEROS.sub("", _SPACES.sub("", _PO_PREFIX.sub("", tidy(text), count=1)))
    return s if _PO_BOX.fullmatch(s) else None


def normalize_address(address):
    """Clean an address typed by a person or received from another system.

    Returns {"address": ..., "changes": [...]}. ``address`` has every field of FIELDS as a string
    ("" when absent); ``changes`` lists what was altered or could not be read, as
    {"field", "code"}: country_recognised, emirate_recognised, emirate_unknown, emirate_from_city,
    emirate_from_area, city_same_as_emirate, area_recognised, phone_formatted, phone_unreadable,
    makani_formatted, makani_unreadable, po_box_formatted, po_box_unreadable,
    postal_code_placeholder_removed.

    Nothing is invented: a value that cannot be read stays as typed, for validate_address() to report.
    """
    src = address if isinstance(address, dict) else {}
    a = {f: plain(src.get(f, "")) for f in FIELDS}
    changes = []

    def note(field, code):
        changes.append({"field": field, "code": code})

    if not a["country"]:
        a["country"] = "AE"
    elif name_key(a["country"]) in _COUNTRY_KEYS:
        if a["country"] != "AE":
            note("country", "country_recognised")
        a["country"] = "AE"

    e = None
    if a["emirate"]:
        e = _find_emirate(a["emirate"])
        if e:
            if a["emirate"] != e["iso"]:
                note("emirate", "emirate_recognised")
            a["emirate"] = e["iso"]
        else:
            note("emirate", "emirate_unknown")
    else:
        # forms with one "city" box: people type the emirate there
        for f in ("city", "area"):
            e = _find_emirate(a[f]) if a[f] else None
            if e:
                a["emirate"] = e["iso"]
                a[f] = ""
                note("emirate", "emirate_from_" + f)
                break
    if e and a["city"]:
        c = _find_emirate(a["city"])
        if c and c["iso"] == e["iso"]:
            a["city"] = ""
            note("city", "city_same_as_emirate")

    if e and a["area"]:
        hit = find_area(a["area"], e["iso"])
        if hit and hit[hit["matched"]] != a["area"]:
            a["area"] = hit[hit["matched"]]
            note("area", "area_recognised")

    if a["phone"]:
        p = read_phone(a["phone"])
        if p is None:
            note("phone", "phone_unreadable")
        elif p != a["phone"]:
            a["phone"] = p
            note("phone", "phone_formatted")
    if a["makani"]:
        m = _read_makani(a["makani"])
        if m is None:
            note("makani", "makani_unreadable")
        elif m != a["makani"]:
            a["makani"] = m
            note("makani", "makani_formatted")
    if a["po_box"]:
        b = read_po_box(a["po_box"])
        if b is None:
            note("po_box", "po_box_unreadable")
        elif b != a["po_box"]:
            a["po_box"] = b
            note("po_box", "po_box_formatted")

    # postal code: the UAE has no national one. Stand-ins are dropped; a real value is kept.
    if a["postal_code"]:
        if is_postal_placeholder(a["postal_code"]):
            a["postal_code"] = ""
            note("postal_code", "postal_code_placeholder_removed")
        else:
            a["postal_code"] = one_line(a["postal_code"])
    return {"address": a, "changes": changes}


def validate_address(address, kind="delivery", require=()):
    """Check an address. ``kind`` is "delivery" (a courier must find the door: emirate, area, and
    a building or a street) or "postal" (mail to a P.O. Box: emirate and box number).
    ``require`` adds fields that must be filled, for example ["recipient", "phone"].

    Returns {"valid", "errors", "warnings", "address", "changes"}. ``errors`` is a list of
    {"field", "code"} with the codes required, unknown_emirate, invalid_phone, invalid_makani,
    invalid_po_box, street_or_building, not_uae, too_long. ``warnings`` do not make an address
    invalid: postal_code_not_expected (a postal code outside Abu Dhabi, where it is often a
    P.O. Box number typed in the wrong box) and makani_outside_dubai.
    """
    if kind not in ("delivery", "postal"):
        raise ValueError("unknown kind: %s" % (kind,))
    n = normalize_address(address)
    a, changes = n["address"], n["changes"]
    errors = []
    warnings = []

    def err(field, code):
        errors.append({"field": field, "code": code})

    def unreadable(field):
        return any(c["field"] == field and c["code"].endswith("_unreadable") for c in changes)

    if a["country"] != "AE":
        err("country", "not_uae")
    if not a["emirate"]:
        err("emirate", "required")
    elif a["emirate"] not in _ISOS:
        err("emirate", "unknown_emirate")

    if kind == "postal":
        if not a["po_box"]:
            err("po_box", "required")
    else:
        if not a["area"]:
            err("area", "required")
        if not a["building"] and not a["street"]:
            err("building", "street_or_building")
    for f in require if isinstance(require, (list, tuple)) else ():
        if f in FIELDS and not a[f] and not any(x["field"] == f for x in errors):
            err(f, "required")

    if unreadable("phone"):
        err("phone", "invalid_phone")
    if unreadable("makani"):
        err("makani", "invalid_makani")
    if unreadable("po_box"):
        err("po_box", "invalid_po_box")
    for f, limit in MAX_LENGTH.items():
        if len(a[f]) > limit:
            err(f, "too_long")

    if a["postal_code"] and a["emirate"] != "AE-AZ":
        warnings.append({"field": "postal_code", "code": "postal_code_not_expected"})
    if a["makani"] and not unreadable("makani") and a["emirate"] and a["emirate"] != "AE-DU":
        warnings.append({"field": "makani", "code": "makani_outside_dubai"})

    return {"valid": not errors, "errors": errors, "warnings": warnings, "address": a, "changes": changes}


def is_valid_address(address, kind="delivery", require=()):
    return validate_address(address, kind=kind, require=require)["valid"]


def format_address(address, lang="en", country=True, phone=False, upper=False, marks=True):
    """The address as lines, top to bottom, the way it is written on a parcel.

    lang: "en" or "ar" (the words "Near", "Makani", "P.O. Box", the emirate and the country);
    country: False leaves the country line out, for use inside the UAE;
    phone: True adds the phone number as a last line;
    upper: True writes the P.O. Box, city, emirate and country lines the way the Universal Postal
    Union's sheet does (PO BOX 111 / DUBAI / UNITED ARAB EMIRATES);
    marks: in Arabic lines the Makani number and the phone number are wrapped in the invisible
    isolate marks U+2066 and U+2069, so that "12345 67890" is not shown as "67890 12345" inside
    right-to-left text. Pass False to leave them out.
    Values are printed as they are after normalize_address(); nothing is translated.
    """
    if lang not in ("en", "ar"):
        raise ValueError("unknown lang: %s" % (lang,))
    a = normalize_address(address)["address"]
    ar = lang == "ar"

    def up(s):
        return s.upper() if upper and not ar else s

    def ltr(s):
        return "\u2066" + s + "\u2069" if ar and marks else s

    sep = "\u060c " if ar else ", "
    lines = []
    if a["recipient"]:
        lines.append(a["recipient"])
    if a["organisation"]:
        lines.append(a["organisation"])
    door = sep.join(x for x in (a["unit"], a["building"]) if x)
    if door:
        lines.append(door)
    if a["street"]:
        lines.append(a["street"])
    if a["area"]:
        lines.append(a["area"])
    if a["landmark"]:
        lines.append(("\u0628\u0627\u0644\u0642\u0631\u0628 \u0645\u0646 " if ar else "Near ") + a["landmark"])
    if a["makani"]:
        lines.append(("\u0645\u0643\u0627\u0646\u064a " if ar else "Makani ") + ltr(a["makani"]))
    if a["po_box"]:
        lines.append(("\u0635.\u0628 " if ar else "PO BOX " if upper else "P.O. Box ") + a["po_box"])
    e = next((x for x in EMIRATES if x["iso"] == a["emirate"]), None)
    emirate_name = (e["ar"] if ar else e["en"]) if e else a["emirate"]
    last = sep.join(up(x) for x in (a["city"], emirate_name) if x)
    if last or a["postal_code"]:
        lines.append(" ".join(x for x in (last, a["postal_code"]) if x))
    if country and a["country"] == "AE":
        lines.append(COUNTRY["ar"] if ar else up(COUNTRY["en"]))
    elif country and a["country"]:
        lines.append(a["country"])
    if phone and a["phone"]:
        lines.append(ltr(show_phone(a["phone"])))
    return lines
