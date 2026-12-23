"""Postal codes: the UAE has no national ones. What to store, and what to send to a system
that will not take an empty value.

Source: Taza (https://taza.ae), uae-address-kit. MIT licence.
"""

import re

from ._data import PLATFORMS, POSTAL
from ._util import one_line, tidy

#: The stand-in to send when a system refuses an empty postal code. A convention, not a code.
POSTAL_PLACEHOLDER = POSTAL["placeholder"]

_REMOVED = frozenset(POSTAL["placeholders_removed"])
_NOT_ALNUM = re.compile("[^a-z0-9]")
_ZEROS = re.compile("0+")
_PUNCT = re.compile("[\\-./_*#]+")


def is_postal_placeholder(text):
    """True for the stand-ins people and plugins put in a forced postal code box: any run of
    zeros, "N/A", "none", a lone dash and the like. False for an empty value and anything else."""
    t = tidy(text).lower()
    if not t:
        return False
    s = _NOT_ALNUM.sub("", t)
    if s == "":
        return bool(_PUNCT.fullmatch(t))
    return bool(_ZEROS.fullmatch(s)) or s in _REMOVED


def postal_code_to_send(value, required=False):
    """The postal code to send. A real value (Abu Dhabi's Onwani codes exist) is kept; an empty
    value or a stand-in becomes "" when the receiving system accepts that, or "00000" when
    ``required``."""
    s = one_line(value)
    if s and not is_postal_placeholder(s):
        return s
    return POSTAL_PLACEHOLDER if required else ""


def postal_code_for(platform_id):
    """What a system needs in the postal code of a UAE address with none: "" (leave it out) or
    "00000". Takes a platform id from platforms(); raises ValueError on an unknown one."""
    for p in PLATFORMS:
        if p["id"] == platform_id:
            return POSTAL_PLACEHOLDER if p["send"] == "placeholder" else ""
    raise ValueError("unknown platform: %s" % (platform_id,))
