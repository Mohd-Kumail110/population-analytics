// NOTE (Part 2): no longer imported. The app reads real data from the FastAPI backend; kept only for reference.
// ⚠ MOCK DATA — synthetic and deterministic. NOT real statistics and NOT real countries.
// Part 2 replaces this file with real World Bank / UN WPP data served by FastAPI.
export const YEARS = Array.from({ length: 24 }, (_, i) => 2000 + i)

const BASE = [
  { id: 'R1', name: 'Region Alpha',   lat: 52, lng: 10,  pop: 42e6,  g: 0.004, area: 310000 },
  { id: 'R2', name: 'Region Bravo',   lat: 24, lng: 78,  pop: 310e6, g: 0.015, area: 2900000 },
  { id: 'R3', name: 'Region Charlie', lat: 5,  lng: 20,  pop: 85e6,  g: 0.028, area: 1500000 },
  { id: 'R4', name: 'Region Delta',   lat: 38, lng: -97, pop: 120e6, g: 0.009, area: 5200000 },
  { id: 'R5', name: 'Region Echo',    lat: -14, lng: -52, pop: 95e6, g: 0.011, area: 4800000 },
  { id: 'R6', name: 'Region Foxtrot', lat: 35, lng: 105, pop: 400e6, g: 0.006, area: 6100000 },
  { id: 'R7', name: 'Region Golf',    lat: -25, lng: 134, pop: 12e6, g: 0.012, area: 2400000 },
  { id: 'R8', name: 'Region Hotel',   lat: 60, lng: 90,  pop: 70e6,  g: 0.0, area: 8000000 },
]

export const regions = BASE.map(({ id, name, lat, lng, area }) => ({ id, name, lat, lng, area }))

export const series = Object.fromEntries(BASE.map((r, i) => {
  let pop = r.pop, prev = null
  const rows = YEARS.map((year) => {
    if (prev !== null) pop *= 1 + r.g + Math.sin(year * (i + 2) * 0.7) * 0.002
    const t = year - 2000
    const a65 = Math.min(0.3, 0.06 + 0.0025 * t + i * 0.004)
    const a014 = Math.max(0.12, 0.32 - 0.003 * t - i * 0.006)
    const row = {
      year, population: Math.round(pop),
      growth: prev === null ? null : +(((pop / prev) - 1) * 100).toFixed(3),
      density: +(pop / r.area).toFixed(2),
      urban: +Math.min(90, 40 + i * 4 + t * 0.6).toFixed(1),
      age014: +(a014 * 100).toFixed(1), age65: +(a65 * 100).toFixed(1),
    }
    row.age1564 = +(100 - row.age014 - row.age65).toFixed(1)
    prev = pop
    return row
  })
  return [r.id, rows]
}))

// Planned real sources (Part 2). Codes are real World Bank indicator IDs; status shows what is loaded.
export const plannedSources = [
  { source: 'World Bank Open Data', indicator: 'SP.POP.TOTL', name: 'Population, total', unit: 'people', status: 'Planned (Part 2)' },
  { source: 'World Bank Open Data', indicator: 'SP.POP.GROW', name: 'Population growth', unit: 'annual %', status: 'Planned (Part 2)' },
  { source: 'World Bank Open Data', indicator: 'EN.POP.DNST', name: 'Population density', unit: 'people per sq. km', status: 'Planned (Part 2)' },
  { source: 'World Bank Open Data', indicator: 'SP.URB.TOTL.IN.ZS', name: 'Urban population', unit: '% of total', status: 'Planned (Part 2)' },
  { source: 'World Bank Open Data', indicator: 'SP.POP.0014.TO.ZS', name: 'Population ages 0-14', unit: '% of total', status: 'Planned (Part 2)' },
  { source: 'World Bank Open Data', indicator: 'SP.POP.65UP.TO.ZS', name: 'Population ages 65+', unit: '% of total', status: 'Planned (Part 2)' },
  { source: 'UN World Population Prospects', indicator: 'Projections', name: 'Projected population', unit: 'people', status: 'Planned (Part 2/3)' },
]
