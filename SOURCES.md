# Sources

Every list and rule in this kit, where it comes from, and on what terms. Read on 2026-12-23 and 2026-12-24.

## Postal codes and address format

| What | Source | Terms |
|---|---|---|
| Address layout for international mail; deliveries to P.O. Boxes; no postcode line | Universal Postal Union, [addressing sheet for the United Arab Emirates](https://www.upu.int/UPU/media/upu/PostalEntitiesFiles/addressingUnit/areEn.pdf) | Described and linked; the example layout is quoted in a test |
| Address format, required parts and emirate list for AE | Google address data service, [AE](https://chromium-i18n.appspot.com/ssl-address/data/AE) | CC BY 4.0 (libaddressinput); facts cited |
| Postal code as a part of an Abu Dhabi address | Department of Municipalities and Transport, [Onwani](https://pages.dmt.gov.ae/en/onwani) | Described and linked |
| Makani number: 10 digits, Dubai | Dubai Municipality, [Makani](https://www.makani.ae/) | Described and linked; no Makani data is shipped |
| Field direction, language and autocomplete | [HTML Standard](https://html.spec.whatwg.org/multipage/dom.html#the-dir-attribute); W3C, [Structural markup and right-to-left text in HTML](https://www.w3.org/International/questions/qa-html-dir), [WCAG 2.2 technique H98](https://www.w3.org/WAI/WCAG22/Techniques/html/H98) | Cited |

## Phone numbers

| What | Source | Terms |
|---|---|---|
| Mobile and landline ranges | Telecommunications and Digital Government Regulatory Authority, national numbering plan; cross-checked with Google's [libphonenumber](https://github.com/google/libphonenumber) through [uae-validators](https://github.com/taza-ae/uae-validators) | Facts cited; no code or data copied |

## Emirates

Names in English and Arabic and ISO 3166-2 codes: ISO 3166-2:AE as shown by Google's address data and Shopify's
region data. Other spellings and codes were collected from the systems listed in [`PLATFORMS.md`](PLATFORMS.md), the
Universal Postal Union sheet and the federal open data portal.

## Areas

Each row of [`data/areas/*.csv`](data/areas/) names its own source in the columns `source_name` and `source_url`.

| Emirate | Rows | Source | Terms | Credit asked |
|---|---|---|---|---|
| Dubai | 232 | Dubai Land Department's community list (Dubai open data), through our public [dubai-area-names](https://github.com/taza-ae/dubai-area-names) | Open data; our compilation CC BY 4.0 | Dubai Land Department; Taza |
| Dubai, names in everyday use | 68 | Dubai Land Department's project registers, through dubai-area-names (38 names); [Wikidata](https://www.wikidata.org/) (30 names, linked one by one). Names, spellings and abbreviations only | as above; Wikidata CC0 | Dubai Land Department; Taza |
| Abu Dhabi | 39 | Department of Municipalities and Transport, [Abu Dhabi Open Data Platform](https://data.abudhabi/opendata/): 3 municipalities and 36 of the 216 districts | [Abu Dhabi Government Open Data License](https://data.abudhabi/opendata/addata_open_license) | "Contains information licensed under this license." |
| Sharjah | 14 | Department of Statistics and Community Development, [open data](https://opendataadmin.dscd.ae/), business licences by municipality (9 municipalities, 2 regions); 3 districts from Emirates Post on Bayanat | [DSCD terms of use](https://dscd.ae/en/terms-of-use/): reuse without permission when the source is cited; Bayanat CC BY 4.0 | Department of Statistics and Community Development, Sharjah |
| Ajman | 4 | Federal datasets on [Bayanat](https://bayanat.ae/): Emirates Post Group, post office locations; General Authority of Islamic Affairs, Endowments and Zakat, campaigns by city | [CC BY 4.0](https://bayanat.ae/en/Copyright) | "Bayanat Portal – UAE Open Data Platform" |
| Umm Al Quwain | 2 | Same two Bayanat datasets | CC BY 4.0 | as above |
| Ras Al Khaimah | 9 | Same two Bayanat datasets | CC BY 4.0 | as above |
| Fujairah | 9 | Government of Fujairah, population estimates by area, on Bayanat (4 rows, English only); the same two Bayanat datasets (5 rows) | CC BY 4.0 | as above |

How the rows were made: place names were taken as published. Post office names had the words "Post Office" /
"مكتب بريد" removed. Abu Dhabi names published in capitals were set in title case. The choice of 36 Abu
Dhabi districts out of 216 is ours: the larger communities, as we know them, not a ranking by the source, which has
the full list.
Arabic names are printed in ordinary spelling, and the source's own spelling stays in the column `ar_source`: 111 names
differ, nearly all in a final ه for ة, a final ى for ي, or a missing hamza. A few names that the register transliterates
are given as Wikidata has them (واحة دبي للسيليكون). Nothing was translated by us: where a source has no Arabic name, the
cell is empty.

**Looked at and not copied**, because the pages carry no terms that allow reuse: the area pages of u.ae, Ajman
Statistics Center, Ras Al Khaimah Municipality and Fujairah Statistics Center. They are the places to look for
longer lists of those emirates.

## Shop and payment systems

One source per system, linked in the last column of [`PLATFORMS.md`](PLATFORMS.md) and stored in
[`data/platforms.json`](data/platforms.json) under `sources`: the system's own source code where it is public
(WooCommerce, Magento, PrestaShop, OpenCart, Shopify's `worldwide`, commerceguys/addressing, django-localflavor),
otherwise its API specification or documentation. Only facts were taken (which field is required, which codes are
used); no code was copied. Product names belong to their owners and are used to say what the kit works with.

## What is ours

Field set, labels, hints and error texts in both languages, normalising, validating and formatting rules, payload
mappers, the schema, the demo, the guide and the tests were written by Taza for this kit.
