import { useState } from 'react'
import { ArrowUpDown } from 'lucide-react'

/** columns: [{key, label, render?}] — click header to sort. */
export default function DataTable({ columns, rows }) {
  const [sort, setSort] = useState({ key: null, dir: 1 })
  const sorted = sort.key ? [...rows].sort((a, b) => ((a[sort.key] ?? -Infinity) > (b[sort.key] ?? -Infinity) ? 1 : -1) * sort.dir) : rows
  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead><tr className="border-b border-navy-700 text-left text-slate-400">
          {columns.map((c) => (
            <th key={c.key} className="py-2 pr-4 font-medium">
              <button className="flex items-center gap-1 hover:text-white" onClick={() => setSort({ key: c.key, dir: sort.key === c.key ? -sort.dir : 1 })}>
                {c.label}<ArrowUpDown size={12} />
              </button>
            </th>))}
        </tr></thead>
        <tbody>{sorted.map((r, i) => (
          <tr key={i} className="border-b border-navy-800 hover:bg-navy-800/60">
            {columns.map((c) => <td key={c.key} className="py-2 pr-4">{c.render ? c.render(r[c.key], r) : r[c.key]}</td>)}
          </tr>))}
        </tbody>
      </table>
    </div>
  )
}
