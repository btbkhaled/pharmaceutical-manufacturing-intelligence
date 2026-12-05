export function Empty({ text }: { text: string }) {
  return (
    <div className="rounded-xl border border-dashed border-line/80 bg-white/[0.01] p-6 text-center text-xs text-muted">
      {text}
    </div>
  );
}
