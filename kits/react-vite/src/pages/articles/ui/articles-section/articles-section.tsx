import { ArticleList, useArticleList } from "@/entities/article";

export const ArticlesSection = () => {
  const articles = useArticleList();
  return <ArticleList articles={articles} />;
};
