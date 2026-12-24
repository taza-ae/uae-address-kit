// The UAE address object: clean it, check it, print it.
// Field names are the same in both languages and in schema/uae-address.schema.json.
// Source: Taza (https://taza.ae), uae-address-kit. MIT licence.

import { COUNTRY, EMIRATES, PHONE, POSTAL } from "./data.js";
import { findArea } from "./areas.js";
import { emirate as findEmirate } from "./emirates.js";
import { isPostalPlaceholder } from "./postal.js";
import { WS, nameKey, oneLine, plain, squeeze, tidy } from "./util.js";

/** Every field of the address object. All are strings; "" means absent. */
export const FIELDS = Object.freeze([
  "recipient", "organisation", "phone", "unit", "building", "street", "area", "city", "landmark",
  "makani", "po_box", "emirate", "postal_code", "country", "notes",
]);

/** Longest value of each free-text field, in characters. */
export const MAX_LENGTH = Object.freeze({
  recipient: 100, organisation: 100, unit: 40, building: 100, street: 100, area: 80, city: 60,
  landmark: 100, postal_code: 10, notes: 300,
});

const UAE_PHONE = new RegExp(`^(?:${PHONE.mobile}|${PHONE.landline})$`);
const PHONE_PUNCT = new RegExp(`[${WS}\\-\\u2010-\\u2015\\u2212.()/]`, "g");
const SPACES = new RegExp(`[${WS}]`, "g");
const PO_PREFIX = new RegExp(
  `^(?:p[${WS}.]*o[${WS}.]*b(?:ox)?|post[${WS}]*office[${WS}]*box|box|` +
    `\u0635[${WS}.]*\u0628|\u0635\u0646\u062f\u0648\u0642[${WS}]*(?:\u0627\u0644)?\u0628\u0631\u064a\u062f)` +
    `[${WS}.:#]*(?:(?:no|number|\u0631\u0642\u0645)[${WS}.:#]*)?`,
  "i",
);
const PO_BOX = new RegExp(`^[1-9][0-9]{0,${POSTAL.po_box_max_digits - 1}}$`);
const COUNTRY_KEYS = new Set(
  ["AE", "ARE", "UAE", "U.A.E.", "United Arab Emirates", "The United Arab Emirates", "Emirates", "784",
    COUNTRY.ar, "\u0627\u0644\u0625\u0645\u0627\u0631\u0627\u062a", "\u062f\u0648\u0644\u0629 \u0627\u0644\u0625\u0645\u0627\u0631\u0627\u062a \u0627\u0644\u0639\u0631\u0628\u064a\u0629 \u0627\u0644\u0645\u062a\u062d\u062f\u0629"].map(nameKey),
);

/**
 * Read a phone number typed in a UAE form. Returns E.164 ("+971501234567") for a UAE mobile or
 * landline however it was typed, the cleaned "+..." form for a number of another country, or
 * null when it is neither. Service numbers (800 and the like) are not contact numbers and give
 * null; the uae-validators package covers every range.
 */
export function readPhone(text) {
  let s = tidy(text).replace(/^tel:/i, "").replace(/\(0\)/g, "").replace(PHONE_PUNCT, "");
  if (!/^\+?[0-9]+$/.test(s)) return null;
  if (s.startsWith("00")) s = `+${s.slice(2)}`;
  if (s.startsWith("+") && !s.startsWith("+971")) return /^\+[1-9][0-9]{6,14}$/.test(s) ? s : null;
  let nsn;
  if (s.startsWith("+971")) {
    nsn = s.slice(4);
    if (nsn.startsWith("0")) nsn = nsn.slice(1); // "+971 050 ..." is typed often
  } else if (s.startsWith("0")) nsn = s.slice(1);
  else if (UAE_PHONE.test(s)) nsn = s;
  else if (s.startsWith("971")) {
    nsn = s.slice(3);
    if (nsn.startsWith("0")) nsn = nsn.slice(1);
  } else nsn = s;
  return UAE_PHONE.test(nsn) ? `+971${nsn}` : null;
}

/** "+971 50 123 4567" for a UAE number in E.164; any other text comes back unchanged. */
export function showPhone(e164) {
  const s = typeof e164 === "string" ? e164 : "";
  const m = /^\+971(5[0-9])([0-9]{3})([0-9]{4})$/.exec(s) ?? /^\+971([234679])([0-9]{3})([0-9]{4})$/.exec(s);
  return m ? `+971 ${m[1]} ${m[2]} ${m[3]}` : s;
}

function readMakani(text) {
  const s = squeeze(text);
  return /^[0-9]{10}$/.test(s) ? `${s.slice(0, 5)} ${s.slice(5)}` : null;
}

