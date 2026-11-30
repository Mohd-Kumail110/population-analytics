import { useEffect, useState } from 'react'
import { GeoJSON, MapContainer, TileLayer } from 'react-leaflet'
import { compact, num } from '../../utils/format'

// Natural Earth 110m boundaries (public/geo/countries.geojson). Data is joined on ISO 3166-1 alpha-3.
let geoPromise
const loadGeo = () => (geoPromise ||= fetch('/geo/countries.geojson').then((r) => { if (!r.ok) throw new Error('Map boundaries could not be loaded'); return r.json() }))
const isoOf = (p) => (p.ISO_A3_EH && p.ISO_A3_EH !== '-99' ? p.ISO_A3_EH : p.ADM0_A3 === 'KOS' ? 'XKX' : p.ADM0_A3) // XKX = Kosovo (World Bank code)

const lerp = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t))
const LOW = [30, 58, 138], HIGH = [103, 232, 249]
function colourFor(metric, v, lo, hi) {
  if (v == null) return '#16233f'
  if (metric === 'growth') { // diverging: shrinking = amber, growing = blue/cyan
    if (v < 0) return `rgb(${lerp([245, 158, 11], [180, 83, 9], Math.min(1, -v / 2))})`
    return `rgb(${lerp(LOW, HIGH, Math.min(1, v / 4))})`
  }
  const t = hi > lo ? (Math.log(Math.max(v, lo)) - Math.log(lo)) / (Math.log(hi) - Math.log(lo)) : 0.5 // log scale: values span orders of magnitude
  return `rgb(${lerp(LOW, HIGH, t)})`
}

/** rows: [{iso3, name, value}] — choropleth keyed by ISO3. Reports how many data rows matched a map shape. */
export default function PopMap({ rows, metric, label, year, height = 380 }) {
  const [geo, setGeo] = useState(null), [err, setErr] = useState(null)
  useEffect(() => { loadGeo().then(setGeo).catch((e) => setErr(e.message)) }, [])
  if (err) return <div className="p-4 text-sm text-red-300">{err}</div>
  if (!geo) return <div className="p-4 text-sm text-slate-400">Loading map…</div>
  const byIso = Object.fromEntries(rows.map((r) => [r.iso3, r]))
  const vals = rows.map((r) => r.value).filter((v) => v != null && (metric === 'growth' || v > 0))
  const lo = Math.min(...vals), hi = Math.max(...vals)
  const shapes = new Set(geo.features.map((f) => isoOf(f.properties)))
  const withData = rows.filter((r) => r.value != null)
  const matched = withData.filter((r) => shapes.has(r.iso3)).length
  const fmt = metric === 'population' ? compact : (v) => num(v)
  return (
    <>
      <MapContainer center={[20, 10]} zoom={2} minZoom={1} scrollWheelZoom style={{ height, width: '100%' }} worldCopyJump>
        <TileLayer attribution='&copy; OpenStreetMap &copy; CARTO' url="https://{s}.basemaps.cartocdn.com/dark_all_nolabels/{z}/{x}/{y}{r}.png" />
        <GeoJSON key={`${metric}-${year}-${rows.length}`} data={geo}
          style={(f) => ({ fillColor: colourFor(metric, byIso[isoOf(f.properties)]?.value, lo, hi), fillOpacity: 0.85, color: '#0a1428', weight: 0.6 })}
          onEachFeature={(f, layer) => {
            const r = byIso[isoOf(f.properties)]
            layer.bindTooltip(`<strong>${r?.name ?? f.properties.NAME}</strong><br/>${label} (${year}): ${r?.value != null ? fmt(r.value) : 'no data'}`, { sticky: true })
          }} />
      </MapContainer>
      <p className="mt-2 text-xs text-slate-400">
        {matched} of {withData.length} countries with data are drawn on this 110m map ({metric === 'growth' ? 'amber = shrinking, blue = growing' : 'log colour scale, dark to light = low to high'}); very small states are not drawn but remain in charts and tables.
      </p>
    </>
  )
}
