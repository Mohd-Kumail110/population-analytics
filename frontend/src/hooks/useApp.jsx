import { createContext, useContext, useEffect, useState } from 'react'
import { getDatasets, getIndicators, getPopulation, getRegions } from '../services/api'
import { AlertCircle, Loader2 } from 'lucide-react'

const Ctx = createContext(null)
export const useApp = () => useContext(Ctx)

/** Loads reference data once from the backend and holds the global year filter. */
export function AppProvider({ children }) {
  const [boot, setBoot] = useState({ loading: true, error: null, data: null })
  const [year, setYear] = useState(null)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    setBoot({ loading: true, error: null, data: null })
    Promise.all([getRegions(), getIndicators(), getDatasets(), getPopulation({ aggregate: 'sum' })])
      .then(([reg, ind, ds, tot]) => {
        const pop = ind.indicators.find((i) => i.code === 'SP.POP.TOTL')
        const hasData = !!pop?.records
        const rows = tot.rows
        const maxC = Math.max(0, ...rows.map((r) => r.countries))
        // default year = latest year where >= 90% of the best-covered year's countries have data (avoids sparse latest years)
        const good = rows.filter((r) => r.countries >= 0.9 * maxC).map((r) => r.year)
        const years = hasData ? Array.from({ length: pop.year_max - pop.year_min + 1 }, (_, i) => pop.year_min + i) : []
        setYear((y) => y ?? (good.length ? Math.max(...good) : years.at(-1) ?? null))
        setBoot({ loading: false, error: null, data: { countries: reg.countries, regions: reg.regions, indicators: ind.indicators, datasets: ds.datasets, years, hasData } })
      })
      .catch((e) => setBoot({ loading: false, error: e.message, data: null }))
  }, [attempt])

  if (boot.loading) return <div className="flex items-center gap-2 p-8 text-slate-400"><Loader2 className="animate-spin" size={18} /> Connecting to backend…</div>
  if (boot.error) return (
    <div className="mx-auto mt-16 max-w-xl rounded-xl border border-red-400/40 bg-red-400/10 p-6 text-red-200">
      <div className="mb-2 flex items-center gap-2 font-semibold"><AlertCircle size={18} /> Backend unavailable</div>
      <p className="text-sm">{boot.error}</p>
      <button className="mt-4 rounded-lg bg-accent px-3 py-1.5 text-sm text-white" onClick={() => setAttempt((a) => a + 1)}>Retry</button>
    </div>)
  const nameOf = (iso) => boot.data.countries.find((c) => c.iso3 === iso)?.name ?? iso
  return <Ctx.Provider value={{ ...boot.data, year, setYear, nameOf, reload: () => setAttempt((a) => a + 1) }}>{children}</Ctx.Provider>
}
