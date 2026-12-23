// Postal codes: the UAE has no national ones. What to store, and what to send to a system
// that will not take an empty value.
// Source: Taza (https://taza.ae), uae-address-kit. MIT licence.

import { PLATFORMS, POSTAL } from "./data.js";
import { oneLine, tidy } from "./util.js";

/** The stand-in to send when a system refuses an empty postal code. A convention, not a code. */
export const POSTAL_PLACEHOLDER = POSTAL.placeholder;

const REMOVED = new Set(POSTAL.placeholders_removed);

/**
 * True for the stand-ins people and plugins put in a forced postal code box: any run of zeros,
 * "N/A", "none", a lone dash and the like. False for an empty value and for anything else.
 */
export function isPostalPlaceholder(text) {
  const t = tidy(text).toLowerCase();
  if (!t) return false;
  const s = t.replace(/[^a-z0-9]/g, "");
  return s === "" ? /^[\-./_*#]+$/.test(t) : /^0+$/.test(s) || REMOVED.has(s);
}

/**
 * The postal code to send. A real value (Abu Dhabi's Onwani codes exist) is kept; an empty value
 * or a stand-in becomes "" when the receiving system accepts that, or "00000" when `required`.
 */
export function postalCodeToSend(value, required = false) {
  const s = oneLine(value);
  if (s && !isPostalPlaceholder(s)) return s;
  return required ? POSTAL_PLACEHOLDER : "";
}

/**
 * What a system needs in the postal code of a UAE address with none: "" (leave it out) or "00000".
 * Takes a platform id from platforms(); throws on an unknown one.
 */
export function postalCodeFor(platformId) {
  const p = PLATFORMS.find((x) => x.id === platformId);
  if (!p) throw new Error(`unknown platform: ${platformId}`);
  return p.send === "placeholder" ? POSTAL_PLACEHOLDER : "";
}
