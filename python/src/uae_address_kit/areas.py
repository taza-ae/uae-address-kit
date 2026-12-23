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
    for _field in ("en", "ar", "also_en", "also_ar"):
        for _row in _rows:
            _k = name_key(_row[_field]) if _row.get(_field) else ""
            if _k and _k not in _m:
                _m[_k] = (_row, _field)
    _INDEX[_iso] = _m


def areas(emirate):
    """The areas of one emirate (any spelling or code of the emirate), in English alphabetical
    order: [{en, ar, also_en?, also_ar?}]. "also" is the name a place is better known under
    (Al Barsha South Fourth is Jumeirah Village Circle). An unknown emirate gives []."""
    e = _find_emirate(emirate)
    return [dict(row) for row in AREAS[e["iso"]]] if e else []


def find_area(text, emirate=None):
    """Find an area by its English, Arabic or better-known name, ignoring case, marks and
    punctuation. With an emirate, looks only there; without one, the name must exist in exactly
    one emirate. Returns {emirate, en, ar, also_en?, also_ar?, matched}, where matched names the
    column that matched, or None."""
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
            out.update(hit[0])
            out["matched"] = hit[1]
            hits.append(out)
    return hits[0] if len(hits) == 1 else None


def area_counts():
    """How many areas each emirate's list has: {"AE-DU": 232, ...}."""
    return {iso: len(rows) for iso, rows in AREAS.items()}
