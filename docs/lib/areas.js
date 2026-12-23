// Areas of an emirate, for the "area" box of a form: a list to suggest from, never a list to
// reject against. People also type names of projects and compounds that no official list has.
// Source: Taza (https://taza.ae), uae-address-kit. MIT licence. Where each list comes from: SOURCES.md.

import { AREAS } from "./data.js";
import { emirate as findEmirate } from "./emirates.js";
import { nameKey } from "./util.js";

const INDEX = new Map(); // iso -> Map(key -> { row, matched })
for (const [iso, rows] of Object.entries(AREAS)) {
  const m = new Map();
  for (const field of ["en", "ar", "also_en", "also_ar"]) {
    for (const row of rows) {
      const k = row[field] ? nameKey(row[field]) : "";
      if (k && !m.has(k)) m.set(k, { row, matched: field });
    }
  }
  INDEX.set(iso, m);
}

/**
 * The areas of one emirate (any spelling or code of the emirate), in English alphabetical order:
 * [{ en, ar, also_en?, also_ar? }]. "also" is the name a place is better known under
 * (Al Barsha South Fourth is Jumeirah Village Circle). An unknown emirate gives [].
 */
export function areas(emirate) {
  const e = findEmirate(emirate);
  return e ? AREAS[e.iso].map((row) => ({ ...row })) : [];
}

/**
 * Find an area by its English, Arabic or better-known name, ignoring case, marks and punctuation.
 * With an emirate, looks only there; without one, the name must exist in exactly one emirate.
 * Returns { emirate, en, ar, also_en?, also_ar?, matched } where matched names the column that
 * matched ("en", "ar", "also_en", "also_ar"), or null.
 */
export function findArea(text, emirate) {
  const k = nameKey(text);
  if (!k) return null;
  let isos;
  if (emirate === undefined || emirate === null || emirate === "") isos = [...INDEX.keys()];
  else {
    const e = findEmirate(emirate);
    if (!e) return null;
    isos = [e.iso];
  }
  const hits = [];
  for (const iso of isos) {
    const hit = INDEX.get(iso).get(k);
    if (hit) hits.push({ emirate: iso, ...hit.row, matched: hit.matched });
  }
  return hits.length === 1 ? hits[0] : null;
}

/** How many areas each emirate's list has: { "AE-DU": 232, ... }. */
export function areaCounts() {
  return Object.fromEntries(Object.entries(AREAS).map(([iso, rows]) => [iso, rows.length]));
}
