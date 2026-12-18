import type { ErrorBoundaryFallbackProps } from "@suspensive/react";
import type { Meta, StoryObj } from "@storybook/react-vite";
import { use } from "react";
import { expect } from "storybook/test";
import { AsyncBoundary } from "./async-boundary";

const never = new Promise<never>(() => {});

const Pending = () => use(never);

const Broken = () => {
  throw new Error("불러오지 못했습니다.");
};

const Rejected = ({ error, reset }: ErrorBoundaryFallbackProps) => (
  <div role="alert">
    <p>{error.message}</p>
    <button type="button" onClick={reset}>
      다시 시도
    </button>
  </div>
);

const meta = {
  title: "shared/AsyncBoundary",
  component: AsyncBoundary,
  args: {
    pendingFallback: <p>불러오는 중…</p>,
    rejectedFallback: Rejected,
    children: <p>내용</p>,
  },
} satisfies Meta<typeof AsyncBoundary>;

export default meta;
type Story = StoryObj<typeof meta>;

export const Resolved: Story = {
  name: "내용",
  play: async ({ canvas }) => {
    await expect(canvas.getByText("내용")).toBeVisible();
  },
};

export const Loading: Story = {
  name: "불러오는 중",
  args: { children: <Pending /> },
  play: async ({ canvas }) => {
    await expect(await canvas.findByText("불러오는 중…")).toBeVisible();
  },
};

export const Failed: Story = {
  name: "실패",
  args: { children: <Broken /> },
  play: async ({ canvas }) => {
    await expect(await canvas.findByRole("alert")).toHaveTextContent(
      "불러오지 못했습니다.",
    );
  },
};
