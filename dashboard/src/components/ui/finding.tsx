import { AlertTriangle, CheckCircle2, XCircle } from "lucide-react";

import { cn } from "@/lib/utils";

const ICONS = {
  positive: CheckCircle2,
  warning: AlertTriangle,
  negative: XCircle,
};

const COLORS = {
  positive: "border-teal/20 bg-teal/[0.05] text-teal",
  warning: "border-amber/20 bg-amber/[0.05] text-amber",
  negative: "border-rose/20 bg-rose/[0.05] text-rose",
};

export function Finding({
  tone,
  title,
  children,
}: {
  tone: "positive" | "warning" | "negative";
  title: string;
  children: React.ReactNode;
}) {
  const Icon = ICONS[tone];
  return (
    <div className={cn("rounded-2xl border p-4", COLORS[tone])}>
      <div className="flex items-center gap-2 text-[12px] font-bold">
        <Icon className="h-4 w-4" />
        {title}
      </div>
      <p className="mt-2 text-[12px] leading-relaxed text-mutedstrong">{children}</p>
    </div>
  );
}
