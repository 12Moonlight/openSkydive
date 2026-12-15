import type { OverlayState, Phase } from "../core/overlayState";
import { el } from "./dom";

type Ring = "blue" | "amber" | "none";

const LABEL_GAP = 10;
const LABEL_ROOM = 48; // the height a label needs under its mark; with less, it goes above
const AMBER: readonly Phase[] = ["paused", "confirm", "undone"];

function ringFor(state: OverlayState): Ring {
  if (AMBER.includes(state.phase)) return "amber";
  if (state.phase === "working") return "blue";
  // While it works out the next step too, from the moment the task is sent; a guide leaves the clicking to you.
  if (state.phase === "thinking" && state.mode !== "guide") return "blue";
  return "none";
}

function guideMarks(state: OverlayState): HTMLElement[] {
  const guide = state.guide;
  if (state.phase !== "guiding" || guide === null || guide.shape === "none") return [];
  const mark = el("div", { class: "ink", "data-part": "ink", "data-shape": guide.shape });
  Object.assign(mark.style, {
    left: `${guide.x}px`,
    top: `${guide.y}px`,
    width: `${guide.w}px`,
    height: `${guide.h}px`,
  });
  const label = el("div", { class: "glass ink-label", "data-part": "ink-label" }, [guide.label]);
  const below = guide.y + guide.h + LABEL_GAP;
  const place = below + LABEL_ROOM <= window.innerHeight
    ? { top: `${below}px` }
    : { bottom: `${window.innerHeight - guide.y + LABEL_GAP}px` };
  Object.assign(label.style, { left: `${guide.x}px`, ...place });
  return [mark, label];
}

/** Draws on the whole screen, never takes the mouse: the ring while the agent acts, and guide marks. */
export function createInkView(root: HTMLElement): (state: OverlayState) => void {
  return (state) => {
    root.dataset["ring"] = ringFor(state);
    root.dataset["dry"] = String(state.step?.dry === true);
    root.replaceChildren(...guideMarks(state));
  };
}
