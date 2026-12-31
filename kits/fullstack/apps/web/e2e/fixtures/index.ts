import { test as base, expect } from "@playwright/test";
import { type ArticlesPage, createArticlesPage } from "../pom/articles.page";

// spec 은 @playwright/test 대신 여기서 describe·context·it·expect 를 받는다. Page Object 는 픽스처로 주입한다.
// 두 번째 인자 이름을 use 로 두면 react-hooks 규칙이 훅으로 오인한다 — provide 로 쓴다.
type Fixtures = { articlesPage: ArticlesPage };

export const it = base.extend<Fixtures>({
  // 모든 /api/ 호출의 기본 응답은 501 + 경로다. spec 의 page.route 가 나중에 걸리므로 먼저 받는다(Playwright 는 나중 등록을 먼저 본다).
  // 스텁 안 된 호출이 하나라도 있었으면 테스트 끝에 실패한다 — 200 · {} 로 넘기면 화면이 원인 모를 오류로 깨진다
  // spec 스텁은 page.route 로 건다 — context.route 는 page 에 걸린 이 기본 스텁에 가려진다
  page: async ({ page }, provide) => {
    const unstubbed: string[] = [];
    await page.route(
      (url) => url.pathname.startsWith("/api/"),
      (route) => {
        const request = route.request();
        const call = `${request.method()} ${new URL(request.url()).pathname}`;
        unstubbed.push(call);
        return route.fulfill({
          status: 501,
          contentType: "text/plain; charset=utf-8",
          body: `스텁 없음: ${call}`,
        });
      },
    );
    await provide(page);
    expect(
      unstubbed,
      "스텁 안 된 API 호출이 있었다 — spec 에 page.route 를 더한다",
    ).toEqual([]);
  },
  articlesPage: async ({ page }, provide) => {
    await provide(createArticlesPage(page));
  },
});

export const describe = it.describe;
export const context = it.describe;

export { expect };
