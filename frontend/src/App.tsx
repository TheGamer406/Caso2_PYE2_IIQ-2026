import { useEffect, useState } from 'react'

function App() {
  const [status, setStatus] = useState<string>('cargando...')

  useEffect(() => {
    fetch('/api/health')
      .then((r) => r.json())
      .then((d) => setStatus(d.status))
      .catch(() => setStatus('backend no disponible'))
  }, [])

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 flex flex-col items-center justify-center gap-4 px-4">
      <h1 className="text-3xl font-bold">Caso 2 · PYE2 — Análisis COMPAS</h1>
      <p className="text-slate-400">Estado del backend: {status}</p>
    </div>
  )
}

export default App
