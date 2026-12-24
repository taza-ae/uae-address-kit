// A UAE address in the field names of shop and payment systems, and what each system does
// with the postal code.
// Source: Taza (https://taza.ae), uae-address-kit. MIT licence. Facts and their sources: PLATFORMS.md.

import { EMIRATES, PLATFORMS, PLATFORMS_CHECKED, POSTAL } from "./data.js";
import { normalizeAddress } from "./address.js";

/** The date the platform facts were read, "YYYY-MM-DD". */
export const PLATFORMS_AS_OF = PLATFORMS_CHECKED;

const facts = (p) => ({
  id: p.id, name: p.name, kind: p.kind, postal_code: p.postal_code, emirates: p.emirates, send: p.send,
  note: p.note, has_payload: Boolean(p.payload),
});

/**
 * What each system does with a UAE address: [{ id, name, kind, postal_code, emirates, send, note,
 * has_payload }]. postal_code is "absent", "hidden", "optional" or "required"; send is what goes
 * in the postal code of an address without one, "omit" or "placeholder".
 */
export const platforms = () => PLATFORMS.map(facts);

/** One system by id, or null. */
export function platform(id) {
  const p = PLATFORMS.find((x) => x.id === id);
  return p ? facts(p) : null;
}

/**
 * The parts of an address that payloads are built from. `lang` picks the language of the emirate
 * name and of the words "Near", "Makani" and "P.O. Box".
 *
 *   line1: flat, building and street (or the P.O. Box when there is nothing else);
 *   line2: area, landmark, Makani number, P.O. Box;
 *   line2_area_last: the same as line2 with the area at the end behind an invisible U+2060, the way
 *     Shopify keeps the neighbourhood inside address2;
 *   lines: [line1, line2] without empty ones;  street: the same in one string;
 *   city: the city if given, otherwise the emirate's name (each emirate is named after its city);
 *   city_given: only what was given;
 *   emirate_code "DU", emirate_iso "AE-DU", emirate_name "Dubai";
 *   name, first_name (first word), last_name (the rest), names: [name].
 */
export function addressParts(input, lang = "en") {
  if (lang !== "en" && lang !== "ar") throw new Error(`unknown lang: ${lang}`);
  const { address: a } = normalizeAddress(input);
  const ar = lang === "ar";
  const sep = ar ? "\u060c " : ", ";
  const box = a.po_box ? (ar ? "\u0635.\u0628 " : "P.O. Box ") + a.po_box : "";
  let line1 = [a.unit, a.building, a.street].filter(Boolean).join(sep);
  const besides = [
    a.landmark ? (ar ? "\u0628\u0627\u0644\u0642\u0631\u0628 \u0645\u0646 " : "Near ") + a.landmark : "",
    a.makani ? (ar ? "\u0645\u0643\u0627\u0646\u064a " : "Makani ") + a.makani : "",
    box,
  ].filter(Boolean);
  let line2 = [a.area, ...besides].filter(Boolean).join(sep);
  let areaLast = a.area ? [...besides, ""].join(", ") + "\u2060" + a.area : line2;
  if (!line1) {
    line1 = line2;
    line2 = areaLast = "";
  }
  const e = EMIRATES.find((x) => x.iso === a.emirate);
  const emirateName = e ? (ar ? e.ar : e.en) : "";
  const lines = [line1, line2].filter(Boolean);
  const cut = a.recipient.indexOf(" ");
  return {
    name: a.recipient,
    first_name: cut < 0 ? a.recipient : a.recipient.slice(0, cut),
    last_name: cut < 0 ? "" : a.recipient.slice(cut + 1),
    names: a.recipient ? [a.recipient] : [],
    organisation: a.organisation,
    phone: a.phone,
    line1,
    line2,
    line2_area_last: areaLast,
    lines,
    street: lines.join(sep),
    city: a.city || emirateName,
    city_given: a.city,
    emirate_code: e ? e.iso.slice(3) : "",
    emirate_iso: e ? e.iso : "",
    emirate_name: emirateName,
    po_box: a.po_box,
    postal_code: a.postal_code,
    country: a.country,
    lang,
  };
}

/**
 * The address as the payload of one system: toPlatform(address, "stripe") gives
 * { name, phone, address: { line1, line2, city, state, country } }.
 *
 *   lang: "en" or "ar";
 *   postalCode: "auto" sends what the system needs ("00000" only where an empty value is refused),
 *               "omit" never sends a stand-in, "placeholder" always does.
 * A postal code that is in the address (Abu Dhabi's Onwani codes) is always sent as it is.
 * Empty values are left out of the payload. Throws for a system without a payload: see platforms().
 */
export function toPlatform(input, platformId, { lang = "en", postalCode = "auto" } = {}) {
  const p = PLATFORMS.find((x) => x.id === platformId);
  if (!p) throw new Error(`unknown platform: ${platformId}`);
  if (!p.payload) throw new Error(`no payload for platform: ${platformId}`);
  if (!["auto", "omit", "placeholder"].includes(postalCode)) throw new Error(`unknown postalCode option: ${postalCode}`);
  const parts = addressParts(input, lang);
  if (!parts.postal_code) {
    const stand = postalCode === "placeholder" || (postalCode === "auto" && p.send === "placeholder");
    parts.postal_code = stand ? POSTAL.placeholder : "";
  }
  const out = {};
  for (const [path, token] of Object.entries(p.payload)) {
    const value = token.startsWith("=") ? token.slice(1) : parts[token];
    if (value === "" || (Array.isArray(value) && value.length === 0)) continue;
    const keys = path.split(".");
    let node = out;
    for (const k of keys.slice(0, -1)) node = node[k] ??= {};
    node[keys[keys.length - 1]] = Array.isArray(value) ? [...value] : value;
  }
  return out;
}
