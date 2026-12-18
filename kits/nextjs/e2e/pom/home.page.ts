import type { Page } from "@playwright/test";

// 홈 화면(src/_pages/home)의 Page Object. 위치(locator)와 이동만 둔다 — 단언은 spec 이 한다.
export const createHomePage = (page: Page) => ({
  goto: () => page.goto("/"),
  item: (text: string) => page.getByText(text),
});

export type HomePage = ReturnType<typeof createHomePage>;
