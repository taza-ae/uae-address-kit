# How shop and payment systems treat a UAE address

Read on 2026-12-23 from each system's own source code, API specification or documentation; the link in the last
column is where. Systems change: if one behaves differently now,
[tell us](https://github.com/taza-ae/uae-address-kit/issues/new/choose).

This file is written by `tools/make_docs.py` from [`data/platforms.json`](data/platforms.json).

**Send when empty** is what `toPlatform()` / `to_platform()` puts in the postal code field for an address
that has none: nothing, or the stand-in `00000` where the system refuses an empty value.

Of 22 systems, 6 require a postal code for the UAE by default, 11 make it optional, and 5 hide it or have no such field.

## Shop systems

| System | Postal code | Emirate | Send when empty | What to know | Read in |
|---|---|---|---|---|---|
| WooCommerce (`woocommerce`) | hidden | free text | nothing | Core hides the postcode for AE and has no list of emirates; add one with the woocommerce_states filter (configs/woocommerce). | [WooCommerce source, class-wc-countries.php (get_country_locale)](https://github.com/woocommerce/woocommerce/blob/trunk/plugins/woocommerce/includes/class-wc-countries.php) |
| Shopify (`shopify`) | no such field | built-in list | nothing | No zip in the AE format; the seven emirates are built in with Arabic names. The neighborhood is a required field of its own at checkout, kept at the end of address2 behind an invisible U+2060. toPlatform() writes the area there; send the province code. | [Shopify/worldwide, data/regions/AE.yml](https://github.com/Shopify/worldwide/blob/main/data/regions/AE.yml) |
| Magento / Adobe Commerce (`magento`) | **required** | free text | nothing | AE is not in optional_zip_countries on a fresh install, so the postcode is demanded until the country is added there (configs/magento). No emirates in core. | [Magento source, Directory/etc/config.xml (optional_zip_countries)](https://github.com/magento/magento2/blob/2.4-develop/app/code/Magento/Directory/etc/config.xml) |
| PrestaShop (`prestashop`) | **required** | free text | nothing | The install data marks AE as needing a zip code with no format and has no states; switch the requirement off for the country (configs/prestashop). | [PrestaShop source, install-dev/data/xml/country.xml](https://github.com/PrestaShop/PrestaShop/blob/develop/install-dev/data/xml/country.xml) |
| OpenCart (`opencart`) | optional | built-in list | nothing | Postcode is not required for AE and seven zones exist, under transliterated names (and the code ADH for Abu Dhabi in 4.0.2.3); rename them in Localisation, Zones. | [OpenCart source, upload/install/opencart.sql (country and zone tables)](https://github.com/opencart/opencart/blob/4.0.2.3/upload/install/opencart.sql) |
| BigCommerce (`bigcommerce`) | **required** | not documented | `00000` | Zip/Postcode is a built-in required address field that the merchant cannot make optional. | [BigCommerce Help Center, Adding and Editing Fields in the Account Signup Form](https://help.bigcommerce.com/hc/en-us/articles/56474341708436-Adding-and-Editing-Fields-in-the-Account-Signup-Form) |
| Wix (`wix`) | **required** | not documented | `00000` | Zip/Postal Code is in the list of checkout fields that cannot be made optional. | [Wix Help Center, Request: Making Some Checkout Page Fields Non-Mandatory](https://support.wix.com/en/article/request-making-some-checkout-page-fields-non-mandatory) |

## Payment systems

| System | Postal code | Emirate | Send when empty | What to know | Read in |
|---|---|---|---|---|---|
| Stripe (`stripe`) | optional | free text | nothing | Stripe's own address data for AE has no postcode and asks for the emirate as free text. Send no postal_code, and do not block AE cards on a failed postal code check. | [Stripe API reference, Checkout Sessions and billing details collection](https://docs.stripe.com/payments/payment-element/control-billing-details-collection) |
| PayPal (`paypal`) | optional | free text | nothing | For AE the city is required and the postal code optional; there are no fixed values for the emirate. | [PayPal Server SDK, Country Address Requirements](https://developer.paypal.com/serversdk/php/api-endpoints/orders/country-address-requirements) |
| Checkout.com (`checkout_com`) | optional | free text | nothing | The API specification says to leave the zip out for a UAE address. | [Checkout.com API specification](https://api-reference.checkout.com/) |
| Telr (`telr`) | optional | free text | nothing | Optional at the gateway, though an acquiring bank may ask for it; Telr warns that pre-set values cause processing problems. | [Telr documentation, Customer details](https://docs.telr.com/reference/customer-details) |
| PayTabs (`paytabs`) | **required** | free text | `00000` | The hosted page asks the customer for what is missing; the direct card route requires a zip, and the UAE is not among the countries PayTabs exempts. | [PayTabs documentation, Request and response customer details](https://docs.paytabs.com/manuals/PT-API-Endpoints/Integration-Types-Manuals/Request-Response-Parameters/Request-Response-Customer-Details) |
| N-Genius (Network International) (`ngenius`) | optional | free text | nothing | The postal code is not among the mandatory order attributes. | [N-Genius documentation, List of order input attributes](https://docs.ngenius-payments.com/reference/list-of-order-input-attributes) |
| Amazon Payment Services (`amazon_payment_services`) | optional | free text | nothing | No postal field in the standard purchase request; optional in the fraud and 3-D Secure requests. | [Amazon Payment Services documentation, Hosted checkout](https://paymentservices.amazon.com/docs/api/accepting-payments/hosted-checkout) |
| Tap Payments (`tap`) | optional | free text | nothing | No postal field on charges; optional elsewhere. | [Tap Payments API reference, Create a charge](https://developers.tap.company/reference/create-a-charge) |
| Ziina (`ziina`) | no such field | free text | nothing | The payment API has no address fields. | [Ziina payment API specification](https://docs.ziina.com/api-reference/payment-service-openapi.json) |
| Tabby (`tabby`) | **required** | free text | `00000` | shipping_address requires city, address and zip; Tabby's own sample for a Dubai address sends 00000. | [Tabby API reference, Create a session](https://docs.tabby.ai/api-reference/checkout/create-a-session) |
| Tamara (`tamara`) | optional | free text | nothing | postal_code is optional ('if any'); region is a required text field, so send the emirate there. | [Tamara API reference, Get order details](https://docs.tamara.co/reference/getorderdetails) |

## Address data and libraries

| System | Postal code | Emirate | Send when empty | What to know | Read in |
|---|---|---|---|---|---|
| Google address data (libaddressinput) (`google`) | no such field | built-in list | nothing | Format: name, organisation, address lines, emirate. No postal code and no city line; emirates carry ISO ids. | [Google address data service, AE](https://chromium-i18n.appspot.com/ssl-address/data/AE) |
| schema.org PostalAddress (`schema_org`) | optional | free text | nothing | For structured data on a web page. | [schema.org, PostalAddress](https://schema.org/PostalAddress) |
| commerceguys/addressing (Drupal Commerce) (`commerceguys`) | no such field | built-in list | nothing | No postal code in the AE format; emirates in English and Arabic. | [commerceguys/addressing, AddressFormatRepository](https://github.com/commerceguys/addressing/blob/master/src/AddressFormat/AddressFormatRepository.php) |
| django-localflavor (`django_localflavor`) | optional | built-in list | nothing | Has a UAE module since 5.1: the postal code field accepts only 00000 or nothing, and Ras Al Khaimah has the code RA, not the ISO code RK. | [django-localflavor, localflavor/ae](https://github.com/django/django-localflavor/tree/master/localflavor/ae) |

## Emirate codes that differ between systems

The kit reads all of these and writes ISO 3166-2.

| Emirate | ISO 3166-2 | Also found as |
|---|---|---|
| Abu Dhabi | `AZ` | `AB`, `ADH`, `AUH` |
| Dubai | `DU` | none |
| Sharjah | `SH` | none |
| Ajman | `AJ` | none |
| Umm Al Quwain | `UQ` | `UM` |
| Ras Al Khaimah | `RK` | `RA` |
| Fujairah | `FU` | none |

## Payloads

One made-up address, as each mapper writes it.

```json
{"recipient": "Sara Ahmed", "phone": "050 123 4567", "emirate": "Dubai", "area": "Al Barsha First", "building": "Palm View Tower", "unit": "Flat 1203", "makani": "12345 67890"}
```

### WooCommerce

```json
{
  "first_name": "Sara",
  "last_name": "Ahmed",
  "address_1": "Flat 1203, Palm View Tower",
  "address_2": "Al Barsha First, Makani 12345 67890",
  "city": "Dubai",
  "state": "DU",
  "country": "AE",
  "phone": "+971501234567"
}
```

### Shopify

```json
{
  "firstName": "Sara",
  "lastName": "Ahmed",
  "address1": "Flat 1203, Palm View Tower",
  "address2": "Makani 12345 67890, ⁠Al Barsha First",
  "city": "Dubai",
  "provinceCode": "DU",
  "countryCode": "AE",
  "phone": "+971501234567"
}
```

### Magento / Adobe Commerce

```json
{
  "firstname": "Sara",
  "lastname": "Ahmed",
  "street": [
    "Flat 1203, Palm View Tower",
    "Al Barsha First, Makani 12345 67890"
  ],
  "city": "Dubai",
  "region": "Dubai",
  "region_code": "DU",
  "country_id": "AE",
  "telephone": "+971501234567"
}
```

### PrestaShop

```json
{
  "firstname": "Sara",
  "lastname": "Ahmed",
  "address1": "Flat 1203, Palm View Tower",
  "address2": "Al Barsha First, Makani 12345 67890",
  "city": "Dubai",
  "phone_mobile": "+971501234567"
}
```

### Stripe

```json
{
  "name": "Sara Ahmed",
  "phone": "+971501234567",
  "address": {
    "line1": "Flat 1203, Palm View Tower",
    "line2": "Al Barsha First, Makani 12345 67890",
    "city": "Dubai",
    "state": "Dubai",
    "country": "AE"
  }
}
```

### PayPal

```json
{
  "name": {
    "full_name": "Sara Ahmed"
  },
  "address": {
    "address_line_1": "Flat 1203, Palm View Tower",
    "address_line_2": "Al Barsha First, Makani 12345 67890",
    "admin_area_2": "Dubai",
    "admin_area_1": "Dubai",
    "country_code": "AE"
  }
}
```

### Checkout.com

```json
{
  "address_line1": "Flat 1203, Palm View Tower",
  "address_line2": "Al Barsha First, Makani 12345 67890",
  "city": "Dubai",
  "state": "Dubai",
  "country": "AE"
}
```

### PayTabs

```json
{
  "name": "Sara Ahmed",
  "phone": "+971501234567",
  "street1": "Flat 1203, Palm View Tower, Al Barsha First, Makani 12345 67890",
  "city": "Dubai",
  "state": "DU",
  "country": "AE",
  "zip": "00000"
}
```

### Tabby

```json
{
  "city": "Dubai",
  "address": "Flat 1203, Palm View Tower, Al Barsha First, Makani 12345 67890",
  "zip": "00000"
}
```

### Tamara

```json
{
  "first_name": "Sara",
  "last_name": "Ahmed",
  "line1": "Flat 1203, Palm View Tower",
  "line2": "Al Barsha First, Makani 12345 67890",
  "region": "Dubai",
  "city": "Dubai",
  "country_code": "AE",
  "phone_number": "+971501234567"
}
```

### Google address data (libaddressinput)

```json
{
  "regionCode": "AE",
  "languageCode": "en",
  "administrativeArea": "Dubai",
  "addressLines": [
    "Flat 1203, Palm View Tower",
    "Al Barsha First, Makani 12345 67890"
  ],
  "recipients": [
    "Sara Ahmed"
  ]
}
```

### schema.org PostalAddress

```json
{
  "@type": "PostalAddress",
  "streetAddress": "Flat 1203, Palm View Tower, Al Barsha First, Makani 12345 67890",
  "addressLocality": "Dubai",
  "addressRegion": "Dubai",
  "addressCountry": "AE"
}
```
