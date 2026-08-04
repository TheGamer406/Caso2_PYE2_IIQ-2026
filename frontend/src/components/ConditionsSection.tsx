import type { Condiciones } from "../types";
import Section from "./Section";

function cellColor(value: number): string {
  const abs = Math.min(Math.abs(value), 1);
  const alpha = 0.15 + abs * 0.55;
  return value >= 0 ? `rgba(57, 135, 229, ${alpha})` : `rgba(230, 103, 103, ${alpha})`;
}

export default function ConditionsSection({ data }: { data: Condiciones }) {
  const vars = Object.keys(data.correlacion);

  return (
    <Section
      title="Parte 2 · Verificación de condiciones del modelo"
      subtitle="Matriz de correlación de Pearson entre variables numéricas (azul = positiva, rojo = negativa)"
    >
      <div className="overflow-x-auto">
        <table className="w-full border-collapse text-sm">
          <thead>
            <tr>
              <th className="p-2 text-left text-[var(--text-muted)]"></th>
              {vars.map((v) => (
                <th key={v} className="p-2 text-left font-medium text-[var(--text-secondary)]">
                  {v}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {vars.map((row) => (
              <tr key={row}>
                <td className="p-2 font-medium text-[var(--text-secondary)]">{row}</td>
                {vars.map((col) => {
                  const value = data.correlacion[row][col];
                  return (
                    <td
                      key={col}
                      className="p-2 text-center tabular-nums"
                      style={{ backgroundColor: row === col ? "transparent" : cellColor(value) }}
                    >
                      {value.toFixed(2)}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="mt-3 text-xs text-[var(--text-muted)]">
        Ningún par supera ±0.85: no hay evidencia de multicolinealidad severa. La correlación más
        alta con <code>decile_score</code> es <code>priors_count</code> (0.435).
      </p>
    </Section>
  );
}
