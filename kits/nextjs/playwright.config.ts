import { defineConfig, devices } from "@playwright/test";
import { APP_PORT, STUB_API_PORT } from "./e2e/setup/ports";

// E2E 는 verify 에 넣지 않고 CI 별도 잡으로 돈다 (브라우저 설치가 필요하다)
// 서버를 재사용하지 않고 이 kit 전용 포트로 새로 띄운다 — 재사용이 켜져 있으면 그 포트에 다른 프로젝트 서버가 떠 있을 때 엉뚱한 앱을 테스트하고 통과한다
export default defineConfig({
  testDir: "./e2e/specs",
  use: { baseURL: `http://localhost:${APP_PORT}` },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      // 서버 컴포넌트가 부르는 백엔드를 고정 JSON 으로 대신한다(e2e/setup/stub-api.ts)
      command: "node e2e/setup/stub-api.ts",
      url: `http://localhost:${STUB_API_PORT}/api/articles`,
      env: { STUB_API_PORT: String(STUB_API_PORT) },
      reuseExistingServer: false,
    },
    {
      command: `pnpm build && pnpm start --port ${APP_PORT}`,
      url: `http://localhost:${APP_PORT}`,
      env: { API_BASE_URL: `http://localhost:${STUB_API_PORT}` },
      reuseExistingServer: false,
      timeout: 180_000,
    },
  ],
});
