# UAE addresses in ten minutes

For someone building a checkout, a sign-up form or a delivery flow that must work in the United Arab Emirates.
Each statement names where it comes from; the links are in [`SOURCES.md`](SOURCES.md).

## 1. There is no postal code

The Universal Postal Union's addressing sheet for the UAE shows an address of four lines: recipient, `PO BOX` and a
number, the city, the country. No postcode. Google's address data for the country (the data behind Chrome's and
Android's address forms) has no postal code in the format and marks only the address lines and the emirate as
required.

One exception to know: Abu Dhabi's Onwani addressing system lists a "Postal Code" among the parts of an address. So
a customer in Abu Dhabi may have a real one.

**Do:** leave the field out, or make it optional and unlabelled as required. Keep a value if one is typed.
**Do not:** require it, validate it against a pattern, or pre-fill it.

## 2. When a system insists

Some systems refuse an empty postal code. Of the 22 read for [`PLATFORMS.md`](PLATFORMS.md), six do by default:
Magento and PrestaShop (both can be switched off in settings, see [`configs/`](configs/)), BigCommerce and Wix
(cannot be changed by the merchant), PayTabs on its direct card route, and Tabby.

No official body tells people what to type instead. `00000` has the best footing: Tabby's own sample request for a
Dubai address sends it, and django-localflavor accepts nothing else for the country. Two payment companies, Telr and
PayTabs, warn that pre-set values can cause trouble with card checks, so the stand-in belongs only where the system
leaves no choice.

**Do:** store the address without it, and add the stand-in at the moment of sending, for that system only
(`toPlatform(address, "tabby")` does this). **Do not:** save `00000` in your database: it will travel to systems that
would have been happier with nothing, and it makes Abu Dhabi's real codes impossible to tell apart from filler.

If you take card payments: do not decline UAE cards because the postal code check failed. There is nothing for the
bank to compare with.

## 3. Ask for the emirate, then the area

The country is a federation of seven emirates: Abu Dhabi, Dubai, Sharjah, Ajman, Umm Al Quwain, Ras Al Khaimah,
Fujairah. An emirate and its main city usually share a name, so a separate "City" box mostly collects the same word
twice. Google's format for the country has no city line at all.

**Do:** one drop-down for the emirate; store the ISO 3166-2 code (`AE-DU`). Then a free-text **area** (community or
district) with suggestions. Show a city box only if you deliver to towns that are not the emirate's own city, such as
Al Ain in Abu Dhabi or Khor Fakkan in Sharjah.

Codes are not the same everywhere: ISO has `AZ` for Abu Dhabi, `RK` for Ras Al Khaimah and `UQ` for Umm Al Quwain;
FedEx's tables have `AB`, `RA` and `UM`; OpenCart 4.0.2.3 has `ADH`; django-localflavor has `RA`. Read them all,
write ISO.

When a system has "city" and "state" and wants both, send the emirate's name in both unless you have a real town.

## 4. The address is a place description

A typical delivery address: flat 1203, a building name, an area. Street names exist and are signposted, but
people navigate by building and community, and couriers call the recipient. So:

- **Building or villa** and **area** are the core. Require the area and either a building or a street.
- **Flat or office** is its own short field.
- **Landmark** ("near the metro station") is normal and useful. Give it a field of its own so it does not end up in
  the street line.
- **Phone** is part of the address in practice. Require it for deliveries.
- **Makani** is Dubai's 10-digit number for a building entrance, printed on a plate by the door. It is exact where a
  building name is not. Offer it as an optional field for Dubai only; write it as `12345 67890`.

## 5. P.O. Boxes

Post is delivered to P.O. Boxes, which belong to a person or, more often, an employer. A box number is one to six
digits with the emirate; it has no street. Couriers do not deliver to boxes.

**Do:** offer the box as an optional field, and accept an address that has only a box and an emirate when you are
collecting a postal or billing address. Read `P.O. Box 1234`, `PO BOX 1234`, `ص.ب ١٢٣٤` as the same thing and store
the digits.

## 6. Phone numbers

Country code `+971`. Mobile numbers are `5X` and seven digits, with X one of 0, 2, 3, 4, 5, 6, 8; written
nationally with a leading zero (`050 123 4567`). Landlines are a one-digit area code (2 Abu Dhabi, 3 Al Ain,
4 Dubai, 6 Sharjah, Ajman and Umm Al Quwain, 7 Ras Al Khaimah, 9 Fujairah) and seven digits. People type every
variant: `0501234567`, `+971 50 123 4567`, `00971…`, `971…`, `+971 (0)50…`, and Arabic digits.

**Do:** accept all of them and store E.164 (`+971501234567`). Accept numbers of other countries too: many residents
keep a foreign number. **Do not** infer the mobile operator from the prefix: numbers move between operators.

## 7. Arabic and direction

- Set `lang` and `dir="rtl"` on the page (or the form) for Arabic. Do not flip the layout with CSS alone.
- Free-text fields (`name`, `building`, `area`, `notes`): `dir="auto"`, so that a Latin name typed in the Arabic form
  still starts on the correct side.
- Numbers that are codes (`phone`, `makani`, `po_box`, a postal code): `dir="ltr"`, aligned to the start of the
  field. `type="tel"` is left to right by the HTML specification; the others are not. Add
  `unicode-bidi: bidi-override` in CSS for these fields: without it, a phone typed in Arabic digits with spaces
  (`٠٥٠ ١٢٣ ٤٥٦٧`) shows its groups in reverse order even in a left-to-right field.
- Digits may arrive as ٠١٢٣٤٥٦٧٨٩ or ۰۱۲۳۴۵۶۷۸۹. Convert them before validating codes; leave them alone in names
  and building names.
- When you print an address in Arabic, wrap phone and Makani numbers in direction isolates (U+2066 … U+2069), or the
  two groups of a Makani number swap places on screen. `formatAddress(..., { lang: "ar" })` does this.
- Use logical CSS properties (`margin-inline-start`, `padding-inline-end`) so one stylesheet serves both directions.

## 8. Accessibility

- A visible `<label for>` for every field; placeholders are examples, not labels.
- `autocomplete`: `name`, `tel`, `address-level1` (emirate), `address-level2` (city), `address-level3` (area),
  `address-line1`, `address-line2`. Browsers and password managers then fill the form correctly.
- Mark optional fields in words; do not rely on an asterisk.
- On an error: set `aria-invalid`, tie the message to the field with `aria-describedby`, list all errors at the top
  in a region with `role="alert"`, move focus there, and link each line to its field.
- Touch targets of at least 44 px and a 16 px font in inputs, so that phones do not zoom the page.

The [demo](https://taza-ae.github.io/uae-address-kit/) does all of the above in one file you can read:
[`docs/index.html`](docs/index.html).

## 9. A checklist

1. No required postal code. Stand-in only at the moment of sending, only where refused.
2. Emirate as a list, stored as ISO 3166-2. No separate required city.
3. Area required; building or street required; flat, landmark, Makani (Dubai), P.O. Box optional.
4. Phone required for delivery, stored as E.164, foreign numbers allowed.
5. English and Arabic, with direction set per field.
6. Arabic digits accepted in every code field.
7. Card payments: no decline on a failed postal code check.

---

Source: Taza (https://taza.ae), uae-address-kit. This guide is under CC BY 4.0.
