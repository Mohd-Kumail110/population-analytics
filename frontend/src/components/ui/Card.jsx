export default function Card({ title, subtitle, actions, children, className = '' }) {
  return (
    <section className={`rounded-xl border border-navy-700 bg-navy-900/80 p-4 sm:p-5 ${className}`}>
      {(title || actions) && (
        <header className="mb-4 flex flex-wrap items-start justify-between gap-2">
          <div><h2 className="font-semibold text-slate-100">{title}</h2>{subtitle && <p className="text-xs text-slate-400">{subtitle}</p>}</div>
          <div className="flex flex-wrap items-center gap-2">{actions}</div>
        </header>
      )}
      {children}
    </section>
  )
}
