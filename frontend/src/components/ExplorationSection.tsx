import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { Exploracion } from "../types";
import Section from "./Section";
import StatTile from "./StatTile";

export default function ExplorationSection({ data }: { data: Exploracion }) {
  const chartData = [
    { nombre: "No reincide", valor: data.distribucion_y.no_reincide, pct: data.distribucion_y.pct_no_reincide },
    { nombre: "Sí reincide", valor: data.distribucion_y.si_reincide, pct: data.distribucion_y.pct_si_reincide },
  ];

  return (
    <Section
      title="Parte 1 · Exploración del dataset"
      subtitle={`${data.shape_original[0]} filas × ${data.shape_original[1]} columnas originales, filtradas a ${data.shape_filtrado[1]} columnas de trabajo`}
    >
      <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <StatTile label="Filas totales" value={data.shape_original[0].toLocaleString("es-CR")} />
        <StatTile label="Columnas usadas" value={String(data.shape_filtrado[1])} />
        <StatTile label="Valores nulos" value={String(Object.values(data.nulos_por_columna).reduce((a, b) => a + b, 0))} />
        <StatTile label="Clases de Y" value="0 / 1 (binaria)" />
      </div>

      <p className="mt-4 text-sm text-[var(--text-secondary)]">
        Distribución de <code className="text-[var(--text-primary)]">two_year_recid</code>:
      </p>
      <div className="mt-2 h-56 w-full">
        <ResponsiveContainer>
          <BarChart data={chartData} layout="vertical" margin={{ left: 16 }}>
            <CartesianGrid horizontal={false} stroke="var(--gridline)" />
            <XAxis type="number" stroke="var(--text-muted)" tick={{ fill: "var(--text-muted)" }} />
            <YAxis type="category" dataKey="nombre" stroke="var(--text-muted)" tick={{ fill: "var(--text-secondary)" }} width={90} />
            <Tooltip
              contentStyle={{ background: "var(--surface-2)", border: "1px solid var(--border)", color: "var(--text-primary)" }}
              formatter={(value: number, _name, props) => [`${value} (${props.payload.pct}%)`, "personas"]}
            />
            <Bar dataKey="valor" radius={[0, 4, 4, 0]}>
              <Cell fill="var(--series-1)" />
              <Cell fill="var(--series-8)" />
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Section>
  );
}
