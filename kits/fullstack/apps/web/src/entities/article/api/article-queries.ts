import { queryOptions } from "@tanstack/react-query";
import { getArticles } from "./get-articles";

export const articleQueries = {
  all: () => ["articles"] as const,
  lists: () => [...articleQueries.all(), "list"] as const,
  list: () =>
    queryOptions({ queryKey: articleQueries.lists(), queryFn: getArticles }),
};
