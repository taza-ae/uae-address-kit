# Shopify

No postal code to fight with: Shopify's address data for the UAE has no zip in the format and carries the seven
emirates with Arabic names. What is easy to miss is the **neighborhood**: for the UAE it is a required field of its own.
Shopify keeps it at the end of `address2`, after an invisible character (U+2060, word joiner) that tells the
neighborhood from the rest of the line. All of this is in `data/regions/AE.yml` of
[Shopify/worldwide](https://github.com/Shopify/worldwide/blob/main/data/regions/AE.yml), read on 2026-12-24.

When you write an address through the Admin or Storefront API, leave `zip` out, send the emirate as `provinceCode`, and
put the area last in `address2`. `toPlatform` does it:

```js
import { toPlatform } from "uae-address-kit";

const input = toPlatform(address, "shopify");
// { firstName, lastName, address1, address2: "\u2060Al Barsha First", city: "Dubai", provinceCode: "DU", countryCode: "AE", phone }
```

Without the U+2060 the area is read as the second line of the street address, and the neighborhood counts as missing.
We read this in Shopify's published source and did not run it on a live shop.