/** The number of a P.O. Box from "P.O. Box 1234", "PO BOX: 1234", "ص.ب ١٢٣٤" or "1234"; null if it is not one. */
export function readPoBox(text) {
  const s = tidy(text).replace(PO_PREFIX, "").replace(SPACES, "").replace(/^0+(?=[0-9])/, "");
  return PO_BOX.test(s) ? s : null;
}

/**
 * Clean an address typed by a person or received from another system.
 *
 * Returns { address, changes }. `address` has every field of FIELDS as a string ("" when absent);
 * `changes` lists what was altered or could not be read, as { field, code }:
 *   country_recognised, emirate_recognised, emirate_unknown, emirate_from_city, emirate_from_area,
 *   city_same_as_emirate, area_recognised, phone_formatted, phone_unreadable, makani_formatted,
 *   makani_unreadable, po_box_formatted, po_box_unreadable, postal_code_placeholder_removed.
 *
 * Nothing is invented: a value that cannot be read stays as typed, for validateAddress() to report.
 */
export function normalizeAddress(input) {
  const src = input !== null && typeof input === "object" && !Array.isArray(input) ? input : {};
  const a = {};
  const changes = [];
  const note = (field, code) => changes.push({ field, code });
  for (const f of FIELDS) a[f] = plain(Object.prototype.hasOwnProperty.call(src, f) ? src[f] : "");

  // country: "UAE", "United Arab Emirates", "الإمارات" -> "AE"; empty means AE
  if (!a.country) a.country = "AE";
  else if (COUNTRY_KEYS.has(nameKey(a.country))) {
    if (a.country !== "AE") note("country", "country_recognised");
    a.country = "AE";
  }

  // emirate: any usual spelling -> ISO 3166-2 code
  let e = null;
  if (a.emirate) {
    e = findEmirate(a.emirate);
    if (e) {
      if (a.emirate !== e.iso) note("emirate", "emirate_recognised");
      a.emirate = e.iso;
    } else note("emirate", "emirate_unknown");
  } else {
    // forms with one "city" box: people type the emirate there
    for (const f of ["city", "area"]) {
      e = a[f] ? findEmirate(a[f]) : null;
      if (e) {
        a.emirate = e.iso;
        a[f] = "";
        note("emirate", `emirate_from_${f}`);
        break;
      }
    }
  }
  if (e && a.city && findEmirate(a.city)?.iso === e.iso) {
    a.city = "";
    note("city", "city_same_as_emirate");
  }

  // area: the list's spelling when the name is on the emirate's list ("JVC" becomes the full name); otherwise as typed
  if (e && a.area) {
    const hit = findArea(a.area, e.iso);
    if (hit && hit.name !== a.area) {
      a.area = hit.name;
      note("area", "area_recognised");
    }
  }

  if (a.phone) {
    const p = readPhone(a.phone);
    if (p === null) note("phone", "phone_unreadable");
    else if (p !== a.phone) {
      a.phone = p;
      note("phone", "phone_formatted");
    }
  }
  if (a.makani) {
    const m = readMakani(a.makani);
    if (m === null) note("makani", "makani_unreadable");
    else if (m !== a.makani) {
      a.makani = m;
      note("makani", "makani_formatted");
    }
  }
  if (a.po_box) {
    const b = readPoBox(a.po_box);
    if (b === null) note("po_box", "po_box_unreadable");
    else if (b !== a.po_box) {
      a.po_box = b;
      note("po_box", "po_box_formatted");
    }
  }

  // postal code: the UAE has no national one. Stand-ins are dropped; a real value is kept.
  if (a.postal_code) {
    if (isPostalPlaceholder(a.postal_code)) {
      a.postal_code = "";
      note("postal_code", "postal_code_placeholder_removed");
    } else a.postal_code = oneLine(a.postal_code);
  }
  return { address: a, changes };
}

/**
 * Check an address. `kind` is "delivery" (a courier must find the door: emirate, area, and a
 * building or a street) or "postal" (mail to a P.O. Box: emirate and box number).
 * `require` adds fields that must be filled, for example ["recipient", "phone"].
 *
 * Returns { valid, errors, warnings, address, changes }. `address` and `changes` come from
 * normalizeAddress(). `errors` is a list of { field, code } with the codes required,
 * unknown_emirate, invalid_phone, invalid_makani, invalid_po_box, street_or_building, not_uae,
 * too_long. `warnings` do not make an address invalid: postal_code_not_expected (a postal code
 * outside Abu Dhabi, where it is often a P.O. Box number typed in the wrong box) and
 * makani_outside_dubai.
 */
