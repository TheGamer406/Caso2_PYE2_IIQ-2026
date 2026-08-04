import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { Modelo } from "../types";
import Section from "./Section";
import StatTile from "./StatTile";

const NOMBRES: Record<string, string> = {
  age: "Edad",
  priors_count: "Delitos previos",
  juv_fel_count: "Delitos graves (menor)",
  juv_misd_count: "Delitos menores (menor)",
  sex_num: "Sexo (hombre=1)",
  cargo_grave: "Cargo grave (felonía)",
};

export default function ModelSection({ data }: { data: Modelo }) {
  const coefData = Object.entries(data.coeficientes)
    .map(([key, value]) => ({ nombre: NOMBRES[key] ?? key, coef: value }))
    .sort((a, b) => b.coef - a.coef);

  const m = data.matriz_confusion;
  const cells = [
    { label: "Verdaderos negativos", value: m.verdaderos_negativos, tone: "good" },
    { label: "Falsos positivos", value: m.falsos_positivos, tone: "bad" },
    { label: "Falsos negativos", value: m.falsos_negativos, tone: "bad" },
    { label: "Verdaderos positivos", value: m.verdaderos_positivos, tone: "good" },
  ];

  return (
    <Section
      title="Parte 3 · Regresión logística (sin decile_score)"
      subtitle={`Entrenado con ${data.filas_entrenamiento.toLocaleString("es-CR")} filas, probado con ${data.filas_prueba.toLocaleString("es-CR")}`}
    >
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <StatTile label="Precisión" value={`${(data.precision * 100).toFixed(1)}%`} accent="var(--series-1)" />
        <StatTile label="Falsos positivos" value={String(m.falsos_positivos)} accent="var(--series-8)" />
        <StatTile label="Falsos negativos" value={String(m.falsos_negativos)} accent="var(--series-8)" />
        <StatTile label="Intercepto" value={data.intercepto.toFixed(3)} />
      </div>

      <p className="mt-5 text-sm text-[var(--text-secondary)]">Matriz de confusión (set de prueba):</p>
      <div className="mt-2 grid grid-cols-2 gap-2 text-center text-sm">
        {cells.map((c) => (
          <div
            key={c.label}
            className="rounded-md border border-white/10 px-3 py-4"
            style={{ backgroundColor: c.tone === "good" ? "rgba(12,163,12,0.12)" : "rgba(230,103,103,0.12)" }}
          >
            <div className="text-2xl font-semibold tabular-nums">{c.value}</div>
            <div className="mt-1 text-xs text-[var(--text-muted)]">{c.label}</div>
          </div>
        ))}
      </div>

      <p className="mt-6 text-sm text-[var(--text-secondary)]">
        Coeficientes del modelo (positivo = aumenta riesgo, negativo = lo disminuye):
      </p>
      <div className="mt-2 h-64 w-full">
        <ResponsiveContainer>
          <BarChart data={coefData} layout="vertical" margin={{ left: 24 }}>
            <CartesianGrid horizontal={false} stroke="var(--gridline)" />
            <XAxis type="number" stroke="var(--text-muted)" tick={{ fill: "var(--text-muted)" }} />
            <YAxis type="category" dataKey="nombre" stroke="var(--text-muted)" tick={{ fill: "var(--text-secondary)" }} width={150} />
            <Tooltip
              contentStyle={{ background: "var(--surface-2)", border: "1px solid var(--border)", color: "var(--text-primary)" }}
              formatter={(value: number) => [value.toFixed(4), "coeficiente"]}
            />
            <Bar dataKey="coef" radius={[0, 4, 4, 0]}>
              {coefData.map((entry) => (
                <Cell key={entry.nombre} fill={entry.coef >= 0 ? "var(--diverging-pos)" : "var(--diverging-neg)"} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Section>
  );
}
