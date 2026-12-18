import type { StorybookConfig } from "@storybook/react-vite";

// 스토리는 컴포넌트 옆에 둔다(ui/<module>/<module>.stories.tsx). Storybook 설정 파일은 default export 가 규약이다.
// public/ 에 MSW 워커 스크립트(mockServiceWorker.js)가 있다. 스토리는 parameters.msw 에 핸들러를 넣는다
const config: StorybookConfig = {
  stories: ["../src/**/*.stories.@(ts|tsx)"],
  addons: ["@storybook/addon-vitest", "msw-storybook-addon"],
  framework: "@storybook/react-vite",
  staticDirs: ["../public"],
};

export default config;
