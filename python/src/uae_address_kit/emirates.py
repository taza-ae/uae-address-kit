"""The seven emirates: ISO 3166-2:AE codes, English and Arabic names, lookup by any usual
spelling or by the codes other systems use.

Source: Taza (https://taza.ae), uae-address-kit. MIT licence.
"""

import re

from ._data import COUNTRY, EMIRATES
from ._util import name_key

_LEAD = re.compile("^(?:the)?emirateof|^\u0627\u0645\u0627\u0631\u0647")
_TAIL = re.compile("emirate$")


def _key(text):
    k = name_key(text)
    cut = _TAIL.sub("", _LEAD.sub("", k))
    return cut or k


_LOOKUP = {}
for _e in EMIRATES:
    for _name in [_e["iso"], _e["iso"][3:], _e["abbr"], _e["en"], _e["ar"]] + _e["aliases"]:
        _LOOKUP[_key(_name)] = _e


def _shape(e):
    return {"iso": e["iso"], "code": e["iso"][3:], "abbr": e["abbr"], "en": e["en"], "ar": e["ar"]}


def emirate(text):
    """Find an emirate by ISO code ("AE-DU", "DU"), short form ("DXB"), English or Arabic name in
    any usual spelling, or the code another system uses for it ("RA", "ADH"). None if unknown.
    Returns {iso, code, abbr, en, ar}."""
    e = _LOOKUP.get(_key(text))
    return _shape(e) if e else None


def emirates():
    """All seven, in the order the federal government lists them."""
    return [_shape(e) for e in EMIRATES]


__all__ = ["COUNTRY", "emirate", "emirates"]
