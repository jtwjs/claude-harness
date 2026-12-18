import { articleHandlers } from "@/entities/article/api/article.msw";

export const devHandlers = [articleHandlers.list()];
