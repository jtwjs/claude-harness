import { useSuspenseQuery } from "@tanstack/react-query";
import { articleQueries } from "../api/article-queries";

export const useArticleList = () =>
  useSuspenseQuery(articleQueries.list()).data;
