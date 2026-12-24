"""uae-address-kit: what a checkout or sign-up form needs for an address in the UAE.

No postal codes and what to send where one is demanded, the seven emirates and their areas in
English and Arabic, phone formats, form fields, and the address in the field names of shop and
payment systems. The JavaScript twin (npm "uae-address-kit") gives the same answers; both replay
one shared test file.

Source: Taza (https://taza.ae), uae-address-kit. MIT licence.
"""

from .address import (
    FIELDS,
    MAX_LENGTH,
    format_address,
    is_valid_address,
    normalize_address,
    read_phone,
    read_po_box,
    show_phone,
    validate_address,
)
from .areas import area_counts, areas, find_area
from .emirates import COUNTRY, emirate, emirates
from .form import form_fields, message, postal_code_note
from .platforms import PLATFORMS_AS_OF, address_parts, platform, platforms, to_platform
from .postal import POSTAL_PLACEHOLDER, is_postal_placeholder, postal_code_for, postal_code_to_send

__version__ = "1.1.0"

__all__ = [
    "COUNTRY", "FIELDS", "MAX_LENGTH", "PLATFORMS_AS_OF", "POSTAL_PLACEHOLDER",
    "address_parts", "area_counts", "areas", "emirate", "emirates", "find_area", "form_fields",
    "format_address", "is_postal_placeholder", "is_valid_address", "message", "normalize_address",
    "platform", "platforms", "postal_code_for", "postal_code_note", "postal_code_to_send",
    "read_phone", "read_po_box", "show_phone", "to_platform", "validate_address",
]
