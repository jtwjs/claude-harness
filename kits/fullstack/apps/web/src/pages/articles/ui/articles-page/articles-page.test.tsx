import { screen } from "@testing-library/react";
import { userEvent } from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { articleHandlers } from "@/entities/article/api/article.msw";
import { publishedArticle } from "@/entities/article/fixtures";
import { server } from "@/shared/msw/server";
import { context } from "@/shared/test/bdd";
import { renderWithProviders } from "@/shared/test/render";
import { ArticlesPage } from "./articles-page";

describe("ArticlesPage", () => {
  it("GET /api/articles 결과를 목록으로 보여 준다", async () => {
    server.use(articleHandlers.list([publishedArticle]));

    renderWithProviders(<ArticlesPage />);

    expect(await screen.findByText("첫 기사")).toBeInTheDocument();
  });

  context("서버가 ProblemDetail 로 답한 경우", () => {
    it("detail 을 보여 준다", async () => {
      server.use(articleHandlers.listProblem(503, "점검 중"));

      renderWithProviders(<ArticlesPage />);

      expect(await screen.findByRole("alert")).toHaveTextContent("점검 중");
    });
  });

  context("실패한 뒤 다시 시도한 경우", () => {
    it("목록을 다시 불러온다", async () => {
      server.use(articleHandlers.listProblem(503, "점검 중"));
      renderWithProviders(<ArticlesPage />);
      await screen.findByRole("alert");

      server.use(articleHandlers.list([publishedArticle]));
      await userEvent.click(screen.getByRole("button", { name: "다시 시도" }));

      expect(await screen.findByText("첫 기사")).toBeInTheDocument();
    });
  });
});
