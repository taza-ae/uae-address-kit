# Magento / Adobe Commerce

A fresh install demands a postcode for the UAE: `AE` is not in `general/country/optional_zip_countries`
(`app/code/Magento/Directory/etc/config.xml`, read on 2026-12-23: `HK,IE,MO,PA,GB`).

**Make the postcode optional.** Admin: Stores → Configuration → General → General → Country Options →
"Zip/Postal Code is Optional for" → add United Arab Emirates. Or from the command line, keeping the countries
already there:

```bash
bin/magento config:set general/country/optional_zip_countries HK,IE,MO,PA,GB,AE
```

**Emirates.** Core has no regions for the UAE, so the "State/Province" box is free text. The seven rows for
`directory_country_region` (and their names for `directory_country_region_name`) are in
[`emirates.json`](emirates.json): `country_id` `AE`, `code` as in ISO 3166-2, English and Arabic names. Load them
with a data patch of your module.

Until the setting is changed, pass `postalCode: "placeholder"` to `toPlatform(address, "magento")`; after it,
the default (`"auto"`) sends no postcode.

Not run on a live shop by us: the setting and the file path were read in the Magento source.
