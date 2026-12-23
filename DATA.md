# Data dictionary

All data is in [`data/`](data/). `tools/build_data.py` turns it into the modules both packages import
(`js/src/data.js`, `python/src/uae_address_kit/_data.py`); edit the data, never those two files.

## `data/emirates.json`

| Key | Meaning |
|---|---|
| `country` | `code` (ISO 3166-1 alpha-2), names in English and Arabic, and the spellings the country is found under |
| `emirates[].iso` | ISO 3166-2 code, for example `AE-DU` |
| `emirates[].area_codes` | Landline area code or codes |
| `emirates[].abbr` | The abbreviation in everyday use, for example `DXB`, `RAK` |
| `emirates[].en`, `.ar` | Name in English and Arabic |
| `emirates[].aliases` | Other spellings and other systems' codes that are read as this emirate |

## `data/areas/<emirate>.csv`

One row per place. UTF-8, comma separated, header row.

| Column | Meaning |
|---|---|
| `en` | Name in English as the source publishes it |
| `ar` | Name in Arabic as the source publishes it; empty when the source has none |
| `also_en`, `also_ar` | A better-known name for the same place (Dubai only: the official community "Al Barsha South Fourth" is known as "Jumeirah Village Circle") |
| `level` | What the source calls it: `municipality`, `region`, `city`, `district`, `community` |
| `source_name` | Publisher and dataset |
| `source_url` | Where the row can be checked |

## `data/fields.json`

| Key | Meaning |
|---|---|
| `fields[].name` | Field name, the same as in an address object |
| `fields[].type` | `text`, `tel`, `select` or `textarea` |
| `fields[].autocomplete` | The HTML `autocomplete` token |
| `fields[].inputmode`, `.maxlength`, `.placeholder`, `.pattern`, `.dir` | Passed to the input as they are; `dir` is set where a field stays left to right in Arabic |
| `fields[].required` | Whether a delivery address needs it |
| `fields[].show_for` | Present when the field is offered for some emirates only (Makani: Dubai) |
| `fields[].list`, `.prompt` | Where suggestions come from (area); the empty first line of the drop-down (emirate) |
| `fields[].label`, `.hint` | Texts in `en` and `ar` |
| `messages` | Error and warning texts by code, in `en` and `ar` |
| `postal_code` | The optional postal code field and the note shown in its place |

## `data/postal.json`

| Key | Meaning |
|---|---|
| `national_postal_code` | `false` |
| `facts[]` | What is known, each with its source |
| `placeholder` | The stand-in sent where a system refuses an empty value |
| `placeholders_removed` | Words that are removed from a postal code field when typed (zeros and punctuation are recognised by rule) |
| `po_box` | Shortest and longest box number accepted |

## `data/phone.json`

Country code and the patterns of the national significant number for mobiles and landlines.

## `data/platforms.json`

| Key | Meaning |
|---|---|
| `checked` | The day the systems were read |
| `platforms[].id`, `.name`, `.kind` | Identifier, name, and `shop`, `payment` or `library` |
| `platforms[].postal_code` | `absent`, `hidden`, `optional` or `required`, for a UAE address on default settings |
| `platforms[].emirates` | `list` (built-in list of emirates), `none` (free text) or `unknown` |
| `platforms[].send` | What the mapper sends for an empty postal code: `omit` or `placeholder` |
| `platforms[].note` | What to know, in a sentence |
| `platforms[].source` | Key into `sources` |
| `platforms[].payload` | Present for the 12 systems with a mapper: the system's field names and the part of the address each takes |
| `sources` | Title and link of the page or file each system was read in |
| `emirate_code_variants` | Emirate codes that differ from ISO 3166-2 in other systems |

## An address object

Described field by field in [`schema/uae-address.schema.json`](schema/uae-address.schema.json).
