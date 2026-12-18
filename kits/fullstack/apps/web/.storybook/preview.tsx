import "../src/app/styles/index.css";
import type { Preview } from "@storybook/react-vite";
import { mswLoader } from "msw-storybook-addon/csf3";

// 전역 데코레이터(테마·프로바이더)는 여기에 붙인다. MSW 는 스토리마다 parameters.msw 에 entities · features 의 *.msw.ts 핸들러를 넣는다
const preview: Preview = {
  loaders: [mswLoader()],
  parameters: {
    controls: { matchers: { date: /Date$/i } },
  },
};

export default preview;
