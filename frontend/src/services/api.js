// Single data-access layer. Every call hits the FastAPI backend. There is NO fallback to mock data:
// if the backend or a dataset is unavailable the UI shows an error or an empty state.
const BASE = (import.meta.env.VITE_API_URL || '/api').replace(/\/$/, '')
export const IS_MOCK = false

async function get(path, params = {}) {
  const qs = new URLSearchParams(
    Object.entries(params).filter(([, v]) => v != null && v !== '').map(([k, v]) => [k, Array.isArray(v) ? v.join(',') : v]))
  let res
  try { res = await fetch(`${BASE}${path}?${qs}`) } catch {
    throw new Error('Cannot reach the backend API. Start it with: cd backend && uvicorn app.main:app --reload --port 8000')
  }
  if (!res.ok) {
    let msg = `Request failed (${res.status})`
    try { msg = (await res.json()).error?.message || msg } catch { /* keep default */ }
    throw new Error(msg)
  }
  return res.json()
}

export const IND = { POP: 'SP.POP.TOTL', GROW: 'SP.POP.GROW', DENS: 'EN.POP.DNST', URB: 'SP.URB.TOTL.IN.ZS', RUR: 'SP.RUR.TOTL.ZS',
  A014: 'SP.POP.0014.TO.ZS', A1564: 'SP.POP.1564.TO.ZS', A65: 'SP.POP.65UP.TO.ZS' }

export const getHealth = () => get('/health')
export const getRegions = () => get('/regions')
export const getIndicators = () => get('/indicators')
export const getDatasets = () => get('/datasets')
export const getPopulation = (p) => get('/population', { indicators: IND.POP, ...p })   // {countries, indicators, start_year, end_year, aggregate}
export const getCompare = (p) => get('/compare', p)                                   // {year, countries, indicators}
export const getModels = () => get('/models')                         // training status + evaluation summary
export const getModelMetrics = () => get('/models/metrics')           // per-country holdout metrics
export const getPredictions = (p) => get('/predictions', p)           // {country, horizon, model}
