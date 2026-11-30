import { Download, X } from 'lucide-react'
import { COLORS } from '../../utils/format'

export const ExportButton = ({ onClick, label = 'Export CSV' }) => (
  <button onClick={onClick} className="flex items-center gap-1.5 rounded-lg bg-accent px-3 py-1.5 text-sm font-medium text-white hover:bg-blue-500 transition-colors">
    <Download size={14} /> {label}
  </button>
)

export const MockBadge = ({ text = 'MOCK DATA' }) => (
  <span className="rounded-full border border-amber-400/50 bg-amber-400/10 px-2.5 py-0.5 text-xs font-semibold text-amber-300">{text}</span>
)

/** Multi-select region chips. */
export function RegionChips({ regions, selected, onChange, min = 1 }) {
  const toggle = (id) => {
    if (selected.includes(id)) { if (selected.length > min) onChange(selected.filter((s) => s !== id)) }
    else onChange([...selected, id])
  }
  return (
    <div className="flex flex-wrap gap-2">
      {regions.map((r, i) => {
        const on = selected.includes(r.id)
        return (
          <button key={r.id} onClick={() => toggle(r.id)} aria-pressed={on}
            className={`rounded-full border px-3 py-1 text-xs transition-colors ${on ? 'text-white' : 'border-navy-700 text-slate-400 hover:text-slate-200'}`}
            style={on ? { borderColor: COLORS[i], background: COLORS[i] + '33' } : {}}>
            {r.name}
          </button>
        )
      })}
    </div>
  )
}

export const Select = ({ value, onChange, options, label }) => (
  <label className="flex items-center gap-2 text-sm text-slate-400">{label}
    <select value={value} onChange={(e) => onChange(e.target.value)}>
      {options.map((o) => <option key={o.value ?? o} value={o.value ?? o}>{o.label ?? o}</option>)}
    </select>
  </label>
)

/** Country multi-picker: coloured chips with remove buttons + a dropdown to add more. */
export function CountryPicker({ countries, selected, onChange, min = 1, max = 8 }) {
  const free = countries.filter((c) => !selected.includes(c.iso3))
  const nameOf = (iso) => countries.find((c) => c.iso3 === iso)?.name ?? iso
  return (
    <div className="flex flex-wrap items-center gap-2">
      {selected.map((iso, i) => (
        <span key={iso} className="flex items-center gap-1 rounded-full border px-3 py-1 text-xs text-white" style={{ borderColor: COLORS[i % COLORS.length], background: COLORS[i % COLORS.length] + '33' }}>
          {nameOf(iso)}
          {selected.length > min && <button aria-label={`Remove ${nameOf(iso)}`} onClick={() => onChange(selected.filter((s) => s !== iso))}><X size={12} /></button>}
        </span>))}
      {selected.length < max && (
        <select value="" onChange={(e) => e.target.value && onChange([...selected, e.target.value])} aria-label="Add country">
          <option value="">Add country…</option>
          {free.map((c) => <option key={c.iso3} value={c.iso3}>{c.name}</option>)}
        </select>)}
    </div>
  )
}
