export default function KPICard({ icon: Icon, label, value, hint }) {
  return (
    <div className="rounded-xl border border-navy-700 bg-gradient-to-br from-navy-800 to-navy-900 p-4">
      <div className="flex items-center justify-between text-slate-400 text-sm">{label}<Icon size={18} className="text-accent-soft" /></div>
      <div className="mt-2 text-2xl font-bold text-white">{value}</div>
      {hint && <div className="text-xs text-slate-400 mt-1">{hint}</div>}
    </div>
  )
}
