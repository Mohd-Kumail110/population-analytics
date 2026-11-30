# Population Analytics frontend (reads the FastAPI backend since Part 2)

React + Vite + Tailwind + Recharts + React Leaflet. Data comes from the backend API; `src/data/mock/mockData.js` is no longer used.

## Run
Requires Node.js 18+.
```
cd frontend
npm install
npm run dev      # open http://localhost:5173
npm run build    # production build check
```
The map loads CARTO/OpenStreetMap tiles, so it needs an internet connection.

## Structure
- `src/pages/` six modules; `src/components/` layout, charts, maps, ui
- `src/services/api.js` the only data-access file. Part 2 swaps mock reads for `fetch('/api/...')`
- `src/hooks/useApp.jsx` global data + year filter
- `src/utils/` formatting and CSV export
