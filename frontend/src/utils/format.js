export const compact = (n) => (n == null ? '—' : new Intl.NumberFormat('en', { notation: 'compact', maximumFractionDigits: 2 }).format(n))
export const num = (n, d = 2) => (n == null ? '—' : Number(n).toLocaleString('en', { maximumFractionDigits: d }))
export const COLORS = ['#3b82f6', '#22d3ee', '#a78bfa', '#34d399', '#fbbf24', '#f472b6', '#fb923c', '#94a3b8']
/** First n preferred ISO3 codes that exist in the data; falls back to the first countries available. */
export const pickDefaults = (countries, prefer, n) => {
  const have = new Set(countries.map((c) => c.iso3))
  const out = prefer.filter((c) => have.has(c)).slice(0, n)
  for (const c of countries) { if (out.length >= n) break; if (!out.includes(c.iso3)) out.push(c.iso3) }
  return out
}
export const median = (a) => { const s = [...a].sort((x, y) => x - y); return s.length ? (s[(s.length - 1) >> 1] + s[s.length >> 1]) / 2 : null }
