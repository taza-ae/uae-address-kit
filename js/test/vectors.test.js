// Replays tests/vectors.json, the test set shared with the Python package.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";

import * as lib from "../src/index.js";

const vectors = JSON.parse(readFileSync(new URL("../../tests/vectors.json", import.meta.url), "utf8"));
const camel = (s) => s.replace(/_([a-z])/g, (_, c) => c.toUpperCase());

function call(c) {
  const fn = lib[camel(c.fn)];
  assert.equal(typeof fn, "function", `missing export ${camel(c.fn)}`);
  const args = structuredClone(c.args);
  if (c.options) args.push(Object.fromEntries(Object.entries(c.options).map(([k, v]) => [camel(k), v])));
  return fn(...args);
}

const byFn = new Map();
for (const c of vectors.cases) byFn.set(c.fn, [...(byFn.get(c.fn) ?? []), c]);

for (const [name, cases] of byFn) {
  test(`${name}: ${cases.length} shared cases`, () => {
    for (const c of cases) {
      const label = `${name}(${JSON.stringify(c.args).slice(1, -1).slice(0, 160)}${c.options ? `, ${JSON.stringify(c.options)}` : ""})`;
      if (c.raises) assert.throws(() => call(c), undefined, label);
      else assert.deepEqual(call(c), c.out, label);
    }
  });
}

test("the vector file covers every function of the package", () => {
  assert.ok(vectors.cases.length > 300);
  for (const name of Object.keys(lib)) {
    if (typeof lib[name] !== "function") continue;
    const snake = name.replace(/[A-Z]/g, (ch) => `_${ch.toLowerCase()}`);
    assert.ok(byFn.has(snake), `no cases for ${snake}`);
  }
});

test("inputs are not changed and results are plain data", () => {
  const input = { emirate: "dubai", phone: "050 123 4567", postal_code: "00000" };
  const copy = structuredClone(input);
  const r = lib.validateAddress(input);
  assert.deepEqual(input, copy);
  assert.equal(JSON.stringify(JSON.parse(JSON.stringify(r))), JSON.stringify(r));
  const list = lib.areas("Dubai");
  list[0].en = "changed";
  assert.notEqual(lib.areas("Dubai")[0].en, "changed");
  lib.toPlatform(input, "magento").street?.push("x");
  assert.ok(!(lib.toPlatform({ building: "A" }, "magento").street ?? []).includes("x"));
});

test("a field named like an object method is not read from the prototype", () => {
  const r = lib.normalizeAddress(Object.create({ emirate: "Dubai" }));
  assert.equal(r.address.emirate, "");
});

test("the typings declare every export and nothing else", () => {
  const dts = readFileSync(new URL("../src/index.d.ts", import.meta.url), "utf8");
  const declared = [...dts.matchAll(/^export (?:function|const) (\w+)/gm)].map((m) => m[1]);
  assert.deepEqual([...new Set(declared)].sort(), Object.keys(lib).sort());
});
