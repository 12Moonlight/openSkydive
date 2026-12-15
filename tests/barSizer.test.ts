import { beforeEach, describe, expect, it } from "vitest";
import { createBarSizer } from "../src/ui/barSizer";

let placed: [number, number][];
let frames: (() => void)[];
let measure: (width: number, height: number) => void;
const nextFrame = (): void => frames.splice(0).forEach((run) => run());

beforeEach(() => {
  placed = [];
  frames = [];
  measure = createBarSizer((w, h) => placed.push([w, h]), (run) => frames.push(run));
});

describe("createBarSizer", () => {
  it("waits for the next frame before sizing the window", () => {
    measure(520, 48);
    expect(placed).toEqual([]);
    nextFrame();
    expect(placed).toEqual([[520, 48]]);
  });

  it("sizes the window once per frame, to the last size measured", () => {
    measure(520, 48);
    measure(520, 60);
    measure(520, 72);
    nextFrame();
    expect(placed).toEqual([[520, 72]]);
    expect(frames).toEqual([]);
  });

  it("leaves the window alone when its size has not changed", () => {
    measure(520, 48);
    nextFrame();
    measure(520, 48);
    nextFrame();
    expect(placed).toEqual([[520, 48]]);
  });

  it("rounds up to whole pixels, so a fraction never clips the edge", () => {
    measure(519.2, 47.6);
    nextFrame();
    measure(519.9, 47.1);
    nextFrame();
    expect(placed).toEqual([[520, 48]]);
  });

  it("ignores an empty measurement, as when nothing is drawn", () => {
    measure(0, 0);
    nextFrame();
    expect(placed).toEqual([]);
  });
});