export function validateAddress(input, { kind = "delivery", require = [] } = {}) {
  if (kind !== "delivery" && kind !== "postal") throw new Error(`unknown kind: ${kind}`);
  const { address: a, changes } = normalizeAddress(input);
  const errors = [];
  const warnings = [];
  const err = (field, code) => errors.push({ field, code });
  const unreadable = (field) => changes.some((c) => c.field === field && c.code.endsWith("_unreadable"));

  if (a.country !== "AE") err("country", "not_uae");
  if (!a.emirate) err("emirate", "required");
  else if (!EMIRATES.some((x) => x.iso === a.emirate)) err("emirate", "unknown_emirate");

  if (kind === "postal") {
    if (!a.po_box) err("po_box", "required");
  } else {
    if (!a.area) err("area", "required");
    if (!a.building && !a.street) err("building", "street_or_building");
  }
  for (const f of Array.isArray(require) ? require : []) {
    if (FIELDS.includes(f) && !a[f] && !errors.some((x) => x.field === f)) err(f, "required");
  }

  if (unreadable("phone")) err("phone", "invalid_phone");
  if (unreadable("makani")) err("makani", "invalid_makani");
  if (unreadable("po_box")) err("po_box", "invalid_po_box");
  for (const [f, max] of Object.entries(MAX_LENGTH)) if ([...a[f]].length > max) err(f, "too_long");

  if (a.postal_code && a.emirate !== "AE-AZ") warnings.push({ field: "postal_code", code: "postal_code_not_expected" });
  if (a.makani && !unreadable("makani") && a.emirate && a.emirate !== "AE-DU") warnings.push({ field: "makani", code: "makani_outside_dubai" });

  return { valid: errors.length === 0, errors, warnings, address: a, changes };
}

export const isValidAddress = (input, options) => validateAddress(input, options).valid;

/**
 * The address as lines, top to bottom, the way it is written on a parcel.
 *   lang: "en" or "ar" (the words "Near", "Makani", "P.O. Box", the emirate and the country);
 *   country: false leaves the country line out, for use inside the UAE;
 *   phone: true adds the phone number as a last line;
 *   upper: true writes the P.O. Box, city, emirate and country lines the way the Universal
 *          Postal Union's sheet does (PO BOX 111 / DUBAI / UNITED ARAB EMIRATES);
 *   marks: in Arabic lines the Makani number and the phone number are wrapped in the invisible
 *          isolate marks U+2066 and U+2069, so that "12345 67890" is not shown as "67890 12345"
 *          inside right-to-left text. Pass false to leave them out.
 * Values are printed as they are after normalizeAddress(); nothing is translated.
 */
export function formatAddress(input, { lang = "en", country = true, phone = false, upper = false, marks = true } = {}) {
  if (lang !== "en" && lang !== "ar") throw new Error(`unknown lang: ${lang}`);
  const { address: a } = normalizeAddress(input);
  const ar = lang === "ar";
  const up = (s) => (upper && !ar ? s.toUpperCase() : s);
  const ltr = (s) => (ar && marks ? `\u2066${s}\u2069` : s);
  const lines = [];
  if (a.recipient) lines.push(a.recipient);
  if (a.organisation) lines.push(a.organisation);
  const door = [a.unit, a.building].filter(Boolean).join(ar ? "\u060c " : ", ");
  if (door) lines.push(door);
  if (a.street) lines.push(a.street);
  if (a.area) lines.push(a.area);
  if (a.landmark) lines.push((ar ? "\u0628\u0627\u0644\u0642\u0631\u0628 \u0645\u0646 " : "Near ") + a.landmark);
  if (a.makani) lines.push((ar ? "\u0645\u0643\u0627\u0646\u064a " : "Makani ") + ltr(a.makani));
  if (a.po_box) lines.push((ar ? "\u0635.\u0628 " : upper ? "PO BOX " : "P.O. Box ") + a.po_box);
  const e = EMIRATES.find((x) => x.iso === a.emirate);
  const emirateName = e ? (ar ? e.ar : e.en) : a.emirate;
  const last = [a.city, emirateName].filter(Boolean).map(up).join(ar ? "\u060c " : ", ");
  if (last || a.postal_code) lines.push([last, a.postal_code].filter(Boolean).join(" "));
  if (country && a.country === "AE") lines.push(ar ? COUNTRY.ar : up(COUNTRY.en));
  else if (country && a.country) lines.push(a.country);
  if (phone && a.phone) lines.push(ltr(showPhone(a.phone)));
  return lines;
}
