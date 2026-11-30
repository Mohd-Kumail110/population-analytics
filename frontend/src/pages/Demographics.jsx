import { useState } from 'react'
import { Area, AreaChart, CartesianGrid, Cell, Legend, Line, LineChart, Pie, PieChart, Tooltip, XAxis, YAxis } from 'recharts'
import { useApp } from '../hooks/useApp'
import { useFetch } from '../hooks/useFetch'
import { getPopulation, IND } from '../services/api'
import Async, { Notice } from '../components/ui/Async'
import Card from '../components/ui/Card'
import { ExportButton, Select } from '../components/ui/Controls'
import { Chart, axisProps, gridColor, tooltipStyle } from '../components/charts/ChartKit'
import { pickDefaults } from '../utils/format'
import { downloadCsv } from '../utils/export'

const AGE = [{ code: IND.A014, name: 'Age 0–14', color: '#22d3ee' }, { code: IND.A1564, name: 'Age 15–64', color: '#3b82f6' }, { code: IND.A65, name: 'Age 65+', color: '#a78bfa' }]

export default function Demographics() {
  const { countries, year } = useApp()
  const [id, setId] = useState(() => pickDefaults(countries, ['IND'], 1)[0])
  const codes = [...AGE.map((a) => a.code), IND.URB, IND.RUR]
  const state = useFetch(() => getPopulation({ countries: id, indicators: codes }), [id])
  return (
    <Card title="Age structure and urbanisation" subtitle="Share of population (%). Only indicators present in the imported datasets are shown."
      actions={<Select label="Country" value={id} onChange={setId} options={countries.map((c) => ({ value: c.iso3, label: c.name }))} />}>
      <Async state={state} isEmpty={(d) => !d.rows.length} empty="This country has no age-group or urban/rural data in the imported datasets.">
        {(d) => {
          const byYear = {}
          d.rows.forEach((r) => { (byYear[r.year] ||= { year: r.year })[r.indicator] = r.value })
          const data = Object.values(byYear).sort((a, b) => a.year - b.year)
          const has = (c) => d.rows.some((r) => r.indicator === c)
          const ageOk = AGE.every((a) => has(a.code))
          const now = byYear[year]
          const pie = now && AGE.every((a) => now[a.code] != null) ? AGE.map((a) => ({ name: a.name, value: now[a.code], color: a.color })) : null
          return (
            <>
              <div className="mb-2 flex justify-end"><ExportButton onClick={() => downloadCsv(`demographics_${id}.csv`, data)} /></div>
              {ageOk ? (
                <div className="grid gap-4 lg:grid-cols-3">
                  <div className="lg:col-span-2">
                    <Chart height={300}>
                      <AreaChart data={data}>
                        <CartesianGrid stroke={gridColor} /><XAxis dataKey="year" {...axisProps} /><YAxis domain={[0, 100]} {...axisProps} />
                        <Tooltip {...tooltipStyle} formatter={(v) => `${v.toFixed(1)}%`} /><Legend />
                        {AGE.map((a) => <Area key={a.code} dataKey={a.code} name={a.name} stackId="1" stroke={a.color} fill={a.color} fillOpacity={0.5} />)}
                      </AreaChart>
                    </Chart>
                  </div>
                  <div>
                    <p className="mb-1 text-center text-sm text-slate-400">Composition in {year}</p>
                    {pie ? (
                      <Chart height={270}>
                        <PieChart><Pie data={pie} dataKey="value" nameKey="name" innerRadius={55} outerRadius={90} paddingAngle={2} label={({ value }) => `${value.toFixed(1)}%`}>
                          {pie.map((p) => <Cell key={p.name} fill={p.color} stroke="none" />)}</Pie><Tooltip {...tooltipStyle} /><Legend /></PieChart>
                      </Chart>) : <Notice>No age data for {year}.</Notice>}
                  </div>
                </div>) : <Notice>Age-group data (0–14, 15–64, 65+) is not available for this country in the imported datasets.</Notice>}
              <h3 className="mb-2 mt-6 text-sm font-semibold text-slate-200">Urban and rural share (%)</h3>
              {has(IND.URB) || has(IND.RUR) ? (
                <Chart height={240}>
                  <LineChart data={data}><CartesianGrid stroke={gridColor} /><XAxis dataKey="year" {...axisProps} /><YAxis domain={[0, 100]} {...axisProps} /><Tooltip {...tooltipStyle} /><Legend />
                    <Line dataKey={IND.URB} name="Urban %" stroke="#34d399" strokeWidth={2} dot={false} />
                    <Line dataKey={IND.RUR} name="Rural %" stroke="#fbbf24" strokeWidth={2} dot={false} /></LineChart>
                </Chart>) : <Notice>Urban/rural data is not available for this country.</Notice>}
            </>)
        }}
      </Async>
    </Card>
  )
}
