import { describe, expect, it } from "vitest";
import { initialState, reduce, type OverlayInput, type OverlayState } from "../src/core/overlayState";
import { createShellSync } from "../src/ui/shellSync";

const after = (from: OverlayState, inputs: OverlayInput[]): OverlayState => inputs.reduce(reduce, from);

function recorder() {
  const calls: [string, unknown][] = [];
  return { calls, invoke: (command: string, args?: Record<string, unknown>) => (calls.push([command, args]), Promise.resolve(null)) };
}

describe("createShellSync", () => {
  it("shows the bar and takes the keyboard when the prompt opens", () => {
    const shell = recorder();
    const sync = createShellSync(shell);
    const idle = initialState();
    sync(idle);
    sync(after(idle, [{ type: "ui/open" }]));
    const names = shell.calls.map(([name]) => name);
    expect(names).toContain("show_bar");
    expect(names).toContain("take_focus");
  });

  it("passes every state to the screen ink", () => {
    const shell = recorder();
    createShellSync(shell)(initialState());
    expect(shell.calls[0]).toEqual(["forward_state", { state: initialState() }]);
  });

  it("records a finished task", () => {
    const shell = recorder();
    const sync = createShellSync(shell);
    const running = after(initialState(), [{ type: "ui/open" }, { type: "ui/submit", task: "t1", text: "Export", at: 0 }]);
    sync(running);
    sync(reduce(running, { type: "done", task: "t1", summary: "ok", steps: 0 }));
    expect(shell.calls).toContainEqual([
      "record_history",
      { entry: { request: "Export", mode: "act", outcome: "done", summary: "ok", steps: 0 } },
    ]);
  });

  it("turns Esc listening on with the task", () => {
    const shell = recorder();
    const sync = createShellSync(shell);
    sync(after(initialState(), [{ type: "ui/open" }]));
    sync(after(initialState(), [{ type: "ui/open" }, { type: "ui/submit", task: "t1", text: "x", at: 0 }]));
    expect(shell.calls).toContainEqual(["set_escape", { on: true }]);
  });
});
