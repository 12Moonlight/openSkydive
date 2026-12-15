import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { EVENT_TYPES, parseEvent, serializeCommand } from "../src/core/protocol";

const fixtures = readFileSync(resolve(__dirname, "../protocol/fixtures.jsonl"), "utf8")
  .split("\n")
  .filter((line) => line.trim() !== "")
  .map((line) => ({ line, json: JSON.parse(line) as { dir: string; type: string } }));

describe("parseEvent", () => {
  const events = fixtures.filter((f) => f.json.dir === "event");

  it.each(events)("parses the $json.type fixture", ({ line, json }) => {
    expect(parseEvent(line)?.type).toBe(json.type);
  });

  it("covers every event type with a fixture", () => {
    expect(new Set(events.map((e) => e.json.type))).toEqual(new Set(EVENT_TYPES));
  });

  it("returns null for a line that is not JSON", () => {
    expect(parseEvent("Traceback (most recent call last):")).toBeNull();
  });

  it("returns null for an unknown event type", () => {
    expect(parseEvent('{"dir":"event","type":"teleport","task":"t1"}')).toBeNull();
  });

  it("returns null for a command line", () => {
    expect(parseEvent('{"dir":"command","type":"stop","task":"t1"}')).toBeNull();
  });

  it("returns null when a required field is missing", () => {
    expect(parseEvent('{"dir":"event","type":"step","task":"t1","n":1}')).toBeNull();
  });
});

describe("serializeCommand", () => {
  const commands = fixtures.filter((f) => f.json.dir === "command");

  it.each(commands)("round-trips the $json.type fixture", ({ json }) => {
    const { dir: _dir, ...command } = json as Record<string, unknown> & { dir: string };
    expect(JSON.parse(serializeCommand(command as never))).toEqual(json);
  });
});
