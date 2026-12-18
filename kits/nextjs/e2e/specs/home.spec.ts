import { expect, test } from "../fixtures";

// 서버 컴포넌트가 불러온 목록은 e2e/setup/stub-api.ts 의 고정 JSON 이다(playwright.config.ts 의 webServer)
test.describe("Feature: 홈 기사 목록", () => {
  test.describe("Scenario: 홈을 연다", () => {
    test("기사 제목과 상태 뱃지가 보인다", async ({ homePage }) => {
      await homePage.goto();
      await expect(homePage.item("첫 기사")).toBeVisible();
      await expect(homePage.item("초안")).toBeVisible();
    });
  });
});
