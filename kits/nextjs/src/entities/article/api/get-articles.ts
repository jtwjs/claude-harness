import "server-only";
import { cacheLife, cacheTag } from "next/cache";
import { z } from "zod";
import { env } from "@/shared/config/env";

const articleSchema = z.object({
  id: z.number(),
  title: z.string(),
  status: z.enum(["DRAFT", "PUBLISHED"]),
  publishedAt: z.string().nullable(),
});

export type Article = z.infer<typeof articleSchema>;

export const getArticles = async (): Promise<Article[]> => {
  "use cache";
  cacheTag("articles");
  cacheLife("minutes");
  const response = await fetch(`${env.API_BASE_URL}/api/articles`);
  if (!response.ok)
    throw new Error(`GET /api/articles 가 ${response.status} 로 실패했다`);
  return z.array(articleSchema).parse(await response.json());
};
