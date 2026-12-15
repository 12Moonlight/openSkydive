import type { View } from "./overlayState";
import type { Mode } from "./protocol";

/** What a person asked the overlay to do, by click or by key. */
export type Intent =
  | { type: "open" }
  | { type: "close" }
  | { type: "submit"; text: string }
  /** Start a task that another agent carries out step by step, through MCP. */
  | { type: "drive"; text: string }
  | { type: "stop" }
  | { type: "pause" }
  | { type: "resume" }
  | { type: "toggleMic" }
  | { type: "setMode"; mode: Mode }
  | { type: "answer"; allow: boolean }
  | { type: "guideNext" }
  | { type: "setDefaultView"; view: View }
  | { type: "dismiss" }
  /** Opens the Settings window on a pane. */
  | { type: "openPane"; pane: "history" | "models" }
  | { type: "retry" };
