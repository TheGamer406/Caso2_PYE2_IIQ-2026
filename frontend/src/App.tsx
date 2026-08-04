import { useEffect, useState } from "react";
import { fetchAnalysis } from "./api";
import CompasSection from "./components/CompasSection";
import ConditionsSection from "./components/ConditionsSection";
import DownloadNotebookButton from "./components/DownloadNotebookButton";
import ExplorationSection from "./components/ExplorationSection";
import ModelSection from "./components/ModelSection";
import ProfilesSection from "./components/ProfilesSection";
import type { AnalysisReport } from "./types";

function App() {
  const [data, setData] = useState<AnalysisReport | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchAnalysis()
      .then(setData)
      .catch(() => setError("No se pudo cargar el análisis desde el backend."));
  }, []);

  return (
    <div className="min-h-screen bg-[var(--surface-2)] pb-16 text-white">
      <header className="border-b border-white/10 px-6 py-8 text-center">
        <h1 className="text-3xl font-bold">Caso 2 · PYE2 — Análisis de sesgo algorítmico en COMPAS</h1>
        <p className="mt-2 text-sm text-[var(--text-secondary)]">
          Regresión logística sobre el dataset real de COMPAS (ProPublica / Broward County)
        </p>
      </header>

      <main className="mx-auto mt-8 flex max-w-4xl flex-col gap-6 px-4">
        <DownloadNotebookButton />

        {error && <p className="text-center text-[var(--critical)]">{error}</p>}
        {!data && !error && <p className="text-center text-[var(--text-muted)]">Cargando análisis...</p>}

        {data && (
          <>
            <ExplorationSection data={data.exploracion} />
            <ConditionsSection data={data.condiciones} />
            <ModelSection data={data.modelo} />
            <CompasSection data={data.contraste_compas} />
            <ProfilesSection ejemplos={data.perfiles_ejemplo} />
          </>
        )}
      </main>
    </div>
  );
}

export default App;
