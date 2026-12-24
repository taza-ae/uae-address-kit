export type Lang = "en" | "ar";
export type EmirateIso = "AE-AZ" | "AE-DU" | "AE-SH" | "AE-AJ" | "AE-UQ" | "AE-RK" | "AE-FU";

export interface Address {
  recipient: string;
  organisation: string;
  phone: string;
  unit: string;
  building: string;
  street: string;
  area: string;
  city: string;
  landmark: string;
  makani: string;
  po_box: string;
  emirate: string;
  postal_code: string;
  country: string;
  notes: string;
}
export type AddressField = keyof Address;
/** What a form gives: any of the fields, as text or whole numbers. */
export type AddressInput = { [K in AddressField]?: string | number | null };
export interface Note<C extends string = string> {
  field: AddressField;
  code: C;
}

export const VERSION: string;
export const FIELDS: readonly AddressField[];
export const MAX_LENGTH: Readonly<Partial<Record<AddressField, number>>>;

export function normalizeAddress(input: AddressInput | null | undefined): { address: Address; changes: Note[] };

export type AddressError =
  | "required" | "street_or_building" | "unknown_emirate" | "not_uae" | "invalid_phone" | "invalid_makani" | "invalid_po_box" | "too_long";
export type AddressWarning = "postal_code_not_expected" | "makani_outside_dubai";
export interface ValidateOptions {
  /** delivery: emirate, area, and a building or street. postal: emirate and P.O. Box. */
  kind?: "delivery" | "postal";
  /** More fields to require, for example ["recipient", "phone"]. */
  require?: readonly AddressField[];
}
export interface ValidationResult {
  valid: boolean;
  errors: Note<AddressError>[];
  warnings: Note<AddressWarning>[];
  address: Address;
  changes: Note[];
}
export function validateAddress(input: AddressInput | null | undefined, options?: ValidateOptions): ValidationResult;
export function isValidAddress(input: AddressInput | null | undefined, options?: ValidateOptions): boolean;

export interface FormatOptions {
  lang?: Lang;
  /** Add the country line. Default true. */
  country?: boolean;
  /** Add the phone as the last line. Default false. */
  phone?: boolean;
  /** Capitals, as on international mail. Default false. */
  upper?: boolean;
  /** Direction isolates around numbers in Arabic lines. Default true. */
  marks?: boolean;
}
export function formatAddress(input: AddressInput | null | undefined, options?: FormatOptions): string[];

/** E.164, or null when the text is not a phone number. */
export function readPhone(text: unknown): string | null;
export function showPhone(e164: string | null | undefined): string;
/** The box number, or null. */
export function readPoBox(text: unknown): string | null;

export interface Emirate {
  iso: EmirateIso;
  code: string;
  abbr: string;
  en: string;
  ar: string;
}
export const COUNTRY: Readonly<{ code: string; en: string; ar: string; [key: string]: unknown }>;
export function emirate(text: unknown): Emirate | null;
export function emirates(): Emirate[];

export interface Area {
  en: string;
  /** Missing where the source publishes no Arabic name. */
  ar?: string;
  /** A name the place is better known under. */
  also_en?: string;
  also_ar?: string;
  /** Other ways people write it: "Al Quoz 1", "Umm Suqeim First". */
  spellings?: string[];
  /** Abbreviations: "JVC". */
  short?: string[];
}
export interface FoundArea extends Area {
  emirate: EmirateIso;
  matched: "en" | "ar" | "also_en" | "also_ar" | "spellings" | "short";
  /** What to write on the label: the matched name, or the full name when an abbreviation matched. */
  name: string;
}
export function areas(emirate: unknown): Area[];
export function findArea(text: unknown, emirate?: unknown): FoundArea | null;
export function areaCounts(): Record<EmirateIso, number>;

export const POSTAL_PLACEHOLDER: string;
export function isPostalPlaceholder(text: unknown): boolean;
export function postalCodeToSend(value: unknown, required?: boolean): string;
export function postalCodeFor(platformId: string): string;

export interface Platform {
  id: string;
  name: string;
  kind: "shop" | "payment" | "library";
  postal_code: "absent" | "hidden" | "optional" | "required";
  emirates: "list" | "none" | "unknown";
  send: "omit" | "placeholder";
  note: string;
  has_payload: boolean;
}
export type PayloadId =
  | "woocommerce" | "shopify" | "magento" | "prestashop" | "stripe" | "paypal" | "checkout_com" | "paytabs" | "tabby" | "tamara"
  | "google" | "schema_org";
export const PLATFORMS_AS_OF: string;
export function platforms(): Platform[];
export function platform(id: string): Platform | null;
export function addressParts(input: AddressInput | null | undefined, lang?: Lang): Record<string, string | string[]>;
export function toPlatform(
  input: AddressInput | null | undefined,
  platformId: PayloadId,
  options?: { lang?: Lang; postalCode?: "auto" | "omit" | "placeholder" },
): Record<string, any>;

export interface FormField {
  name: AddressField;
  type: "text" | "tel" | "select" | "textarea";
  required: boolean;
  autocomplete: string;
  label: string;
  hint?: string;
  note?: string;
  placeholder?: string;
  prompt?: string;
  inputmode?: string;
  maxlength?: number;
  pattern?: string;
  dir?: "ltr";
  list?: string;
  options?: { value: EmirateIso; label: string }[];
}
export function formFields(options?: { lang?: Lang; emirate?: string; postalCode?: boolean }): FormField[];
export function message(code: string, lang?: Lang): string;
export function postalCodeNote(lang?: Lang): string;
