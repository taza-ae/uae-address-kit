// The fields of a UAE address form, ready to render: order, labels and hints in English or
// Arabic, autofill tokens, keyboards, text direction.
// Source: Taza (https://taza.ae), uae-address-kit. MIT licence.

import { EMIRATES, FORM } from "./data.js";
import { emirate as findEmirate } from "./emirates.js";

const pick = (pair, lang) => (pair ? pair[lang] : "");

function resolve(f, lang) {
  const out = {
    name: f.name,
    type: f.type ?? "text",
    required: Boolean(f.required),
    autocomplete: f.autocomplete ?? "off",
    label: pick(f.label, lang),
  };
  for (const k of ["hint", "prompt", "note"]) if (f[k]) out[k] = pick(f[k], lang);
  for (const k of ["inputmode", "dir", "maxlength", "pattern", "placeholder", "list"]) if (f[k] !== undefined) out[k] = f[k];
  return out;
}

/**
 * The form's fields in display order, in one language.
 *   lang: "en" or "ar";
 *   emirate: when given, fields that belong to other emirates are left out (Makani is Dubai's);
 *   postalCode: true adds an optional postal code field at the end, for checkouts that must
 *               store one. By default there is none.
 * Each field: { name, type, required, autocomplete, label, hint?, prompt?, inputmode?, dir?,
 * maxlength?, pattern?, placeholder?, list?, options? }. The emirate field carries
 * options: [{ value: "AE-DU", label: "Dubai" }].
 */
export function formFields({ lang = "en", emirate = "", postalCode = false } = {}) {
  if (lang !== "en" && lang !== "ar") throw new Error(`unknown lang: ${lang}`);
  const e = emirate ? findEmirate(emirate) : null;
  const out = [];
  for (const f of FORM.fields) {
    if (f.show_for && e && !f.show_for.includes(e.iso)) continue;
    const field = resolve(f, lang);
    if (f.name === "emirate") field.options = EMIRATES.map((x) => ({ value: x.iso, label: x[lang] }));
    out.push(field);
  }
  if (postalCode) out.push(resolve(FORM.postal_code, lang));
  return out;
}

/** The text of an error or warning code in English or Arabic; the code itself if there is no text. */
export function message(code, lang = "en") {
  if (lang !== "en" && lang !== "ar") throw new Error(`unknown lang: ${lang}`);
  const m = Object.prototype.hasOwnProperty.call(FORM.messages, code) ? FORM.messages[code] : null;
  return m ? m[lang] : String(code);
}

/** The sentence to show where other countries have a postal code box. */
export function postalCodeNote(lang = "en") {
  if (lang !== "en" && lang !== "ar") throw new Error(`unknown lang: ${lang}`);
  return FORM.postal_code.note[lang];
}
