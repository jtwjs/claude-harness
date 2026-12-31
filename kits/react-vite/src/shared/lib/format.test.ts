import { describe, expect, it } from "vitest";
import { context } from "@/shared/test/bdd";
import { formatDateTime } from "./format";

describe("formatDateTime", () => {
  context("시간대를 넘기지 않은 경우", () => {
    it("서비스 시간대(Asia/Seoul)로 찍어 날짜가 넘어간다", () => {
      expect(formatDateTime("2026-01-01T15:30:00Z")).toBe("2026-01-02 00:30");
    });
  });

  context("시간대를 넘긴 경우", () => {
    it("런타임 TZ 와 상관없이 그 시간대로 찍는다", () => {
      expect(formatDateTime("2026-01-01T15:30:00Z", "UTC")).toBe(
        "2026-01-01 15:30",
      );
      expect(formatDateTime("2026-01-01T15:30:00Z", "America/New_York")).toBe(
        "2026-01-01 10:30",
      );
    });
  });
});
