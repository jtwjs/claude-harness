import { defineConfig, devices } from "@playwright/test";

// E2E 는 verify 에 넣지 않는다 (브라우저 설치가 필요하다). api 응답은 page.route 로 고정해 api 없이 돈다.
// 서버를 재사용하지 않고 이 kit 전용 포트로 새로 띄운다 — 재사용이 켜져 있으면 그 포트에 다른 프로젝트 서버가 떠 있을 때 엉뚱한 앱을 테스트하고 통과한다
const PORT = 4317;

export default defineConfig({
  testDir: "./e2e/specs",
  use: { baseURL: `http://localhost:${PORT}` },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: {
    command: `pnpm build && pnpm preview --port ${PORT} --strictPort`,
    url: `http://localhost:${PORT}`,
    reuseExistingServer: false,
    timeout: 180_000,
  },
});
