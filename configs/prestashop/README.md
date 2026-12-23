# PrestaShop

The install data marks the UAE as needing a zip code, with no format, and gives it no states
(`install-dev/data/xml/country.xml`, read on 2026-12-23: `need_zip_code="1" zip_code_format="" contains_states="0"`).
A customer in Dubai cannot pass the address step without typing something.

**Switch the requirement off.** Back office: International → Locations → Countries → United Arab Emirates →
turn off "Does it need Zip/Postal code?". Or in SQL, with the default table prefix:

```sql
UPDATE ps_country SET need_zip_code = 0, zip_code_format = '' WHERE iso_code = 'AE';
```

**Emirates.** To get a drop-down, set `contains_states = 1` for the country and add the seven states
(International → Locations → States); codes and names in English and Arabic are in
[`../magento/emirates.json`](../magento/emirates.json).

Not run on a live shop by us: the values were read in the PrestaShop source.
