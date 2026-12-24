// Writes random calls and the JavaScript answers, one JSON object per line.
// Pipe into tools/crosscheck.py, which asks the Python package the same questions:
//   node tools/crosscheck.mjs 2000 | python3 tools/crosscheck.py
import * as lib from "../js/src/index.js";

let seed = 20261223;
const rand = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296);
const int = (n) => Math.floor(rand() * n);
const pick = (a) => a[int(a.length)];
const digits = (n) => Array.from({ length: n }, () => int(10)).join("");
const arabic = (s) => s.replace(/[0-9]/g, (d) => (rand() < 0.5 ? String.fromCodePoint(0x0660 + Number(d)) : d));

const EMIRATES = ["Dubai", "dubai ", "DXB", "AE-AZ", "Abu Dhabi", "Sharjah", "SHJ", "Ajman", "UAQ", "RAK", "RA", "Fujairah", "\u062f\u0628\u064a",
  "\u0627\u0644\u0634\u0627\u0631\u0642\u0629", "\u0623\u0628\u0648 \u0638\u0628\u064a", "Emirate of Dubai", "Oman", "", "", "x"];
const AREAS = [...lib.areas("Dubai").flatMap((a) => [a.en, a.ar, a.also_en ?? a.en, ...(a.spellings ?? []), ...(a.short ?? [])]), ...lib.areas("AE-AZ").map((a) => a.en.toUpperCase()),
  "New Compound 7", "", "Dubai", "sharjah", "  Al  Majaz 2 "];
const ODD = ["\u200f", "\u00a0", "\t", "\u2066", "\u2069", "-", ".", "/", " ", "\u0640", "\u064e", "A", "\u00e9", "\u0130", "\u00df", "0", "\ufeff", "\n"];
const PHONES = () => pick(["+971", "00971", "0", "", "971", "+971 0", "+44", "+1", "tel:+971-"]) + pick(["50", "52", "53", "54", "55", "56", "58", "51", "2", "3", "4", "6", "7", "9", "800", "20"]) + pick(["", " "]) + digits(5 + int(5));
const POSTAL = () => pick(["", "", "00000", "0000", "N/A", "-", "none", digits(5), digits(4), "P.O. Box " + digits(3), "AB1 2CD", "0" + digits(4)]);
const BOX = () => pick(["", "", "P.O. Box ", "PO Box: ", "\u0635.\u0628 ", "Box ", "po box no. "]) + digits(1 + int(7));
const maybe = (v) => (rand() < 0.7 ? v : "");
const noise = (s) => (rand() < 0.15 ? pick(ODD) + s + pick(ODD) : rand() < 0.1 ? arabic(s) : s);

function address() {
  const a = {
    recipient: maybe(pick(["Sara Ahmed", "Omar", "\u0633\u0627\u0631\u0629 \u0623\u062d\u0645\u062f", "A B C D", " x  y "])),
    organisation: maybe(pick(["Example LLC", ""])),
    phone: maybe(PHONES()),
    unit: maybe(pick(["Flat 12", "\u0634\u0642\u0629 \u0661\u0662", "Office 4"])),
    building: maybe(pick(["Tower 5", "Villa 9", "\u0628\u0631\u062c"])),
    street: maybe(pick(["Street 12", "Al Wasl Road"])),
    area: maybe(pick(AREAS)),
    city: maybe(pick(["", "", "Al Ain", "Dubai", "Khor Fakkan", "sharjah"])),
    landmark: maybe(pick(["the mall", ""])),
    makani: maybe(pick([digits(10), digits(5) + " " + digits(5), digits(9), ""])),
    po_box: maybe(BOX()),
    emirate: pick(EMIRATES),
    postal_code: POSTAL(),
    country: pick(["", "", "AE", "UAE", "United Arab Emirates", "Oman", "\u0627\u0644\u0625\u0645\u0627\u0631\u0627\u062a"]),
    notes: maybe("leave at the door"),
  };
  for (const k of Object.keys(a)) {
    if (typeof a[k] === "string") a[k] = noise(a[k]);
    if (a[k] === "" && rand() < 0.5) delete a[k];
  }
  return a;
}

const PAYLOADS = lib.platforms().filter((p) => p.has_payload).map((p) => p.id);
const makers = {
  normalize_address: () => [[address()], null],
  validate_address: () => [[address()], { kind: pick(["delivery", "postal"]), require: pick([[], ["recipient", "phone"]]) }],
  format_address: () => [[address()], { lang: pick(["en", "ar"]), country: rand() < 0.5, phone: rand() < 0.5, upper: rand() < 0.3, marks: rand() < 0.7 }],
  to_platform: () => [[address(), pick(PAYLOADS)], { lang: pick(["en", "ar"]), postal_code: pick(["auto", "omit", "placeholder"]) }],
  address_parts: () => [[address(), pick(["en", "ar"])], null],
  read_phone: () => [[noise(PHONES())], null],
  read_po_box: () => [[noise(BOX())], null],
  is_postal_placeholder: () => [[noise(POSTAL())], null],
  postal_code_to_send: () => [[noise(POSTAL()), rand() < 0.5], null],
  emirate: () => [[noise(pick(EMIRATES))], null],
  find_area: () => [[noise(pick(AREAS)), pick(EMIRATES)], null],
};
const camel = (s) => s.replace(/_([a-z])/g, (_, c) => c.toUpperCase());
const count = Number(process.argv[2] ?? 500);
const lines = [];
for (const [fn, make] of Object.entries(makers)) {
  for (let i = 0; i < count; i++) {
    const [args, options] = make();
    const callArgs = structuredClone(args);
    if (options) callArgs.push(Object.fromEntries(Object.entries(options).map(([k, v]) => [camel(k), v])));
    lines.push(JSON.stringify({ fn, args, options, out: lib[camel(fn)](...callArgs) }));
  }
}
process.stdout.write(lines.join("\n") + "\n");
