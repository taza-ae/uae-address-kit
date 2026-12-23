# Shopify

Nothing to fix. Shopify's address data for the UAE has no zip in the format and carries the seven emirates
with Arabic names (`data/regions/AE.yml` in `Shopify/worldwide`, read on 2026-12-23).

When you write an address through the Admin or Storefront API, leave `zip` out and send the emirate as
`provinceCode`:

```js
import { toPlatform } from "uae-address-kit";

const input = toPlatform(address, "shopify");
// { firstName, lastName, address1, address2, city: "Dubai", provinceCode: "DU", countryCode: "AE", phone }
```
