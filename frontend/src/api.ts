import type { AnalysisReport, PerfilInput, PrediccionResultado } from "./types";

export async function fetchAnalysis(): Promise<AnalysisReport> {
  const res = await fetch("/api/analysis");
  if (!res.ok) throw new Error(`GET /api/analysis -> ${res.status}`);
  return res.json();
}

export async function predictPerfil(perfil: PerfilInput): Promise<PrediccionResultado> {
  const res = await fetch("/api/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(perfil),
  });
  if (!res.ok) throw new Error(`POST /api/predict -> ${res.status}`);
  return res.json();
}

export async function downloadNotebook(): Promise<void> {
  const res = await fetch("/api/notebook");
  if (!res.ok) throw new Error(`GET /api/notebook -> ${res.status}`);
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "Caso2_PYE2_COMPAS.ipynb";
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
