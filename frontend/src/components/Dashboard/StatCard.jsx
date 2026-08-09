export default function StatCard({ icon: Icon, label, value, accent = "text-text" }) {
  return (
    <div className="rounded-lg border border-border bg-surface px-4 py-3">
      <div className="flex items-center gap-2 text-text-dim">
        {Icon && <Icon className="h-4 w-4" />}
        <span className="text-xs uppercase tracking-wide">{label}</span>
      </div>
      <p className={`mt-1 font-display text-xl font-semibold ${accent}`}>{value}</p>
    </div>
  );
}
