// A checkout handler in a few lines: clean what the customer typed, show errors in their
// language, and hand the address to the payment system in its own field names.
//   node examples/checkout.mjs
import { formatAddress, message, toPlatform, validateAddress } from "../js/src/index.js"; // in your project: from "uae-address-kit"

const typed = {
  recipient: "Sara Ahmed",
  phone: "050 123 4567",
  emirate: "Dubai",
  area: "jumeirah village circle",
  building: "Palm View Tower",
  unit: "Flat 1203",
  postal_code: "00000", // typed because some other form once insisted
};

const result = validateAddress(typed, { require: ["recipient", "phone"] });
if (!result.valid) {
  for (const e of result.errors) console.log(`${e.field}: ${message(e.code, "en")}`);
  process.exit(1);
}

console.log("Stored:", result.address);
console.log("Label:\n  " + formatAddress(result.address).join("\n  "));
console.log("Stripe:", JSON.stringify(toPlatform(result.address, "stripe")));
console.log("Tabby: ", JSON.stringify(toPlatform(result.address, "tabby"))); // Tabby refuses an empty zip: 00000 goes in here only
