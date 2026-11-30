import { useState } from 'react'
import { Globe2, TrendingUp, Layers, MapPin } from 'lucide-react'
import { Area, AreaChart, Bar, BarChart, CartesianGrid, Tooltip, XAxis, YAxis } from 'recharts'
import { useApp } from '../hooks/useApp'
import { combine, useFetch } from '../hooks/useFetch'
import { getCompare, getPopulation, IND } from '../services/api'
import Async from '../components/ui/Async'
import Card from '../components/ui/Card'
import KPICard from '../components/ui/KPICard'
import { Select } from '../components/ui/Controls'
import { Chart, axisProps, gridColor, tooltipStyle } from '../components/charts/ChartKit'
import PopMap from '../components/maps/PopMap'
import { compact, median, num } from '../utils/format'

const METRICS = { population: ['Population', IND.POP], density: ['Density (per km²)', IND.DENS], growth: ['Growth rate (%)', IND.GROW] }

export default function Overview() {
  const { year } = useApp()
  const [metric, setMetric] = useState('population')
  const cmp = useFetch(() => getCompare({ year, indicators: [IND.POP, IND.GROW, IND.DENS] }), [year])
  const tot = useFetch(() => getPopulation({ aggregate: 'sum' }), [])
  return (
    <Async state={combine(cmp, tot)} isEmpty={([c]) => !c?.rows.length} empty={`No data for ${year}. Choose another year.`}>
      {([c, t]) => {
        const rows = c.rows.map((r) => ({ iso3: r.iso3, name: r.name, population: r.values[IND.POP], growth: r.values[IND.GROW], density: r.values[IND.DENS] }))
        const withPop = rows.filter((r) => r.population != null)
        const total = withPop.reduce((s, r) => s + r.population, 0)
        const cur = t.rows.find((r) => r.year === year), prev = t.rows.find((r) => r.year === year - 1)
        const growth = cur && prev && cur.countries === prev.countries ? ((cur.value / prev.value) - 1) * 100 : null
        const dens = median(rows.map((r) => r.density).filter((v) => v != null))
        const fastest = rows.filter((r) => r.growth != null && r.population >= 1e6).sort((a, b) => b.growth - a.growth)[0]
        const top = [...withPop].sort((a, b) => b.population - a.population).slice(0, 10)
        const mapRows = rows.map((r) => ({ iso3: r.iso3, name: r.name, value: r[metric] }))
        return (
          <>
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
              <KPICard icon={Globe2} label={`Total population (${year})`} value={compact(total)} hint={`Sum over ${withPop.length} countries with data`} />
              <KPICard icon={TrendingUp} label="Annual growth of total" value={growth == null ? '—' : `${num(growth)}%`} hint={growth == null ? 'Country coverage differs between years' : `vs ${year - 1}, same countries`} />
              <KPICard icon={Layers} label="Median country density" value={dens == null ? '—' : `${num(dens)} /km²`} hint="World Bank land-area density" />
              <KPICard icon={MapPin} label="Fastest growing" value={fastest?.name ?? '—'} hint={fastest ? `${num(fastest.growth)}% in ${year} (pop. ≥ 1M)` : 'No growth data'} />
            </div>
            <div className="grid gap-4 xl:grid-cols-5">
              <Card className="xl:col-span-3" title="Geographic distribution" subtitle={`${METRICS[metric][0]}, ${year}`}
                actions={<Select value={metric} onChange={setMetric} options={Object.entries(METRICS).map(([value, [label]]) => ({ value, label }))} />}>
                <PopMap rows={mapRows} metric={metric} label={METRICS[metric][0]} year={year} />
              </Card>
              <Card className="xl:col-span-2" title="Ten most populous countries" subtitle={`Year ${year}`}>
                <Chart height={380}>
                  <BarChart data={top} layout="vertical" margin={{ left: 20 }}>
                    <CartesianGrid stroke={gridColor} horizontal={false} />
                    <XAxis type="number" tickFormatter={compact} {...axisProps} />
                    <YAxis type="category" dataKey="name" width={95} {...axisProps} />
                    <Tooltip {...tooltipStyle} formatter={(v) => compact(v)} cursor={{ fill: '#162a5255' }} />
                    <Bar dataKey="population" fill="#3b82f6" radius={[0, 4, 4, 0]} />
                  </BarChart>
                </Chart>
              </Card>
            </div>
            <Card title="Combined population over time" subtitle="Sum of countries with data in each year; country coverage can vary by year">
              <Chart>
                <AreaChart data={t.rows}>
                  <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3b82f6" stopOpacity={0.5} /><stop offset="1" stopColor="#3b82f6" stopOpacity={0} /></linearGradient></defs>
                  <CartesianGrid stroke={gridColor} />
                  <XAxis dataKey="year" {...axisProps} /><YAxis tickFormatter={compact} {...axisProps} />
                  <Tooltip {...tooltipStyle} formatter={(v, n, p) => [`${compact(v)} (${p.payload.countries} countries)`, 'Population']} />
                  <Area dataKey="value" stroke="#60a5fa" fill="url(#g)" />
                </AreaChart>
              </Chart>
            </Card>
          </>
        )
      }}
    </Async>
  )
}
