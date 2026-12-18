import { QueryClientProvider } from "@tanstack/react-query";
import {
  createMemoryHistory,
  createRootRoute,
  createRouter,
  RouterContextProvider,
} from "@tanstack/react-router";
import { render, type RenderOptions } from "@testing-library/react";
import { Fragment, type ReactElement, type ReactNode } from "react";
import { createQueryClient } from "@/shared/api";

export const renderWithProviders = (
  ui: ReactElement,
  { wrapper: Wrapper = Fragment, ...options }: RenderOptions = {},
) => {
  const queryClient = createQueryClient({ retry: false });
  const router = createRouter({
    routeTree: createRootRoute(),
    history: createMemoryHistory(),
  });
  const Providers = ({ children }: { children: ReactNode }) => (
    <QueryClientProvider client={queryClient}>
      <RouterContextProvider router={router}>
        <Wrapper>{children}</Wrapper>
      </RouterContextProvider>
    </QueryClientProvider>
  );
  return render(ui, { wrapper: Providers, ...options });
};
