import { useState } from 'react'
import { AlertTriangle, Brain, CalendarClock, Target, Trophy } from 'lucide-react'
import { CartesianGrid, Legend, Line, LineChart, Tooltip, XAxis, YAxis } from 'recharts'
import { useFetch, combine } from '../hooks/useFetch'
import { getModelMetrics, getModels, getPopulation, getPredictions } from '../services/api'
import Async, { Notice } from '../components/ui/Async'
import Card from '../components/ui/Card'
import DataTable from '../components/ui/DataTable'
import KPICard from '../components/ui/KPICard'
import { ExportButton, Select } from '../components/ui/Controls'
import { Chart, axisProps, gridColor, tooltipStyle } from '../components/charts/ChartKit'
import { compact, num } from '../utils/format'
import { downloadCsv } from '../utils/export'

const NAMES = { linear: 'Linear Regression', random_forest: 'Random Forest' }
const pct = (v) => (v == null ? '—' : `${num(v, 2)}%`)

export default function Predictions() {
  const status = useFetch(() => getModels(), [])
  return (
    <Async state={status}>
      {(m) => (m.trained ? <Trained models={m} /> : (
        <Notice icon={Brain}>
          No models have been trained yet. In the backend folder run <code>python -m app.ml.train</code>, then reload this page.
          Training uses the population data you imported; nothing is estimated without it.
        </Notice>))}
    </Async>
  )
}

function Trained({ models }) {
  const list = useFetch(() => getModelMetrics(), [])
  return <Async state={list} isEmpty={(d) => !d.rows.length} empty="No countries were modelled.">{(d) => <Forecasts models={models} rows={d.rows} />}</Async>
}

function Forecasts({ models, rows }) {
  const [id, setId] = useState(rows.find((r) => r.country === 'IND') ? 'IND' : rows[0].country)
  const [horizon, setHorizon] = useState(10)
  const fc = useFetch(() => getPredictions({ country: id, horizon }), [id, horizon])
  const hist = useFetch(() => getPopulation({ countries: id }), [id])
  const s = models.summary
  return (
    <>
      {models.stale && <Notice icon={AlertTriangle}>New data was imported after these models were trained. Retrain with <code>python -m app.ml.train</code> to include it.</Notice>}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <KPICard icon={Brain} label="Countries modelled" value={models.countries_modeled} hint={`${models.countries_skipped} skipped (too little data)`} />
        <KPICard icon={Target} label="Median error: Linear" value={pct(s.linear.mape)} hint={`MAPE on last ${models.holdout_years} unseen years`} />
        <KPICard icon={Target} label="Median error: Random Forest" value={pct(s.random_forest.mape)} hint={`MAPE on last ${models.holdout_years} unseen years`} />
        <KPICard icon={Trophy} label="Random Forest wins" value={s.random_forest_better_share == null ? '—' : `${Math.round(s.random_forest_better_share * 100)}%`} hint="share of countries with lower MAPE" />
      </div>
      <Card title="Population forecast" subtitle="Observed history and forecasts from both models"
        actions={<>
          <Select label="Country" value={id} onChange={setId} options={rows.map((r) => ({ value: r.country, label: r.name }))} />
          <Select label="Horizon" value={horizon} onChange={(v) => setHorizon(+v)} options={[5, 10, 20, 30].map((v) => ({ value: v, label: `${v} years` }))} />
        </>}>
        <Async state={combine(fc, hist)}>
          {([f, h]) => {
            const observed = h.rows.filter((r) => r.year >= f.last_observed_year - 19)
            const byYear = {}
            observed.forEach((r) => { (byYear[r.year] ||= { year: r.year }).actual = r.value })
            Object.entries(f.forecasts).forEach(([m, pts]) => pts.forEach((p) => { (byYear[p.year] ||= { year: p.year })[m] = p.value }))
            const data = Object.values(byYear).sort((a, b) => a.year - b.year)
            const table = f.forecasts.linear.map((p, i) => ({ year: p.year, linear: p.value, random_forest: f.forecasts.random_forest[i].value }))
            const mt = ['mae', 'rmse', 'r2', 'mape'].map((k) => ({ metric: { mae: 'MAE (people)', rmse: 'RMSE (people)', r2: 'R²', mape: 'MAPE (%)' }[k],
              linear: f.metrics.linear[k], random_forest: f.metrics.random_forest[k], k }))
            const cell = (k) => (v) => (v == null ? '—' : k === 'r2' ? num(v, 3) : k === 'mape' ? num(v, 2) : compact(v))
            return (
              <>
                <div className="mb-2 flex items-center justify-between gap-2">
                  <p className="flex items-center gap-1 text-xs text-slate-400"><CalendarClock size={14} /> Trained {models.trained_at.slice(0, 10)} on {f.n_obs} consecutive observed years up to {f.last_observed_year}</p>
                  <ExportButton label="Export forecast" onClick={() => downloadCsv(`forecast_${id}.csv`, table.map((r) => ({ country: f.name, ...r })))} />
                </div>
                <Chart height={340}>
                  <LineChart data={data}>
                    <CartesianGrid stroke={gridColor} /><XAxis dataKey="year" {...axisProps} /><YAxis tickFormatter={compact} domain={['auto', 'auto']} {...axisProps} />
                    <Tooltip {...tooltipStyle} formatter={(v) => compact(v)} /><Legend />
                    <Line dataKey="actual" name="Observed" stroke="#60a5fa" strokeWidth={2} dot={false} />
                    <Line dataKey="linear" name={NAMES.linear} stroke="#fbbf24" strokeWidth={2} strokeDasharray="6 4" dot={false} />
                    <Line dataKey="random_forest" name={NAMES.random_forest} stroke="#34d399" strokeWidth={2} strokeDasharray="6 4" dot={false} />
                  </LineChart>
                </Chart>
                <div className="mt-4 grid gap-4 lg:grid-cols-2">
                  <div>
                    <h3 className="mb-1 text-sm font-semibold text-slate-200">Evaluation for {f.name}</h3>
                    <p className="mb-2 text-xs text-slate-400">Tested on the last {f.holdout_years} observed years, which the models never saw during training.</p>
                    <DataTable columns={[{ key: 'metric', label: 'Metric' }, { key: 'linear', label: NAMES.linear, render: (v, r) => cell(r.k)(v) }, { key: 'random_forest', label: NAMES.random_forest, render: (v, r) => cell(r.k)(v) }]} rows={mt} />
                  </div>
                  <div>
                    <h3 className="mb-2 text-sm font-semibold text-slate-200">Forecast table</h3>
                    <DataTable columns={[{ key: 'year', label: 'Year' }, { key: 'linear', label: NAMES.linear, render: compact }, { key: 'random_forest', label: NAMES.random_forest, render: compact }]} rows={table} />
                  </div>
                </div>
              </>)
          }}
        </Async>
      </Card>
      <Notice icon={AlertTriangle}>
        These are statistical extrapolations of historical trends, not official projections: they cannot anticipate policy changes, migration shocks or pandemics.
        Compare them with UN World Population Prospects before drawing conclusions. R² on a short holdout of a trending series can be unstable, so MAPE is the main headline error.
      </Notice>
    </>
  )
}
