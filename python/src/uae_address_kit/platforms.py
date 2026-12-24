"""A UAE address in the field names of shop and payment systems, and what each system does
with the postal code.

Source: Taza (https://taza.ae), uae-address-kit. MIT licence. Facts and their sources: PLATFORMS.md.
"""

from ._data import EMIRATES, PLATFORMS, PLATFORMS_CHECKED, POSTAL
from .address import normalize_address

#: The date the platform facts were read, "YYYY-MM-DD".
PLATFORMS_AS_OF = PLATFORMS_CHECKED


def _facts(p):
    return {
        "id": p["id"], "name": p["name"], "kind": p["kind"], "postal_code": p["postal_code"],
        "emirates": p["emirates"], "send": p["send"], "note": p["note"], "has_payload": "payload" in p,
    }


def platforms():
    """What each system does with a UAE address: [{id, name, kind, postal_code, emirates, send,
    note, has_payload}]. postal_code is "absent", "hidden", "optional" or "required"; send is what
    goes in the postal code of an address without one, "omit" or "placeholder"."""
    return [_facts(p) for p in PLATFORMS]


def platform(platform_id):
    """One system by id, or None."""
    for p in PLATFORMS:
        if p["id"] == platform_id:
            return _facts(p)
    return None


def address_parts(address, lang="en"):
    """The parts of an address that payloads are built from. ``lang`` picks the language of the
    emirate name and of the words "Near", "Makani" and "P.O. Box".

    line1: flat, building and street (or the P.O. Box when there is nothing else);
    line2: area, landmark, Makani number, P.O. Box;
    line2_area_last: the same as line2 with the area at the end behind an invisible U+2060, the way
    Shopify keeps the neighbourhood inside address2;
    lines: [line1, line2] without empty ones; street: the same in one string;
    city: the city if given, otherwise the emirate's name (each emirate is named after its city);
    city_given: only what was given;
    emirate_code "DU", emirate_iso "AE-DU", emirate_name "Dubai";
    name, first_name (first word), last_name (the rest), names: [name].
    """
    if lang not in ("en", "ar"):
        raise ValueError("unknown lang: %s" % (lang,))
    a = normalize_address(address)["address"]
    ar = lang == "ar"
    sep = "\u060c " if ar else ", "
    box = (("\u0635.\u0628 " if ar else "P.O. Box ") + a["po_box"]) if a["po_box"] else ""
    line1 = sep.join(x for x in (a["unit"], a["building"], a["street"]) if x)
    besides = [x for x in (
        (("\u0628\u0627\u0644\u0642\u0631\u0628 \u0645\u0646 " if ar else "Near ") + a["landmark"]) if a["landmark"] else "",
        (("\u0645\u0643\u0627\u0646\u064a " if ar else "Makani ") + a["makani"]) if a["makani"] else "",
        box,
    ) if x]
    line2 = sep.join(([a["area"]] if a["area"] else []) + besides)
    area_last = ", ".join(besides + [""]) + "\u2060" + a["area"] if a["area"] else line2
    if not line1:
        line1, line2, area_last = line2, "", ""
    e = next((x for x in EMIRATES if x["iso"] == a["emirate"]), None)
    emirate_name = (e["ar"] if ar else e["en"]) if e else ""
    lines = [x for x in (line1, line2) if x]
    first, space, rest = a["recipient"].partition(" ")
    return {
        "name": a["recipient"],
        "first_name": first,
        "last_name": rest,
        "names": [a["recipient"]] if a["recipient"] else [],
        "organisation": a["organisation"],
        "phone": a["phone"],
        "line1": line1,
        "line2": line2,
        "line2_area_last": area_last,
        "lines": lines,
        "street": sep.join(lines),
        "city": a["city"] or emirate_name,
        "city_given": a["city"],
        "emirate_code": e["iso"][3:] if e else "",
        "emirate_iso": e["iso"] if e else "",
        "emirate_name": emirate_name,
        "po_box": a["po_box"],
        "postal_code": a["postal_code"],
        "country": a["country"],
        "lang": lang,
    }


def to_platform(address, platform_id, lang="en", postal_code="auto"):
    """The address as the payload of one system: to_platform(address, "stripe") gives
    {"name", "phone", "address": {"line1", "line2", "city", "state", "country"}}.

    lang: "en" or "ar";
    postal_code: "auto" sends what the system needs ("00000" only where an empty value is
    refused), "omit" never sends a stand-in, "placeholder" always does.
    A postal code that is in the address (Abu Dhabi's Onwani codes) is always sent as it is.
    Empty values are left out of the payload. Raises ValueError for a system without a payload:
    see platforms().
    """
    p = next((x for x in PLATFORMS if x["id"] == platform_id), None)
    if p is None:
        raise ValueError("unknown platform: %s" % (platform_id,))
    if "payload" not in p:
        raise ValueError("no payload for platform: %s" % (platform_id,))
    if postal_code not in ("auto", "omit", "placeholder"):
        raise ValueError("unknown postal_code option: %s" % (postal_code,))
    parts = address_parts(address, lang)
    if not parts["postal_code"]:
        stand = postal_code == "placeholder" or (postal_code == "auto" and p["send"] == "placeholder")
        parts["postal_code"] = POSTAL["placeholder"] if stand else ""
    out = {}
    for path, token in p["payload"].items():
        value = token[1:] if token.startswith("=") else parts[token]
        if value == "" or value == []:
            continue
        keys = path.split(".")
        node = out
        for k in keys[:-1]:
            node = node.setdefault(k, {})
        node[keys[-1]] = list(value) if isinstance(value, list) else value
    return out
