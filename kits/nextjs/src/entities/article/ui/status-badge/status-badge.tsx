import { cva } from "class-variance-authority";
import { cn } from "@/shared/lib";
import { type ArticleStatus, statusLabel } from "../../model/status";

const badge = cva("rounded px-2 py-0.5 text-sm", {
  variants: {
    status: {
      DRAFT: "bg-zinc-100 text-zinc-700",
      PUBLISHED: "bg-emerald-100 text-emerald-800",
    },
  },
});

export interface StatusBadgeProps {
  status: ArticleStatus;
  className?: string;
}

export const StatusBadge = ({ status, className }: StatusBadgeProps) => (
  <span className={cn(badge({ status }), className)}>
    {statusLabel(status)}
  </span>
);
