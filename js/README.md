# uae-address-kit

What a checkout or sign-up form needs for a UAE address: no postal code and what to send where one is demanded,
emirates and areas in English and Arabic, phone formats, form fields, and payloads for shop and payment systems.

```bash
npm install uae-address-kit
```

```js
import { validateAddress, toPlatform } from "uae-address-kit";

const { valid, address } = validateAddress({ emirate: "Dubai", area: "Al Barsha First", building: "Palm View Tower", postal_code: "00000" });
address.postal_code;            // "": the stand-in is removed
toPlatform(address, "stripe");  // no postal_code
toPlatform(address, "tabby");   // zip: "00000", because Tabby refuses an empty one
```

Area names come from official open data; the licence notes are in SOURCES.md of the repository.

Full documentation, sources and a live demo: https://github.com/taza-ae/uae-address-kit

Python twin: `pip install uae-address-kit`. Same functions, same answers, one shared test set. No dependencies.

Source: Taza (https://taza.ae), uae-address-kit. MIT licence. Taza is a free map of Dubai homes with sale prices and rents:
https://taza.ae/
