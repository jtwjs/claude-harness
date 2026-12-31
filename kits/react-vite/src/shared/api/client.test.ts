import { describe, expect, it } from "vitest";
import { context } from "@/shared/test/bdd";
import { ApiError, unwrap } from "./client";

const res = (status: number) => new Response(null, { status });

describe("unwrap", () => {
  context("성공한 경우", () => {
    it("data 를 돌려준다", async () => {
      await expect(
        unwrap(Promise.resolve({ data: [1, 2], response: res(200) })),
      ).resolves.toEqual([1, 2]);
    });
  });

  context("성공인데 본문이 없는 경우", () => {
    it("undefined 대신 상태 코드(204)가 든 에러를 던진다", async () => {
      await expect(
        unwrap(Promise.resolve({ response: res(204) })),
      ).rejects.toThrow("204");
    });
  });

  it("ProblemDetail 을 ApiError(status, detail) 로 바꾼다", async () => {
    const error = {
      status: 404,
      title: "Not Found",
      detail: "article 9 not found",
    };
    await expect(
      unwrap(Promise.resolve({ error, response: res(404) })),
    ).rejects.toEqual(new ApiError(404, "article 9 not found"));
  });

  context("ProblemDetail 에 detail 이 없는 경우", () => {
    it("title 을 쓴다", async () => {
      const error = { status: 400, title: "Bad Request" };
      await expect(
        unwrap(Promise.resolve({ error, response: res(400) })),
      ).rejects.toMatchObject({
        status: 400,
        detail: "Bad Request",
      });
    });
  });
});
