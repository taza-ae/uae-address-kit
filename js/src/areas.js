// Areas of an emirate, for the "area" box of a form: a list to suggest from, never a list to
// reject against. People also type names of projects and compounds that no official list has.
// Source: Taza (https://taza.ae), uae-address-kit. MIT licence. Where each list comes from: SOURCES.md.

import { AREAS } from "./data.js";
import { emirate as findEmirate } from "./emirates.js";
import { nameKey } from "./util.js";

const INDEX = new Map(); // iso -> Map(key -> { row, matched, name })
const copy = (row) => ({ ...row, ...(row.spellings && { spellings: [...row.spellings] }), ...(row.short && { short: [...row.short] }) });
for (const [iso, rows] of Object.entries(AREAS)) {
  const m = new Map();
  for (const field of ["en", "ar", "also_en", "also_ar", "spellings", "short"]) {
    for (const row of rows) {
      for (const text of [row[field] ?? []].flat()) {
        const k = nameKey(text);
        // a short form stands for the name; every other spelling is a name to write as it is
        if (k && !m.has(k)) m.set(k, { row, matched: field, name: field === "short" ? row.also_en ?? row.en : text });
      }
    }
  }
  INDEX.set(iso, m);
}

/**
 * The areas of one emirate (any spelling or code of the emirate), in English alphabetical order:
 * [{ en, ar, also_en?, also_ar?, spellings?, short? }]. "also" is the name a place is better known
 * under (Al Barsha South Fourth is Jumeirah Village Circle), "spellings" are other ways people write
 * it ("Al Quoz 1"), "short" its abbreviations ("JVC"). An unknown emirate gives [].
 */
export function areas(emirate) {
  const e = findEmirate(emirate);
  return e ? AREAS[e.iso].map(copy) : [];
}

/**
 * Find an area by its English, Arabic or better-known name, another spelling of it or its
 * abbreviation, ignoring case, marks and punctuation.
 * With an emirate, looks only there; without one, the name must exist in exactly one emirate.
 * Returns { emirate, en, ar, also_en?, also_ar?, spellings?, short?, matched, name }, or null.
 * matched is the key that matched; name is what to write on the label: the matched name in its
 * proper spelling, or the full name when an abbreviation matched ("JVC": Jumeirah Village Circle).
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
    if (hit) hits.push({ emirate: iso, ...copy(hit.row), matched: hit.matched, name: hit.name });
  }
  return hits.length === 1 ? hits[0] : null;
}

/** How many areas each emirate's list has: { "AE-DU": 232, ... }. */
export function areaCounts() {
  return Object.fromEntries(Object.entries(AREAS).map(([iso, rows]) => [iso, rows.length]));
}
