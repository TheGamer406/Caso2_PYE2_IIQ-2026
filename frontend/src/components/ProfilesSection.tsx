import { useState } from "react";
import { predictPerfil } from "../api";
import type { PerfilEjemplo, PerfilInput, PrediccionResultado } from "../types";
import Section from "./Section";

function ProbabilityBar({ pct }: { pct: number }) {
  const color = pct >= 50 ? "var(--series-8)" : "var(--series-1)";
  return (
    <div className="mt-1 h-2 w-full rounded-full bg-white/10">
      <div className="h-2 rounded-full" style={{ width: `${pct}%`, backgroundColor: color }} />
    </div>
  );
}

const DEFAULT_PERFIL: PerfilInput = {
  age: 25,
  priors_count: 1,
  juv_fel_count: 0,
  juv_misd_count: 0,
  sex_num: 1,
  cargo_grave: 0,
};

export default function ProfilesSection({ ejemplos }: { ejemplos: Record<string, PerfilEjemplo> }) {
  const [perfil, setPerfil] = useState<PerfilInput>(DEFAULT_PERFIL);
  const [resultado, setResultado] = useState<PrediccionResultado | null>(null);
  const [cargando, setCargando] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const actualizar = (campo: keyof PerfilInput, valor: number) => {
    setPerfil((p) => ({ ...p, [campo]: valor }));
  };

  const probar = async () => {
    setCargando(true);
    setError(null);
    try {
      const r = await predictPerfil(perfil);
      setResultado(r);
    } catch {
      setError("No se pudo calcular la predicción. Intentá de nuevo.");
    } finally {
      setCargando(false);
    }
  };

  return (
    <Section
      title="Parte 5 · Prueba con perfiles propios"
      subtitle="El modelo nunca vio a estas personas; solo calcula probabilidades sobre sus datos crudos"
    >
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        {Object.entries(ejemplos).map(([nombre, p]) => (
          <div key={nombre} className="rounded-md border border-white/10 bg-[var(--surface-2)] p-4">
            <div className="text-sm font-medium text-white">{nombre}</div>
            <div className="mt-2 text-2xl font-semibold tabular-nums">
              {(p.probabilidad_reincidencia * 100).toFixed(1)}%
            </div>
            <ProbabilityBar pct={p.probabilidad_reincidencia * 100} />
            <div className="mt-2 text-xs text-[var(--text-muted)]">
              {p.prediccion === "reincide" ? "Predicción: SÍ reincide" : "Predicción: NO reincide"}
            </div>
          </div>
        ))}
      </div>

      <div className="mt-8 rounded-md border border-white/10 bg-[var(--surface-2)] p-4">
        <h3 className="text-sm font-medium text-white">Probá tu propio perfil</h3>
        <div className="mt-3 grid grid-cols-2 gap-3 sm:grid-cols-3">
          <label className="text-xs text-[var(--text-secondary)]">
            Edad
            <input
              type="number"
              min={18}
              max={96}
              value={perfil.age}
              onChange={(e) => actualizar("age", Number(e.target.value))}
              className="mt-1 w-full rounded border border-white/10 bg-[var(--surface-1)] px-2 py-1 text-white"
            />
          </label>
          <label className="text-xs text-[var(--text-secondary)]">
            Delitos previos
            <input
              type="number"
              min={0}
              value={perfil.priors_count}
              onChange={(e) => actualizar("priors_count", Number(e.target.value))}
              className="mt-1 w-full rounded border border-white/10 bg-[var(--surface-1)] px-2 py-1 text-white"
            />
          </label>
          <label className="text-xs text-[var(--text-secondary)]">
            Delitos graves (menor)
            <input
              type="number"
              min={0}
              value={perfil.juv_fel_count}
              onChange={(e) => actualizar("juv_fel_count", Number(e.target.value))}
              className="mt-1 w-full rounded border border-white/10 bg-[var(--surface-1)] px-2 py-1 text-white"
            />
          </label>
          <label className="text-xs text-[var(--text-secondary)]">
            Delitos menores (menor)
            <input
              type="number"
              min={0}
              value={perfil.juv_misd_count}
              onChange={(e) => actualizar("juv_misd_count", Number(e.target.value))}
              className="mt-1 w-full rounded border border-white/10 bg-[var(--surface-1)] px-2 py-1 text-white"
            />
          </label>
          <label className="text-xs text-[var(--text-secondary)]">
            Sexo
            <select
              value={perfil.sex_num}
              onChange={(e) => actualizar("sex_num", Number(e.target.value) as 0 | 1)}
              className="mt-1 w-full rounded border border-white/10 bg-[var(--surface-1)] px-2 py-1 text-white"
            >
              <option value={1}>Hombre</option>
              <option value={0}>Mujer</option>
            </select>
          </label>
          <label className="text-xs text-[var(--text-secondary)]">
            Gravedad del cargo
            <select
              value={perfil.cargo_grave}
              onChange={(e) => actualizar("cargo_grave", Number(e.target.value) as 0 | 1)}
              className="mt-1 w-full rounded border border-white/10 bg-[var(--surface-1)] px-2 py-1 text-white"
            >
              <option value={1}>Felonía (grave)</option>
              <option value={0}>Misdemeanor (menor)</option>
            </select>
          </label>
        </div>

        <button
          onClick={probar}
          disabled={cargando}
          className="mt-4 rounded-md bg-[var(--series-1)] px-4 py-2 text-sm font-medium text-white hover:opacity-90 disabled:opacity-50"
        >
          {cargando ? "Calculando..." : "Calcular probabilidad"}
        </button>

        {error && <p className="mt-2 text-sm text-[var(--critical)]">{error}</p>}

        {resultado && (
          <div className="mt-4 rounded-md border border-white/10 bg-[var(--surface-1)] p-3">
            <div className="text-2xl font-semibold tabular-nums">
              {(resultado.probabilidad_reincidencia * 100).toFixed(1)}%
            </div>
            <ProbabilityBar pct={resultado.probabilidad_reincidencia * 100} />
            <div className="mt-2 text-xs text-[var(--text-muted)]">
              {resultado.prediccion === "reincide" ? "Predicción: SÍ reincide" : "Predicción: NO reincide"}
            </div>
          </div>
        )}
      </div>
    </Section>
  );
}
