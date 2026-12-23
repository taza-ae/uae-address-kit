// Shared helpers. The Python twin is python/src/uae_address_kit/_util.py.
// Source: Taza (https://taza.ae), uae-address-kit. MIT licence.

// Arabic-Indic (U+0660..), Extended Arabic-Indic (U+06F0..) and full-width (U+FF10..) digits.
const DIGIT_BASES = [0x0660, 0x06f0, 0xff10];

// Invisible direction marks and the byte-order mark: they arrive with text copied from
// right-to-left pages and bank PDFs.
const INVISIBLE = /[\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\u061c]/g;

// The same whitespace set in both languages (JavaScript's \s and Python's differ on a few control characters).
export const WS = "\\t\\n\\v\\f\\r \\u00a0\\u1680\\u2000-\\u200a\\u2028\\u2029\\u202f\\u205f\\u3000";
const SEPARATORS = new RegExp(`[${WS}\\-\\u2010-\\u2015\\u2212./]`, "g");
const RUNS = new RegExp(`[${WS}]+`, "g");
const EDGES = new RegExp(`^[${WS}]+|[${WS}]+$`, "g");

// A string stays; a whole number becomes its digits; anything else (null, objects, booleans) is "".
function text_(value) {
  if (typeof value === "string") return value;
  if (typeof value === "number" && Number.isSafeInteger(value)) return String(value);
  return "";
}

/** Replace Arabic-Indic, Persian and full-width digits with 0-9. Other characters stay. */
export function westernDigits(text) {
  let out = "";
  for (const ch of String(text)) {
    const cp = ch.codePointAt(0);
    let mapped = ch;
    for (const base of DIGIT_BASES) {
      if (cp >= base && cp <= base + 9) {
        mapped = String(cp - base);
        break;
      }
    }
    out += mapped;
  }
  return out;
}

/** Western digits, no invisible marks, trimmed. */
export function tidy(text) {
  return westernDigits(text_(text))
    .replace(INVISIBLE, "")
    .replace(EDGES, "");
}

/** tidy() and then drop spaces, hyphens (all kinds), dots and slashes used as separators. */
export function squeeze(text) {
  return tidy(text).replace(SEPARATORS, "");
}

/** tidy() and then turn every run of whitespace into one space. */
export function oneLine(text) {
  return tidy(text).replace(RUNS, " ");
}

/** Free text as typed: invisible marks removed, whitespace runs turned into one space, trimmed. Digits stay as typed. */
export function plain(text) {
  return text_(text).replace(INVISIBLE, "").replace(RUNS, " ").replace(EDGES, "");
}

const MARKS = /[\u0300-\u036f\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06ed]/g;

/**
 * One key for the spellings of a place name: "Ras Al-Khaimah", "RAS AL KHAIMAH", "رأس الخيمة" and
 * "راس الخيمه" give the same key. Case, accents, Arabic vowel marks, the forms of alef, ta marbuta
 * and alef maqsura, spaces and punctuation are ignored.
 */
export function nameKey(text) {
  let s = tidy(text).normalize("NFKD").toLowerCase();
  s = s.replace(MARKS, "").replace(/\u0640/g, "");
  s = s.replace(/[\u0623\u0625\u0622\u0671]/g, "\u0627").replace(/\u0629/g, "\u0647").replace(/\u0649/g, "\u064a");
  return s.replace(/[^a-z0-9\u0621-\u064a]+/g, "");
}
