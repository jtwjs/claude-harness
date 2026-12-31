import { test as base, expect } from "@playwright/test";
import { createHomePage, type HomePage } from "../pom/home.page";
import { STUB_API_PORT } from "../setup/ports";

// spec 은 @playwright/test 대신 여기서 describe·context·it·expect 를 받는다. Page Object 는 픽스처로 주입한다.
// 두 번째 인자 이름을 use 로 두면 react-hooks 규칙이 훅으로 오인한다 — provide 로 쓴다.
type Fixtures = { homePage: HomePage };

export const it = base.extend<Fixtures>({
  // 서버 컴포넌트의 fetch 는 가짜 백엔드(e2e/setup/stub-api.ts)로 간다. 테스트 끝에 그 서버가 501 로 답한 호출이 있었으면 실패한다.
  // 목록은 서버가 뜬 뒤 쌓인다(빌드 때 호출 포함) — 한 번 생기면 뒤 테스트도 같이 실패하니 처음 실패한 메시지의 경로를 본다
  page: async ({ page }, provide) => {
    await provide(page);
    const response = await fetch(
      `http://localhost:${STUB_API_PORT}/__stub/unstubbed`,
    );
    expect(
      await response.json(),
      "스텁 안 된 API 호출이 있었다 — e2e/setup/stub-api.ts 에 경로를 더한다",
    ).toEqual([]);
  },
  homePage: async ({ page }, provide) => {
    await provide(createHomePage(page));
  },
});

export const describe = it.describe;
export const context = it.describe;

export { expect };
