import { useState } from 'react'
import { Menu, X } from 'lucide-react'
import { pages } from '../../pages'
import { useApp } from '../../hooks/useApp'
import { Notice } from '../ui/Async'

export default function Layout({ route, children }) {
  const [open, setOpen] = useState(false)
  const { year, setYear, years, hasData, datasets } = useApp()
  return (
    <div className="flex min-h-screen">
      {open && <div className="fixed inset-0 z-30 bg-black/60 lg:hidden" onClick={() => setOpen(false)} />}
      <aside className={`fixed z-40 h-full w-64 shrink-0 border-r border-navy-700 bg-navy-950 p-4 transition-transform lg:sticky lg:top-0 lg:h-screen lg:translate-x-0 ${open ? 'translate-x-0' : '-translate-x-full'}`}>
        <div className="mb-6 flex items-center justify-between">
          <div className="font-bold text-white">Population<span className="text-accent-soft"> Analytics</span></div>
          <button className="lg:hidden" aria-label="Close menu" onClick={() => setOpen(false)}><X size={20} /></button>
        </div>
        <nav className="space-y-1">
          {Object.entries(pages).map(([key, p]) => (
            <a key={key} href={`#${key}`} onClick={() => setOpen(false)}
              className={`flex items-center gap-3 rounded-lg px-3 py-2 text-sm transition-colors ${route === key ? 'bg-accent/20 text-white' : 'text-slate-400 hover:bg-navy-800 hover:text-slate-100'}`}>
              <p.icon size={18} /> {p.label}
            </a>))}
        </nav>
      </aside>
      <div className="min-w-0 flex-1">
        <header className="sticky top-0 z-20 flex flex-wrap items-center gap-3 border-b border-navy-700 bg-navy-950/90 px-4 py-3 backdrop-blur sm:px-6">
          <button className="lg:hidden" aria-label="Open menu" onClick={() => setOpen(true)}><Menu size={22} /></button>
          <h1 className="text-lg font-semibold text-white">{(pages[route] || pages.overview).label}</h1>
          <span className={`rounded-full border px-2.5 py-0.5 text-xs font-semibold ${hasData ? 'border-emerald-400/50 bg-emerald-400/10 text-emerald-300' : 'border-amber-400/50 bg-amber-400/10 text-amber-300'}`}>
            {hasData ? `LIVE DATA · ${datasets.length} dataset${datasets.length === 1 ? '' : 's'}` : 'NO DATA IMPORTED'}
          </span>
          <label className="ml-auto flex items-center gap-2 text-sm text-slate-400">Year
            <input type="range" disabled={!hasData} min={years[0] ?? 0} max={years.at(-1) ?? 0} value={year ?? 0} onChange={(e) => setYear(+e.target.value)} className="w-28 sm:w-40 !p-0 accent-blue-500" />
            <span className="w-10 font-semibold text-white">{hasData ? year : '—'}</span>
          </label>
        </header>
        <main className="space-y-4 p-4 sm:p-6">{hasData || route === 'dataset' ? children : (
          <Notice>No datasets have been imported yet. Download data and import it (see README: <code>python scripts/fetch_worldbank.py</code> then <code>python -m app.cli import-all</code>), then reload.</Notice>)}</main>
      </div>
    </div>
  )
}
