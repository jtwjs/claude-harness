import { connection } from "next/server";
import { StatusBadge } from "@/entities/article";
import { getArticles } from "@/entities/article/index.server";

export const ArticlesSection = async () => {
  await connection();
  const articles = await getArticles();
  if (articles.length === 0)
    return <p className="text-zinc-500">기사가 없습니다.</p>;
  return (
    <ul className="flex flex-col gap-2">
      {articles.map((article) => (
        <li key={article.id} className="flex items-center gap-2">
          <strong>{article.title}</strong>
          <StatusBadge status={article.status} />
        </li>
      ))}
    </ul>
  );
};
