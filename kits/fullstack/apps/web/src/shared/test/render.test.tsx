import { useQueryClient } from "@tanstack/react-query";
import { useRouter } from "@tanstack/react-router";
import { screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { renderWithProviders } from "./render";

const Probe = ({ label }: { label: string }) => {
  const queryClient = useQueryClient();
  const router = useRouter();
  return (
    <p>
      {label} · 재시도 {String(queryClient.getDefaultOptions().queries?.retry)}{" "}
      · {router.state.location.pathname}
    </p>
  );
};

describe("renderWithProviders", () => {
  it("렌더 직후 바로 찾을 수 있고, QueryClient(재시도 끔)와 라우터를 준다", () => {
    renderWithProviders(<Probe label="처음" />);

    expect(screen.getByText("처음 · 재시도 false · /")).toBeInTheDocument();
  });

  it("rerender 해도 프로바이더가 남는다", () => {
    const { rerender } = renderWithProviders(<Probe label="처음" />);

    rerender(<Probe label="다시" />);

    expect(screen.getByText("다시 · 재시도 false · /")).toBeInTheDocument();
  });
});
