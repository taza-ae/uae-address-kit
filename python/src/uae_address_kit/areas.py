"""Areas of an emirate, for the "area" box of a form: a list to suggest from, never a list to
reject against. People also type names of projects and compounds that no official list has.

Source: Taza (https://taza.ae), uae-address-kit. MIT licence. Where each list comes from: SOURCES.md.
"""

from ._data import AREAS
from ._util import name_key
from .emirates import emirate as _find_emirate

_INDEX = {}
for _iso, _rows in AREAS.items():
    _m = {}
    for _field in ("en", "ar", "also_en", "also_ar", "spellings", "short"):
        for _row in _rows:
            _texts = _row.get(_field) or []
            for _text in [_texts] if isinstance(_texts, str) else _texts:
                _k = name_key(_text)
                if _k and _k not in _m:
                    # a short form stands for the name; every other spelling is a name to write as it is
                    _m[_k] = (_row, _field, _row.get("also_en", _row["en"]) if _field == "short" else _text)
    _INDEX[_iso] = _m


def _copy(row):
    return {k: list(v) if isinstance(v, list) else v for k, v in row.items()}


def areas(emirate):
    """The areas of one emirate (any spelling or code of the emirate), in English alphabetical
    order: [{en, ar, also_en?, also_ar?, spellings?, short?}]. "also" is the name a place is better
    known under (Al Barsha South Fourth is Jumeirah Village Circle), "spellings" are other ways
    people write it ("Al Quoz 1"), "short" its abbreviations ("JVC"). An unknown emirate gives []."""
    e = _find_emirate(emirate)
    return [_copy(row) for row in AREAS[e["iso"]]] if e else []


def find_area(text, emirate=None):
    """Find an area by its English, Arabic or better-known name, another spelling of it or its
    abbreviation, ignoring case, marks and punctuation. With an emirate, looks only there; without
    one, the name must exist in exactly one emirate. Returns {emirate, en, ar, also_en?, also_ar?,
    spellings?, short?, matched, name}, or None. matched is the key that matched; name is what to
    write on the label: the matched name in its proper spelling, or the full name when an
    abbreviation matched ("JVC": Jumeirah Village Circle)."""
    k = name_key(text)
    if not k:
        return None
    if emirate is None or emirate == "":
        isos = list(_INDEX)
    else:
        e = _find_emirate(emirate)
        if not e:
            return None
        isos = [e["iso"]]
    hits = []
    for iso in isos:
        hit = _INDEX[iso].get(k)
        if hit:
            out = {"emirate": iso}
            out.update(_copy(hit[0]))
            out["matched"] = hit[1]
            out["name"] = hit[2]
            hits.append(out)
    return hits[0] if len(hits) == 1 else None


def area_counts():
    """How many areas each emirate's list has: {"AE-DU": 232, ...}."""
    return {iso: len(rows) for iso, rows in AREAS.items()}
