"""The fields of a UAE address form, ready to render: order, labels and hints in English or
Arabic, autofill tokens, keyboards, text direction.

Source: Taza (https://taza.ae), uae-address-kit. MIT licence.
"""

from ._data import EMIRATES, FORM
from .emirates import emirate as _find_emirate


def _lang(lang):
    if lang not in ("en", "ar"):
        raise ValueError("unknown lang: %s" % (lang,))


def _resolve(f, lang):
    out = {
        "name": f["name"],
        "type": f.get("type", "text"),
        "required": bool(f.get("required")),
        "autocomplete": f.get("autocomplete", "off"),
        "label": f["label"][lang],
    }
    for k in ("hint", "prompt", "note"):
        if k in f:
            out[k] = f[k][lang]
    for k in ("inputmode", "dir", "maxlength", "pattern", "placeholder", "list"):
        if k in f:
            out[k] = f[k]
    return out


def form_fields(lang="en", emirate="", postal_code=False):
    """The form's fields in display order, in one language.

    lang: "en" or "ar";
    emirate: when given, fields that belong to other emirates are left out (Makani is Dubai's);
    postal_code: True adds an optional postal code field at the end, for checkouts that must
    store one. By default there is none.
    Each field: {name, type, required, autocomplete, label, hint?, prompt?, inputmode?, dir?,
    maxlength?, pattern?, placeholder?, list?, options?}. The emirate field carries
    options: [{"value": "AE-DU", "label": "Dubai"}].
    """
    _lang(lang)
    e = _find_emirate(emirate) if emirate else None
    out = []
    for f in FORM["fields"]:
        if "show_for" in f and e and e["iso"] not in f["show_for"]:
            continue
        field = _resolve(f, lang)
        if f["name"] == "emirate":
            field["options"] = [{"value": x["iso"], "label": x[lang]} for x in EMIRATES]
        out.append(field)
    if postal_code:
        out.append(_resolve(FORM["postal_code"], lang))
    return out


def message(code, lang="en"):
    """The text of an error or warning code in English or Arabic; the code itself if there is no text."""
    _lang(lang)
    m = FORM["messages"].get(code) if isinstance(code, str) else None
    return m[lang] if m else str(code)


def postal_code_note(lang="en"):
    """The sentence to show where other countries have a postal code box."""
    _lang(lang)
    return FORM["postal_code"]["note"][lang]
