"""Shared helpers. The JavaScript twin is js/src/util.js.

Source: Taza (https://taza.ae), uae-address-kit. MIT licence.
"""

import re
import unicodedata

_DIGITS = {}
for _base in (0x0660, 0x06F0, 0xFF10):
    for _i in range(10):
        _DIGITS[_base + _i] = str(_i)

_INVISIBLE = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\u061c]")
# The same whitespace set in both languages (JavaScript's \s and Python's differ on a few control characters).
WS = "\t\n\x0b\x0c\r \u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000"
_SEPARATORS = re.compile("[" + WS + "\\-\u2010-\u2015\u2212./]")
_RUNS = re.compile("[" + WS + "]+")
_EDGES = re.compile("^[" + WS + "]+|[" + WS + "]+$")
_MARKS = re.compile("[\u0300-\u036f\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]")
_ALEFS = re.compile("[\u0623\u0625\u0622\u0671]")
_NOT_NAME = re.compile("[^a-z0-9\u0621-\u064a]+")


def _text(value):
    """A string stays; a whole number becomes its digits; anything else (None, objects, booleans) is ''."""
    if isinstance(value, str):
        return value
    if isinstance(value, int) and not isinstance(value, bool) and abs(value) <= 9007199254740991:
        return str(value)
    return ""


def western_digits(text):
    """Replace Arabic-Indic, Persian and full-width digits with 0-9. Other characters stay."""
    return _text(text).translate(_DIGITS)


def tidy(text):
    """Western digits, no invisible marks, trimmed."""
    return _EDGES.sub("", _INVISIBLE.sub("", western_digits(text)))


def squeeze(text):
    """tidy() and then drop spaces, hyphens (all kinds), dots and slashes used as separators."""
    return _SEPARATORS.sub("", tidy(text))


def one_line(text):
    """tidy() and then turn every run of whitespace into one space."""
    return _RUNS.sub(" ", tidy(text))


def plain(text):
    """Free text as typed: invisible marks removed, whitespace runs turned into one space, trimmed."""
    return _EDGES.sub("", _RUNS.sub(" ", _INVISIBLE.sub("", _text(text))))


def name_key(text):
    """One key for the spellings of a place name: case, accents, Arabic vowel marks, the forms of
    alef, ta marbuta and alef maqsura, spaces and punctuation are ignored."""
    s = unicodedata.normalize("NFKD", tidy(text)).lower()
    s = _MARKS.sub("", s).replace("\u0640", "")
    s = _ALEFS.sub("\u0627", s).replace("\u0629", "\u0647").replace("\u0649", "\u064a")
    return _NOT_NAME.sub("", s)
