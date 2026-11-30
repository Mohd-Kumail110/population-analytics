import { useEffect, useState } from 'react'
import { AppProvider } from './hooks/useApp'
import Layout from './components/layout/Layout'
import { pages } from './pages'

const current = () => location.hash.slice(1) || 'overview'

/** Minimal hash router — avoids an extra dependency; each module is a URL like #trends. */
export default function App() {
  const [route, setRoute] = useState(current())
  useEffect(() => {
    const h = () => setRoute(current())
    window.addEventListener('hashchange', h)
    return () => window.removeEventListener('hashchange', h)
  }, [])
  const Page = (pages[route] || pages.overview).component
  return <AppProvider><Layout route={route}><Page /></Layout></AppProvider>
}
