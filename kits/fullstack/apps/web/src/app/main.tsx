import "@/app/styles/index.css";
import "@/shared/config";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./app";

const startMockApi = async () => {
  if (!import.meta.env.DEV) return;
  const [{ worker }, { devHandlers }] = await Promise.all([
    import("@/shared/msw/browser"),
    import("@/app/msw/dev-handlers.msw"),
  ]);
  worker.use(...devHandlers);
  await worker.start({ onUnhandledFrame: "bypass" });
};

await startMockApi();

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
