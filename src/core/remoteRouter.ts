import type { Intent } from "./intent";
import { isRunning, type OverlayState } from "./overlayState";
import type { Mode } from "./protocol";

/** A request from another agent, passed on by the core. */
export type RemoteRequest =
  | { type: "run_task"; text: string; mode: Mode }
  | { type: "drive"; text: string; mode: Mode }
  | { type: "stop" }
  | { type: "set_mode"; mode: Mode };

/** What a remote request means for the overlay: the same intents a person would make. */
export function routeRemote(request: RemoteRequest, state: OverlayState): Intent[] {
  switch (request.type) {
    case "run_task":
      if (isRunning(state.phase)) return [];
      return [{ type: "dismiss" }, { type: "setMode", mode: request.mode }, { type: "open" }, { type: "submit", text: request.text }];
    case "drive":
      if (isRunning(state.phase)) return [];
      return [{ type: "dismiss" }, { type: "setMode", mode: request.mode }, { type: "open" }, { type: "drive", text: request.text }];
    case "stop":
      return [{ type: "stop" }];
    case "set_mode":
      return [{ type: "setMode", mode: request.mode }];
    default:
      return [];
  }
}
