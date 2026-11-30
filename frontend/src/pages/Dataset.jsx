import { Database, CalendarRange, MapPinned, Rows3 } from 'lucide-react'
import { useApp } from '../hooks/useApp'
import Card from '../components/ui/Card'
import { Notice } from '../components/ui/Async'
import KPICard from '../components/ui/KPICard'
import DataTable from '../components/ui/DataTable'
import { ExportButton } from '../components/ui/Controls'
import { compact } from '../utils/format'
import { downloadCsv } from '../utils/export'

export default function Dataset() {
  const { datasets, indicators, countries, years, hasData } = useApp()
  const rows = datasets.map((d) => ({ ...d, period: `${d.year_min}–${d.year_max}`, skipped: d.rows_skipped_missing + d.rows_skipped_invalid + d.rows_skipped_duplicate, imported: d.imported_at.slice(0, 10) }))
  return (
    <>
      {!hasData && <Notice>No data imported yet. Run <code>python scripts/fetch_worldbank.py</code> and <code>python -m app.cli import-all</code> in the backend folder, then reload this page.</Notice>}
      <Card title="Database summary" subtitle="Everything below is read from the backend database; nothing is synthetic.">
        <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
          <KPICard icon={Database} label="Datasets imported" value={datasets.length} />
          <KPICard icon={MapPinned} label="Countries" value={countries.length} />
          <KPICard icon={CalendarRange} label="Population year range" value={hasData ? `${years[0]}–${years.at(-1)}` : '—'} />
          <KPICard icon={Rows3} label="Records stored" value={compact(datasets.reduce((s, d) => s + d.rows_imported, 0))} />
        </div>
      </Card>
      <Card title="Imported datasets" subtitle="Source, coverage and import quality per file"
        actions={<ExportButton label="Export list" onClick={() => downloadCsv('datasets.csv', rows.map(({ indicators: i, ...r }) => ({ ...r, indicators: i.join(' ') })))} />}>
        <DataTable columns={[
          { key: 'name', label: 'Dataset' }, { key: 'publisher', label: 'Publisher' }, { key: 'file_name', label: 'File' }, { key: 'period', label: 'Years' },
          { key: 'countries', label: 'Countries' }, { key: 'rows_imported', label: 'Records' }, { key: 'skipped', label: 'Rows skipped' }, { key: 'imported', label: 'Imported' },
          { key: 'url', label: 'Source URL', render: (u) => (u ? <a className="text-accent-soft underline" href={u} target="_blank" rel="noreferrer">link</a> : '—') }]} rows={rows} />
      </Card>
      <Card title="Indicator coverage" subtitle="What is actually available (latest import wins when sources overlap)">
        <DataTable columns={[
          { key: 'code', label: 'Indicator' }, { key: 'name', label: 'Description' }, { key: 'unit', label: 'Unit' }, { key: 'records', label: 'Records' },
          { key: 'countries', label: 'Countries' }, { key: 'year_min', label: 'From', render: (v) => v ?? '—' }, { key: 'year_max', label: 'To', render: (v) => v ?? '—' }]} rows={indicators} />
      </Card>
    </>
  )
}
