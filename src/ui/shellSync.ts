import type { OverlayState } from "../core/overlayState";
import { windowEffects, type EffectOptions, type WindowEffect } from "../core/windowEffects";

export interface Invoker {
  invoke(command: string, args?: Record<string, unknown>): Promise<unknown>;
}

function call(shell: Invoker, effect: WindowEffect): void {
  switch (effect.type) {
    case "show":
      void shell.invoke("show_bar");
      return;
    case "hide":
      void shell.invoke("hide_bar");
      return;
    case "takeFocus":
      void shell.invoke("take_focus");
      return;
    case "returnFocus":
      void shell.invoke("return_focus");
      return;
    case "escape":
      void shell.invoke("set_escape", { on: effect.on });
      return;
    case "record":
      void shell.invoke("record_history", { entry: effect.entry });
      return;
  }
}

/** Keeps the desktop shell in step with the overlay: windows, focus, Esc, history and the ink window. */
export function createShellSync(shell: Invoker, options: () => EffectOptions = () => ({})): (state: OverlayState) => void {
  let previous: OverlayState | null = null;
  return (state) => {
    void shell.invoke("forward_state", { state });
    if (previous !== null) for (const effect of windowEffects(previous, state, options())) call(shell, effect);
    previous = state;
  };
}
