# Changelog

## 1.1.1

No change to the data, the tables or the code: the release that is archived on Zenodo, so that this work can be cited
by DOI.

## 1.1.0

- The names people type are found: Dubai Marina, Deira, Bur Dubai, Al Barsha, Al Quoz, Jumeirah, Dubai Hills Estate,
  Discovery Gardens, International City, Arabian Ranches and 58 more, with their abbreviations (JVC, JVT, JLT, JBR, DIFC,
  DSO, DIP, DMC) and usual spellings ("Al Barsha 1", "Umm Suqeim 2", "Jebel Ali"). In 1.0.0 `findArea` gave `null`.
- `findArea` / `find_area` returns `name`, what to print on the label, and `matched` may be `spellings` or `short`.
  Rows of `areas()` may carry `spellings` and `short`.
- Arabic area names are in ordinary spelling. In 1.0.0 the list held the register's hurried one, and a customer who
  typed الخليج التجاري or البرشاء الأولى correctly had it replaced by الخليج التجارى and البرشاء الاولى. The register's
  spelling stays in the new column `ar_source`.
- Shopify: the neighborhood is a required field of its own for the UAE. The payload now puts the area at the end of
  `address2` behind U+2060, as Shopify stores it.
- `addressParts` / `address_parts` has a new part, `line2_area_last`.
- The npm and PyPI pages hold the whole documentation.
- 377 areas (309 before), 503 shared test cases.

## 1.0.0

First release.

- JavaScript and Python packages with the same functions: `validateAddress`, `normalizeAddress`, `formatAddress`,
  `toPlatform`, `formFields`, `areas`, `findArea`, `emirate`, `readPhone`, `readPoBox`, `postalCodeToSend` and others.
- Data: seven emirates, 309 areas in English and Arabic, 12 form fields with texts in both languages, 22 shop,
  payment and address systems.
- JSON Schema of a stored address, shop configurations, a bilingual demo form, and a guide.
