import { cn } from "@/lib/utils";

export function StatCard({
  label,
  value,
  note,
  accent = "teal",
  icon,
  className,
  delay = 0,
}: {
  label: string;
  value: React.ReactNode;
  note?: string;
  accent?: "teal" | "cyan" | "amber" | "rose" | "violet";
  icon?: React.ReactNode;
  className?: string;
  delay?: number;
}) {
  const color = {
    teal: "text-teal border-teal/20 bg-teal/[0.06]",
    cyan: "text-cyan border-cyan/20 bg-cyan/[0.06]",
    amber: "text-amber border-amber/20 bg-amber/[0.06]",
    rose: "text-rose border-rose/20 bg-rose/[0.06]",
    violet: "text-violet border-violet/20 bg-violet/[0.06]",
  }[accent];
  return (
    <div
      className={cn("panel panel-hover reveal p-5", className)}
      style={{ animationDelay: `${delay}ms` }}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="metric-label">{label}</div>
        {icon ? <div className={cn("grid h-8 w-8 place-items-center rounded-lg border", color)}>{icon}</div> : null}
      </div>
      <div className="metric-value mt-3 text-white">{value}</div>
      {note ? <div className="metric-note mt-2">{note}</div> : null}
    </div>
  );
}
