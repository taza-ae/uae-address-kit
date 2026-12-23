// The seven emirates: ISO 3166-2:AE codes, English and Arabic names, lookup by any usual spelling
// or by the codes other systems use.
// Source: Taza (https://taza.ae), uae-address-kit. MIT licence.

import { COUNTRY, EMIRATES } from "./data.js";
import { nameKey } from "./util.js";

export { COUNTRY };

const LEAD = /^(?:the)?emirateof|^\u0627\u0645\u0627\u0631\u0647/;
const TAIL = /emirate$/;

function key(text) {
  const k = nameKey(text);
  const cut = k.replace(LEAD, "").replace(TAIL, "");
  return cut || k;
}

const LOOKUP = new Map();
for (const e of EMIRATES) {
  for (const name of [e.iso, e.iso.slice(3), e.abbr, e.en, e.ar, ...e.aliases]) LOOKUP.set(key(name), e);
}

const shape = (e) => ({ iso: e.iso, code: e.iso.slice(3), abbr: e.abbr, en: e.en, ar: e.ar });

/**
 * Find an emirate by ISO code ("AE-DU", "DU"), short form ("DXB"), English or Arabic name in any
 * usual spelling, or the code another system uses for it ("RA", "ADH"). Null if unknown.
 * Returns { iso, code, abbr, en, ar }.
 */
export function emirate(text) {
  const e = LOOKUP.get(key(text));
  return e ? shape(e) : null;
}

/** All seven, in the order the federal government lists them. */
export const emirates = () => EMIRATES.map(shape);
