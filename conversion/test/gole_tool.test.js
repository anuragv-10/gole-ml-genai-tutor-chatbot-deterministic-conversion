
import test from "node:test";
import assert from "node:assert/strict";

import {
  convertToGole,
  convertFromGole
} from "../gole_tool.js";

test("converts even-length decimal input", () => {
  const result = convertToGole("123456");

  assert.equal(result.prepared, "123456");
  assert.deepEqual(result.pairs, ["12", "34", "56"]);
  assert.equal(result.symbolCount, 3);
});

test("handles odd-length input", () => {
  const result = convertToGole("123");

  assert.equal(result.prepared, "0123");
  assert.deepEqual(result.pairs, ["01", "23"]);
  assert.equal(result.symbolCount, 2);
});

test("handles single digit", () => {
  const result = convertToGole("7");

  assert.equal(result.prepared, "07");
  assert.equal(result.symbolCount, 1);
});

test("preserves leading zeros in prepared representation", () => {
  const result = convertToGole("00123");

  assert.equal(result.prepared, "000123");
  assert.deepEqual(result.pairs, ["00", "01", "23"]);
});

test("generates PUA representation", () => {
  const result = convertToGole("123");

  assert.equal(typeof result.pua, "string");
  assert.equal(result.pua.length, 2);
});

test("rejects non-numeric input", () => {
  assert.throws(() => convertToGole("12abc"));
});

test("rejects empty input", () => {
  assert.throws(() => convertToGole(""));
});

test("converts Gole representation back to decimal", () => {
  const result = convertFromGole("0123");

  assert.equal(String(result), "123");
});

test("supports numerical round-trip conversion", () => {
  const original = "123456";
  const encoded = convertToGole(original);
  const decoded = convertFromGole(encoded.prepared);

  assert.equal(String(decoded), original);
});
