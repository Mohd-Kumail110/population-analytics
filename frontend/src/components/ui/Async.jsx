import { AlertCircle, Loader2, Inbox } from 'lucide-react'

export const Notice = ({ icon: Icon = Inbox, tone = 'slate', children }) => (
  <div className={`flex items-start gap-3 rounded-lg border p-4 text-sm ${tone === 'red' ? 'border-red-400/40 bg-red-400/10 text-red-200' : 'border-navy-700 bg-navy-800/60 text-slate-300'}`}>
    <Icon size={18} className="mt-0.5 shrink-0" /><div>{children}</div>
  </div>
)

/** Renders loading / error / empty states, otherwise children(data). */
export default function Async({ state, isEmpty, empty = 'No data available for this selection.', children }) {
  if (state.loading) return <div className="flex items-center gap-2 py-10 text-slate-400"><Loader2 className="animate-spin" size={18} /> Loading…</div>
  if (state.error) return <Notice icon={AlertCircle} tone="red">{state.error}</Notice>
  if (isEmpty?.(state.data)) return <Notice>{empty}</Notice>
  return children(state.data)
}
