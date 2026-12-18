import { cva } from "class-variance-authority";
import { cn, formatDateTime } from "@/shared/lib";
import { statusLabel } from "../../model/status";
import type { Article } from "../../model/types";

const statusBadge = cva("rounded px-1.5 text-sm", {
  variants: {
    status: {
      DRAFT: "bg-gray-100 text-gray-700",
      PUBLISHED: "bg-green-100 text-green-800",
    },
  },
});

export interface ArticleListProps {
  articles: Article[];
  className?: string;
}

export const ArticleList = ({ articles, className }: ArticleListProps) => {
  if (articles.length === 0)
    return <p className={cn("text-gray-500", className)}>기사가 없습니다.</p>;
  return (
    <ul className={cn("flex flex-col gap-2", className)}>
      {articles.map((a) => (
        <li key={a.id} className="flex items-center gap-2">
          <strong>{a.title}</strong>
          <span className={statusBadge({ status: a.status })}>
            {statusLabel(a.status)}
          </span>
          {a.publishedAt && (
            <time dateTime={a.publishedAt} className="text-sm text-gray-500">
              {formatDateTime(a.publishedAt)}
            </time>
          )}
        </li>
      ))}
    </ul>
  );
};
