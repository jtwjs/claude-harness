import {
  ErrorBoundary,
  type ErrorBoundaryFallbackProps,
  Suspense,
} from "@suspensive/react";
import { QueryErrorResetBoundary } from "@tanstack/react-query";
import type { FunctionComponent, ReactNode } from "react";

export interface AsyncBoundaryProps {
  pendingFallback: ReactNode;
  rejectedFallback: FunctionComponent<ErrorBoundaryFallbackProps>;
  children: ReactNode;
}

export const AsyncBoundary = ({
  pendingFallback,
  rejectedFallback,
  children,
}: AsyncBoundaryProps) => (
  <QueryErrorResetBoundary>
    {({ reset }) => (
      <ErrorBoundary onReset={reset} fallback={rejectedFallback}>
        <Suspense fallback={pendingFallback}>{children}</Suspense>
      </ErrorBoundary>
    )}
  </QueryErrorResetBoundary>
);
