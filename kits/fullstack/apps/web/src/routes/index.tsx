import { createFileRoute } from "@tanstack/react-router";
import { articleQueries } from "@/entities/article";
import { ArticlesPage } from "@/pages/articles";

export const Route = createFileRoute("/")({
  loader: ({ context }) =>
    context.queryClient
      .query({ ...articleQueries.list(), staleTime: "static" })
      .catch(() => undefined),
  component: ArticlesPage,
});
