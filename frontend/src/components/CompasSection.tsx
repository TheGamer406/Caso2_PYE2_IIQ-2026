import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import type { ContrasteCompas } from "../types";
import Section from "./Section";
import StatTile from "./StatTile";

const RAZAS = ["African-American", "Caucasian"];

export default function CompasSection({ data }: { data: ContrasteCompas }) {
  const precisionData = [
    { nombre: "COMPAS", precision: data.precision_compas * 100 },
    { nombre: "Nuestro modelo", precision: data.precision_modelo * 100 },
  ];

  const fpData = RAZAS.map((raza) => ({
    raza: raza === "African-American" ? "Afroamericanos" : "Caucásicos",
    COMPAS: data.errores_compas_por_raza[raza]?.pct_falsos_positivos ?? 0,
    "Nuestro modelo": data.errores_modelo_por_raza[raza]?.pct_falsos_positivos ?? 0,
  }));

  const fnData = RAZAS.map((raza) => ({
    raza: raza === "African-American" ? "Afroamericanos" : "Caucásicos",
    COMPAS: data.errores_compas_por_raza[raza]?.pct_falsos_negativos ?? 0,
    "Nuestro modelo": data.errores_modelo_por_raza[raza]?.pct_falsos_negativos ?? 0,
  }));

  const tooltipStyle = {
    contentStyle: { background: "var(--surface-2)", border: "1px solid var(--border)", color: "var(--text-primary)" },
  };

  return (
    <Section
      title="Parte 4 · Contraste con COMPAS"
      subtitle="¿Nuestro modelo es más preciso? ¿Comete los mismos errores por raza?"
    >
      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <StatTile label="Precisión COMPAS" value={`${(data.precision_compas * 100).toFixed(1)}%`} />
        <StatTile label="Precisión nuestro modelo" value={`${(data.precision_modelo * 100).toFixed(1)}%`} accent="var(--series-1)" />
        <StatTile
          label="Diferencia"
          value={`${data.diferencia_pp >= 0 ? "+" : ""}${data.diferencia_pp.toFixed(1)} pp`}
          accent={data.diferencia_pp >= 0 ? "var(--good)" : "var(--critical)"}
        />
      </div>

      <div className="mt-6 h-40 w-full">
        <ResponsiveContainer>
          <BarChart data={precisionData} layout="vertical" margin={{ left: 16 }}>
            <CartesianGrid horizontal={false} stroke="var(--gridline)" />
            <XAxis type="number" domain={[0, 100]} stroke="var(--text-muted)" tick={{ fill: "var(--text-muted)" }} />
            <YAxis type="category" dataKey="nombre" stroke="var(--text-muted)" tick={{ fill: "var(--text-secondary)" }} width={110} />
            <Tooltip {...tooltipStyle} formatter={(value: number) => [`${value.toFixed(1)}%`, "precisión"]} />
            <Bar dataKey="precision" fill="var(--series-1)" radius={[0, 4, 4, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <p className="mt-6 text-sm text-[var(--text-secondary)]">Falsos positivos por raza (% del grupo):</p>
      <div className="mt-2 h-56 w-full">
        <ResponsiveContainer>
          <BarChart data={fpData}>
            <CartesianGrid vertical={false} stroke="var(--gridline)" />
            <XAxis dataKey="raza" stroke="var(--text-muted)" tick={{ fill: "var(--text-secondary)" }} />
            <YAxis stroke="var(--text-muted)" tick={{ fill: "var(--text-muted)" }} unit="%" />
            <Tooltip {...tooltipStyle} />
            <Legend wrapperStyle={{ color: "var(--text-secondary)", fontSize: 12 }} />
            <Bar dataKey="COMPAS" fill="var(--series-8)" radius={[4, 4, 0, 0]} />
            <Bar dataKey="Nuestro modelo" fill="var(--series-1)" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <p className="mt-6 text-sm text-[var(--text-secondary)]">Falsos negativos por raza (% del grupo):</p>
      <div className="mt-2 h-56 w-full">
        <ResponsiveContainer>
          <BarChart data={fnData}>
            <CartesianGrid vertical={false} stroke="var(--gridline)" />
            <XAxis dataKey="raza" stroke="var(--text-muted)" tick={{ fill: "var(--text-secondary)" }} />
            <YAxis stroke="var(--text-muted)" tick={{ fill: "var(--text-muted)" }} unit="%" />
            <Tooltip {...tooltipStyle} />
            <Legend wrapperStyle={{ color: "var(--text-secondary)", fontSize: 12 }} />
            <Bar dataKey="COMPAS" fill="var(--series-8)" radius={[4, 4, 0, 0]} />
            <Bar dataKey="Nuestro modelo" fill="var(--series-1)" radius={[4, 4, 0, 0]} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Section>
  );
}
