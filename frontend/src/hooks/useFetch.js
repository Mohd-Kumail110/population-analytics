import { useEffect, useState } from 'react'

/** Runs an async function when deps change. Returns {data, loading, error}. */
export function useFetch(fn, deps = []) {
  const [s, setS] = useState({ data: null, loading: true, error: null })
  useEffect(() => {
    let live = true
    setS((p) => ({ ...p, loading: true, error: null }))
    fn().then((data) => live && setS({ data, loading: false, error: null }))
      .catch((e) => live && setS({ data: null, loading: false, error: e.message }))
    return () => { live = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps)
  return s
}

/** Merge several fetch states into one: {loading, error, data:[...]}. */
export const combine = (...states) => ({
  loading: states.some((s) => s.loading), error: states.find((s) => s.error)?.error ?? null, data: states.map((s) => s.data),
})
