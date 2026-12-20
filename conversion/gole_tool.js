
import {
  toGole,
  toGolePUA,
  fromGole,
  golePairs,
  goleCount
} from "@gole-number-system/gole-core";


export function convertToGole(input) {
  if (typeof input !== "string" || !/^\d+$/.test(input)) {
    throw new Error("Invalid input. Provide decimal digits only.");
  }

  return {
    original: input,
    prepared: toGole(input),
    pairs: golePairs(input),
    symbolCount: goleCount(input),
    pua: toGolePUA(input)
  };
}

export function convertFromGole(input) {
  if (typeof input !== "string" || input.length === 0) {
    throw new Error("Invalid Gole input.");
  }

  return fromGole(input);
}

