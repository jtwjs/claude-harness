import { describe, expect, it } from "vitest";
import { context } from "@/shared/test/bdd";
import { cn } from "./cn";

describe("cn", () => {
  it("거짓 값은 빼고 클래스를 공백 하나로 잇는다", () => {
    expect(cn("px-2", false, undefined, null, "", "py-1")).toBe("px-2 py-1");
  });

  it("조건 객체에서 참인 키만 남긴다", () => {
    expect(cn("text-sm", { "font-bold": true, italic: false })).toBe(
      "text-sm font-bold",
    );
  });

  context("같은 속성의 클래스가 겹치는 경우", () => {
    it("뒤에 온 것이 이긴다", () => {
      expect(cn("px-2 text-zinc-700", "px-4")).toBe("text-zinc-700 px-4");
    });
  });
});
