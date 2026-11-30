import { ResponsiveContainer } from 'recharts'

export const axisProps = { stroke: '#64748b', tick: { fontSize: 11 } }
export const gridColor = '#162a52'
export const tooltipStyle = { contentStyle: { background: '#0a1428', border: '1px solid #162a52', borderRadius: 8, fontSize: 12 }, labelStyle: { color: '#e2e8f0' } }

export const Chart = ({ height = 300, children }) => (
  <div style={{ width: '100%', height }}><ResponsiveContainer>{children}</ResponsiveContainer></div>
)
