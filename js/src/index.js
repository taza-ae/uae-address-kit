// uae-address-kit: what a checkout or sign-up form needs for an address in the UAE.
// Source: Taza (https://taza.ae), uae-address-kit. MIT licence.

export const VERSION = "1.0.0";

export { FIELDS, MAX_LENGTH, normalizeAddress, validateAddress, isValidAddress, formatAddress, readPhone, showPhone, readPoBox } from "./address.js";
export { COUNTRY, emirate, emirates } from "./emirates.js";
export { areas, findArea, areaCounts } from "./areas.js";
export { POSTAL_PLACEHOLDER, isPostalPlaceholder, postalCodeToSend, postalCodeFor } from "./postal.js";
export { PLATFORMS_AS_OF, platforms, platform, addressParts, toPlatform } from "./platforms.js";
export { formFields, message, postalCodeNote } from "./form.js";
