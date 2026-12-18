import type { ErrorBoundaryFallbackProps } from "@suspensive/react";
import { ApiError } from "@/shared/api";
import { AsyncBoundary } from "@/shared/ui/async-boundary";
import { ArticlesSection } from "../articles-section";

const errorMessage = (error: Error) =>
  error instanceof ApiError ? error.detail : "불러오지 못했습니다.";

const ArticlesError = ({ error, reset }: ErrorBoundaryFallbackProps) => (
  <div role="alert" className="flex items-center gap-2">
    <p>{errorMessage(error)}</p>
    <button type="button" onClick={reset} className="underline">
      다시 시도
    </button>
  </div>
);

export const ArticlesPage = () => (
  <main className="flex flex-col gap-4 p-6">
    <h1 className="text-2xl font-bold">기사</h1>
    <AsyncBoundary
      pendingFallback={<p>불러오는 중…</p>}
      rejectedFallback={ArticlesError}
    >
      <ArticlesSection />
    </AsyncBoundary>
  </main>
);
