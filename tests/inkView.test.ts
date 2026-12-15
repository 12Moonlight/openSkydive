import { beforeEach, describe, expect, it } from "vitest";
import { initialState, reduce, type OverlayInput, type OverlayState } from "../src/core/overlayState";
import { createInkView } from "../src/ui/inkView";

let root: HTMLElement;
let show: (state: OverlayState) => void;

const state = (inputs: OverlayInput[]): OverlayState => inputs.reduce(reduce, initialState());
const started = (mode: "act" | "guide" = "act"): OverlayInput[] => [
  { type: "ui/open" },
  { type: "ui/setMode", mode },
  { type: "ui/submit", task: "t1", text: "Export this report", at: 0 },
];
const step = (dry: boolean): OverlayInput => ({ type: "step", task: "t1", n: 1, title: "Clicking Export", dry });
const mark: OverlayInput = {
  type: "guide", task: "t1", n: 1, total: 1, title: "Click Export", shape: "circle", x: 1088, y: 295, w: 116, h: 56, label: "1 · Click here",
};

beforeEach(() => {
  document.body.innerHTML = '<div id="ink"></div>';
  root = document.getElementById("ink") as HTMLElement;
  show = createInkView(root);
});

describe("the ring around the screen", () => {
  it("is absent while idle", () => {
    show(initialState());
    expect(root.dataset["ring"]).toBe("none");
  });

  it("is blue while the agent acts", () => {
    show(state([...started(), step(false)]));
    expect(root.dataset["ring"]).toBe("blue");
  });

  it("is blue from the moment the task is sent, before the first step", () => {
    show(state(started()));
    expect(root.dataset["ring"]).toBe("blue");
  });

  it("is absent while a guide is being worked out, since you will do the clicking", () => {
    show(state(started("guide")));
    expect(root.dataset["ring"]).toBe("none");
  });

  it("stays blue while the agent thinks between steps", () => {
    show(state([...started(), step(false), { type: "thinking", task: "t1" }]));
    expect(root.dataset["ring"]).toBe("blue");
  });

  it("is dashed for a dry run, because nothing is being clicked", () => {
    show(state([...started(), step(true)]));
    expect(root.dataset["dry"]).toBe("true");
  });

  it("is amber when it is your move", () => {
    show(state([...started(), step(false), { type: "paused", task: "t1", reason: "r", resumable: true }]));
    expect(root.dataset["ring"]).toBe("amber");
  });

  it("is absent in guide mode", () => {
    show(state([...started("guide"), mark]));
    expect(root.dataset["ring"]).toBe("none");
  });
});

describe("guide ink", () => {
  it("draws the mark at the pointer's place with its label", () => {
    show(state([...started("guide"), mark]));
    const ink = root.querySelector("[data-part=ink]") as HTMLElement;
    expect([ink.style.left, ink.style.top, ink.style.width, ink.style.height]).toEqual(["1088px", "295px", "116px", "56px"]);
    expect(root.querySelector("[data-part=ink-label]")?.textContent).toBe("1 · Click here");
  });

  it("puts the label under the mark when there is room", () => {
    show(state([...started("guide"), mark]));
    const label = root.querySelector("[data-part=ink-label]") as HTMLElement;
    expect([label.style.top, label.style.bottom]).toEqual(["361px", ""]);
  });

  it("puts the label above a mark near the bottom of the screen, such as the Dock", () => {
    const low = { ...mark, y: window.innerHeight - 70, h: 64 };
    show(state([...started("guide"), low]));
    const label = root.querySelector("[data-part=ink-label]") as HTMLElement;
    expect([label.style.top, label.style.bottom]).toEqual(["", "80px"]);
  });

  it("is removed when the guide ends", () => {
    show(state([...started("guide"), mark]));
    show(state([...started("guide"), mark, { type: "ui/guideNext" }]));
    expect(root.querySelector("[data-part=ink]")).toBeNull();
  });

  it("draws nothing on screen for a step that has no place", () => {
    show(state([...started("guide"), { ...mark, shape: "none", x: 0, y: 0, w: 0, h: 0 } as OverlayInput]));
    expect(root.querySelector("[data-part=ink]")).toBeNull();
  });

  it("shows a label as text, never as markup", () => {
    show(state([...started("guide"), { ...mark, label: "<b>x</b>" } as OverlayInput]));
    expect(root.querySelector("b")).toBeNull();
  });
});
