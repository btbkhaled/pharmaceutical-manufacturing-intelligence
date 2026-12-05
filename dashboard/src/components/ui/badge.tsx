import { cn } from "@/lib/utils";

const STYLES = {
  real: "pill-teal",
  literature: "pill-cyan",
  simulated: "pill-amber",
  benchmark: "pill-violet",
  danger: "pill-rose",
  neutral: "",
};

export function Badge({
  children,
  variant = "neutral",
  className,
}: {
  children: React.ReactNode;
  variant?: keyof typeof STYLES;
  className?: string;
}) {
  return <span className={cn("pill", STYLES[variant], className)}>{children}</span>;
}
