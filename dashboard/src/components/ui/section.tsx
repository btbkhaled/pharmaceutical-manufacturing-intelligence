import { cn } from "@/lib/utils";

export function Section({
  kicker,
  title,
  description,
  children,
  className,
  actions,
}: {
  kicker?: string;
  title: string;
  description?: string;
  children: React.ReactNode;
  className?: string;
  actions?: React.ReactNode;
}) {
  return (
    <section className={cn("mt-10", className)}>
      <div className="mb-5 flex flex-col gap-2 sm:flex-row sm:items-end sm:justify-between">
        <div>
          {kicker ? <div className="eyebrow">{kicker}</div> : null}
          <h2 className="display mt-1 text-xl font-bold text-white sm:text-2xl">{title}</h2>
          {description ? <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted">{description}</p> : null}
        </div>
        {actions ? <div className="flex shrink-0 items-center gap-2">{actions}</div> : null}
      </div>
      {children}
    </section>
  );
}
