"""A checkout handler in a few lines: clean what the customer typed, show errors in their
language, and hand the address to the payment system in its own field names.

    python3 examples/checkout.py
"""

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "python" / "src"))  # not needed after pip install

from uae_address_kit import format_address, message, to_platform, validate_address  # noqa: E402

typed = {
    "recipient": "سارة أحمد",
    "phone": "٠٥٠ ١٢٣ ٤٥٦٧",
    "emirate": "الشارقة",
    "area": "المجاز",
    "building": "برج النخيل",
    "postal_code": "00000",  # typed because some other form once insisted
}

result = validate_address(typed, require=["recipient", "phone"])
if not result["valid"]:
    for e in result["errors"]:
        print("%s: %s" % (e["field"], message(e["code"], "ar")))
    sys.exit(1)

print("Stored:", json.dumps(result["address"], ensure_ascii=False))
print("Label:\n  " + "\n  ".join(format_address(result["address"], lang="ar")))
print("PayPal:", json.dumps(to_platform(result["address"], "paypal", lang="ar"), ensure_ascii=False))
print("PayTabs:", json.dumps(to_platform(result["address"], "paytabs"), ensure_ascii=False))
