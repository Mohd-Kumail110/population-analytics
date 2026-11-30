import { useState } from 'react'
import { CartesianGrid, Legend, Line, LineChart, Tooltip, XAxis, YAxis } from 'recharts'
import { useApp } from '../hooks/useApp'
import { useFetch } from '../hooks/useFetch'
import { getPopulation, IND } from '../services/api'
import Async from '../components/ui/Async'
import Card from '../components/ui/Card'
import DataTable from '../components/ui/DataTable'
import { CountryPicker, ExportButton, Select } from '../components/ui/Controls'
import { Chart, axisProps, gridColor, tooltipStyle } from '../components/charts/ChartKit'
import { COLORS, compact, num, pickDefaults } from '../utils/format'
import { downloadCsv } from '../utils/export'

const METRICS = [{ value: IND.POP, label: 'Population' }, { value: IND.GROW, label: 'Growth rate (%)' }, { value: IND.DENS, label: 'Density (/km²)' }]

export default function Trends() {
  const { countries, years, nameOf } = useApp()
  const [sel, setSel] = useState(() => pickDefaults(countries, ['IND', 'CHN', 'USA'], 3))
  const [metric, setMetric] = useState(IND.POP)
  const [from, setFrom] = useState(years[0])
  const [to, setTo] = useState(years.at(-1))
  const state = useFetch(() => getPopulation({ countries: sel, indicators: metric, start_year: from, end_year: to }), [sel.join(), metric, from, to])
  const fmt = metric === IND.POP ? compact : (v) => num(v)
  return (
    <>
      <Card title="Historical trends" subtitle="Choose countries, metric and year range. Years without data are left as gaps."
        actions={<>
          <Select value={metric} onChange={setMetric} options={METRICS} />
          <Select label="From" value={from} onChange={(v) => setFrom(Math.min(+v, to))} options={years} />
          <Select label="To" value={to} onChange={(v) => setTo(Math.max(+v, from))} options={years} />
        </>}>
        <div className="mb-4"><CountryPicker countries={countries} selected={sel} onChange={setSel} /></div>
        <Async state={state} isEmpty={(d) => !d.rows.length} empty="No data for these countries, metric and years in the imported datasets.">
          {(d) => {
            const byYear = {}
            d.rows.forEach((r) => { (byYear[r.year] ||= { year: r.year })[r.country] = r.value })
            const data = Object.values(byYear).sort((a, b) => a.year - b.year)
            const exportRows = data.map((r) => Object.fromEntries(Object.entries(r).map(([k, v]) => [k === 'year' ? 'year' : nameOf(k), v])))
            return (
              <>
                <div className="mb-2 flex justify-end"><ExportButton onClick={() => downloadCsv(`trends_${metric}.csv`, exportRows)} /></div>
                <Chart height={340}>
                  <LineChart data={data}>
                    <CartesianGrid stroke={gridColor} />
                    <XAxis dataKey="year" {...axisProps} /><YAxis tickFormatter={fmt} {...axisProps} />
                    <Tooltip {...tooltipStyle} formatter={(v) => fmt(v)} /><Legend />
                    {sel.map((id, i) => <Line key={id} dataKey={id} name={nameOf(id)} dot={false} strokeWidth={2} stroke={COLORS[i % COLORS.length]} />)}
                  </LineChart>
                </Chart>
                <div className="mt-4"><DataTable columns={[{ key: 'year', label: 'Year' }, ...sel.map((id) => ({ key: id, label: nameOf(id), render: (v) => fmt(v) }))]} rows={data} /></div>
              </>)
          }}
        </Async>
      </Card>
    </>
  )
}
