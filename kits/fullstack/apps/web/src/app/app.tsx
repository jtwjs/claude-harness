import type { ErrorBoundaryFallbackProps } from "@suspensive/react";
import { createRouter, RouterProvider } from "@tanstack/react-router";
import { routeTree } from "@/routeTree.gen";
import { createQueryClient } from "@/shared/api";
import { AsyncBoundary } from "@/shared/ui/async-boundary";
import { AppProviders } from "./providers";

const queryClient = createQueryClient();
const router = createRouter({ routeTree, context: { queryClient } });

declare module "@tanstack/react-router" {
  interface Register {
    router: typeof router;
  }
}

const AppError = ({ reset }: ErrorBoundaryFallbackProps) => (
  <div role="alert" className="p-6">
    <p>화면을 그리지 못했습니다.</p>
    <button type="button" onClick={reset} className="underline">
      다시 시도
    </button>
  </div>
);

export const App = () => (
  <AppProviders queryClient={queryClient}>
    <AsyncBoundary pendingFallback={null} rejectedFallback={AppError}>
      <RouterProvider router={router} />
    </AsyncBoundary>
  </AppProviders>
);
