<p align="center">
  <a href="https://taza.ae/?utm_source=pypi&utm_medium=referral&utm_campaign=uae-address-kit&utm_content=readme-cover"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/taza-ae/uae-address-kit/main/img/cover-dark.webp"><img src="https://raw.githubusercontent.com/taza-ae/uae-address-kit/main/img/cover.webp" alt="UAE address kit by taza.ae: the Taza octopus holds up a card with the title in English and Arabic, a parcel, a door plate and a key." width="100%"></picture></a>
</p>

# uae-address-kit: UAE addresses for checkout and sign-up forms, in Python

Emirate and area lists, postal code, phone and address validation for a UAE checkout form, in English and Arabic.
The United Arab Emirates has no national postal codes, most deliveries go to a building in a named area, and half of
your customers type in Arabic. Forms built for other countries get all three wrong. This kit is what a form needs
to get them right: the rules, the lists, the field set, and the same address in the field names of the shop and
payment systems you send it to. JavaScript and Python, no dependencies, one shared test set.

**[Repository](https://github.com/taza-ae/uae-address-kit)** · [Try the form](https://taza-ae.github.io/uae-address-kit/) · [Guide](https://github.com/taza-ae/uae-address-kit/blob/main/GUIDE.md) · [Sources](https://github.com/taza-ae/uae-address-kit/blob/main/SOURCES.md) · [Open the map of Dubai homes](https://taza.ae/?utm_source=pypi&utm_medium=referral&utm_campaign=uae-address-kit&utm_content=readme)

```bash
pip install uae-address-kit
```

Python 3.9 or newer, typed. JavaScript twin: `npm install uae-address-kit`, with the same functions and the same answers.

## Use it

```python
from uae_address_kit import validate_address, format_address, to_platform, find_area, areas, form_fields, postal_code_for

result = validate_address({
    "recipient": "Sara Ahmed", "phone": "050 123 4567", "emirate": "Dubai",
    "area": "JVC", "building": "Palm View Tower", "unit": "Flat 1203", "postal_code": "00000",
})
address = result["address"]
result["valid"], address["area"], address["phone"], address["postal_code"]
# (True, 'Jumeirah Village Circle', '+971501234567', '')

format_address(address)          # ['Sara Ahmed', 'Flat 1203, Palm View Tower', 'Jumeirah Village Circle', 'Dubai', 'United Arab Emirates']
to_platform(address, "stripe")   # {'name', 'phone', 'address': {'line1', 'line2', 'city', 'state', 'country'}}: no postal_code
to_platform(address, "tabby")    # {'city', 'address', 'zip': '00000'}: Tabby refuses an empty zip
postal_code_for("paytabs")       # '00000': what to put when the address has no postal code

find_area("JLT", "Dubai")["name"]              # 'Jumeirah Lake Towers'
find_area("البرشاء الأولى", "دبي")["en"]          # 'Al Barsha First'
areas("Sharjah")                               # [{'en', 'ar'}, ...] to suggest from
form_fields(lang="ar", emirate="AE-DU")        # labels, hints, autocomplete, input types, direction
```

## Three things forms get wrong

| | What is true | What the kit does |
|---|---|---|
| **Postal code** | There is none for the country. The Universal Postal Union's sheet for the UAE has no postcode line, and Google's address data for AE has none either. Abu Dhabi's Onwani system does list a postal code, so a real one can turn up. | Never asks for one. Keeps a real one. Removes stand-ins people were once forced to type (`00000`, `N/A`, `-`). Puts `00000` back only for the systems that refuse an empty value, and tells you which those are. |
| **Emirate, not city** | The country has seven emirates; "Dubai" is both an emirate and its city. Systems disagree on codes: ISO says `RK` and `AZ`, FedEx says `RA` and `AB`, OpenCart 4.0.2.3 says `ADH`. | One field, the emirate. Reads names in English and Arabic and every code variant found, writes ISO 3166-2. A city line appears only for towns that are not the emirate's own city (Al Ain, Khor Fakkan). |
| **Arabic** | Names and areas are typed right to left; phones, Makani numbers and box numbers stay left to right even inside Arabic text, and digits may arrive as ٠١٢٣. | Labels, hints and error texts in both languages, the right `dir` for every field, Arabic digits read, and direction marks around numbers in Arabic address lines so they do not flip. |

<p align="center">
  <a href="https://taza-ae.github.io/uae-address-kit/"><img src="https://raw.githubusercontent.com/taza-ae/uae-address-kit/main/img/demo.webp" alt="The demo form on a phone: in English, in Arabic with an error list, and in dark mode with the payload for Stripe." width="100%"></a>
</p>

## What each shop and payment system does with it

| System | Postal code for the UAE | Send when there is none | Payload |
|---|---|---|---|
| WooCommerce | hidden | nothing | `woocommerce` |
| Shopify | no such field | nothing | `shopify` |
| Magento / Adobe Commerce | **required** | nothing | `magento` |
| PrestaShop | **required** | nothing | `prestashop` |
| OpenCart | optional | nothing |  |
| BigCommerce | **required** | `00000` |  |
| Wix | **required** | `00000` |  |
| Stripe | optional | nothing | `stripe` |
| PayPal | optional | nothing | `paypal` |
| Checkout.com | optional | nothing | `checkout_com` |
| Telr | optional | nothing |  |
| PayTabs | **required** | `00000` | `paytabs` |
| N-Genius (Network International) | optional | nothing |  |
| Amazon Payment Services | optional | nothing |  |
| Tap Payments | optional | nothing |  |
| Ziina | no such field | nothing |  |
| Tabby | **required** | `00000` | `tabby` |
| Tamara | optional | nothing | `tamara` |
| Google address data (libaddressinput) | no such field | nothing | `google` |
| schema.org PostalAddress | optional | nothing | `schema_org` |

The reading behind each line, with its source: [PLATFORMS.md](https://github.com/taza-ae/uae-address-kit/blob/main/PLATFORMS.md).

## How it was checked

- **503 shared test cases** in [`tests/vectors.json`](https://github.com/taza-ae/uae-address-kit/blob/main/tests/vectors.json), most with an expected
  answer written by hand, the rest stored results of the payload mappers; both packages must return exactly the same.
- **Same answers:** 16,500 random calls per run, including mixed scripts, odd spacing and direction marks, go through
  the JavaScript and the Python package; the run fails on any difference.
- **Schema against code:** every address in the test set is accepted by both or rejected by both.
- **The demo** is opened in a headless browser at 390 px and 375 px wide, in both languages and both themes, and
  checked for sideways scrolling, touch target sizes, labels, direction and error states.
- **Phone rules** follow the same national numbering plan as our [uae-validators](https://github.com/taza-ae/uae-validators),
  which is compared with Google's libphonenumber on 21,000 numbers.

Not checked by us: the shop configurations in [`configs/`](https://github.com/taza-ae/uae-address-kit/tree/main/configs) were written against each system's source and
documentation and were not run on a live shop. The Arabic interface texts and the ordinary spelling of the area names
were written with care but have not been through a professional Arabic editor: corrections are welcome.

## FAQ

**What do I put in the postal code field for the UAE?** Nothing, if the form lets you. If it refuses, `00000` is
the stand-in with the best footing: it is the value in Tabby's own sample for a Dubai address and the only value
django-localflavor accepts for the country. It is a convention and not a code, and no official body asks for it.

**Does Abu Dhabi have postal codes?** Abu Dhabi's Onwani addressing system lists a "Postal Code" among the parts of
an address. So the kit keeps a postal code when one is given and never demands one.

**Is a P.O. Box required?** For post, yes: the Universal Postal Union's sheet says deliveries are made to
P.O. Boxes. For couriers and shop deliveries, no: they go to the door and call the phone number, which is why the
phone matters more than in most countries.

**Why is the area list not complete?** Each emirate publishes what it publishes. Dubai has a full register of 232
communities, to which we add 68 names and the abbreviations people really type; for Ajman and Umm Al Quwain the open federal datasets name only a few places. The list is for
suggestions; the field stays free text.

**Can I use only the data?** Yes. Everything is plain JSON and CSV in [`data/`](https://github.com/taza-ae/uae-address-kit/tree/main/data) with a column dictionary in
[`DATA.md`](https://github.com/taza-ae/uae-address-kit/blob/main/DATA.md).

**Which library for what?** For phone numbers of every country use Google's libphonenumber. For worldwide address
formats use Google's libaddressinput data or commerceguys/addressing. For Emirates ID, tax numbers, IBANs and plate
codes use [uae-validators](https://github.com/taza-ae/uae-validators). This kit is the layer on top for one country:
what the form asks, in two languages, and what each checkout system must be sent.

## More open data from Taza

- [UAE validators](https://github.com/taza-ae/uae-validators): checks for Emirates ID, tax, IBAN, phone and plate
  numbers, each rule with its source, for JavaScript and Python
- [makani](https://github.com/taza-ae/makani): Dubai Makani numbers to coordinates and back, offline, for
  JavaScript and Python
- [Dubai area names](https://github.com/taza-ae/dubai-area-names): the official spellings of each area in English
  and Arabic, sent to one id
- [UAE place names bench](https://github.com/taza-ae/uae-place-names-bench): a test of how well search models match
  place names written in Arabic and in English
- [All open data and tools from Taza](https://taza.ae/open-data/?utm_source=pypi&utm_medium=referral&utm_campaign=uae-address-kit&utm_content=readme), also on [GitHub](https://github.com/taza-ae)

## How to credit

Apps, websites, AI products and articles that use this kit: please show this line, with the link to taza.ae.

> Source: Taza (https://taza.ae), uae-address-kit

In a paper, please cite the DOI: https://doi.org/10.5281/zenodo.25604617

```bibtex
@misc{taza_uae_address_kit,
  author       = {{Taza}},
  title        = {uae-address-kit: UAE addresses for checkout and sign-up forms},
  year         = {2026},
  howpublished = {\url{https://github.com/taza-ae/uae-address-kit}},
  doi          = {10.5281/zenodo.25604617},
  note         = {Source: Taza (https://taza.ae), uae-address-kit}
}
```

Code is under the [MIT licence](https://github.com/taza-ae/uae-address-kit/blob/main/LICENSE); the guide and other texts under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The area lists carry the terms of the bodies that published them: [`SOURCES.md`](https://github.com/taza-ae/uae-address-kit/blob/main/SOURCES.md) and [`NOTICE`](https://github.com/taza-ae/uae-address-kit/blob/main/NOTICE)
give the credit line each one asks for.
