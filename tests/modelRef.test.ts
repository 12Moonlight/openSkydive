import { describe, expect, it } from "vitest";
import { formatModelRef, parseModelRef, PROVIDERS } from "../src/core/modelRef";

describe("parseModelRef", () => {
  it("splits the provider from a model id that itself contains a slash", () => {
    expect(parseModelRef("openrouter/anthropic/claude-haiku-5.5")).toEqual({
      ok: true,
      value: { provider: "openrouter", model: "anthropic/claude-haiku-5.5" },
    });
  });

  it("accepts every known provider", () => {
    for (const provider of PROVIDERS) {
      expect(parseModelRef(`${provider}/some-model`).ok).toBe(true);
    }
  });

  it("trims surrounding spaces", () => {
    expect(parseModelRef("  ollama/llama3  ")).toEqual({ ok: true, value: { provider: "ollama", model: "llama3" } });
  });

  it("rejects an unknown provider and names it", () => {
    expect(parseModelRef("acme/model")).toEqual({ ok: false, error: 'Unknown provider "acme"' });
  });

  it.each(["", "openrouter", "openrouter/", "/model"])("rejects %j as incomplete", (text) => {
    expect(parseModelRef(text)).toEqual({ ok: false, error: "Use the form provider/model" });
  });
});

describe("formatModelRef", () => {
  it("is the inverse of parse", () => {
    expect(formatModelRef({ provider: "openrouter", model: "anthropic/claude-haiku-5.5" })).toBe(
      "openrouter/anthropic/claude-haiku-5.5",
    );
  });
});
