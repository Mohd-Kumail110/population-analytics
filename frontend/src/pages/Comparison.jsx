import { useState } from 'react'
import { Bar, BarChart, CartesianGrid, Cell, Tooltip, XAxis, YAxis } from 'recharts'
import { useApp } from '../hooks/useApp'
import { useFetch } from '../hooks/useFetch'
import { getCompare, IND } from '../services/api'
import Async, { Notice } from '../components/ui/Async'
import Card from '../components/ui/Card'
import DataTable from '../components/ui/DataTable'
import { CountryPicker, ExportButton, Select } from '../components/ui/Controls'
import { Chart, axisProps, gridColor, tooltipStyle } from '../components/charts/ChartKit'
import { COLORS, compact, num, pickDefaults } from '../utils/format'
import { downloadCsv } from '../utils/export'

const METRICS = [{ value: IND.POP, label: 'Population' }, { value: IND.GROW, label: 'Growth rate (%)' }, { value: IND.DENS, label: 'Density (/km²)' }, { value: IND.URB, label: 'Urban population (%)' }]
const ALL = METRICS.map((m) => m.value)

export default function Comparison() {
  const { countries, year, nameOf } = useApp()
  const [sel, setSel] = useState(() => pickDefaults(countries, ['IND', 'CHN', 'USA', 'BRA'], 4))
  const [metric, setMetric] = useState(IND.POP)
  const state = useFetch(() => getCompare({ year, countries: sel, indicators: ALL }), [year, sel.join()])
  const fmt = metric === IND.POP ? compact : (v) => num(v)
  return (
    <Card title={`Compare countries: ${year}`} subtitle="Year follows the slider in the top bar. Missing values are shown as —, never estimated."
      actions={<Select value={metric} onChange={setMetric} options={METRICS} />}>
      <div className="mb-4"><CountryPicker countries={countries} selected={sel} onChange={setSel} min={2} max={10} /></div>
      <Async state={state} isEmpty={(d) => !d.rows.length} empty={`None of the selected countries have data for ${year}.`}>
        {(d) => {
          const rows = d.rows.map((r) => ({ name: r.name, iso3: r.iso3, population: r.values[IND.POP], growth: r.values[IND.GROW], density: r.values[IND.DENS], urban: r.values[IND.URB] }))
          const key = { [IND.POP]: 'population', [IND.GROW]: 'growth', [IND.DENS]: 'density', [IND.URB]: 'urban' }[metric]
          const plot = rows.filter((r) => r[key] != null).sort((a, b) => b[key] - a[key])
          const absent = sel.filter((id) => !d.rows.some((r) => r.iso3 === id))
          return (
            <>
              {absent.length > 0 && <div className="mb-3"><Notice>No {year} data for: {absent.map(nameOf).join(', ')}.</Notice></div>}
              <div className="mb-2 flex justify-end"><ExportButton onClick={() => downloadCsv(`comparison_${year}.csv`, rows)} /></div>
              {plot.length ? (
                <Chart height={320}>
                  <BarChart data={plot}>
                    <CartesianGrid stroke={gridColor} vertical={false} />
                    <XAxis dataKey="name" {...axisProps} /><YAxis tickFormatter={fmt} {...axisProps} />
                    <Tooltip {...tooltipStyle} formatter={(v) => fmt(v)} cursor={{ fill: '#162a5255' }} />
                    <Bar dataKey={key} radius={[4, 4, 0, 0]}>{plot.map((r) => <Cell key={r.iso3} fill={COLORS[sel.indexOf(r.iso3) % COLORS.length]} />)}</Bar>
                  </BarChart>
                </Chart>) : <Notice>No values for this metric in {year}.</Notice>}
              <div className="mt-4"><DataTable columns={[
                { key: 'name', label: 'Country' }, { key: 'population', label: 'Population', render: compact },
                { key: 'growth', label: 'Growth %', render: (v) => num(v) }, { key: 'density', label: 'Density /km²', render: (v) => num(v) }, { key: 'urban', label: 'Urban %', render: (v) => num(v, 1) }]} rows={rows} /></div>
            </>)
        }}
      </Async>
    </Card>
  )
}
