import { useState } from "react";
import { downloadNotebook } from "../api";

export default function DownloadNotebookButton() {
  const [descargando, setDescargando] = useState(false);
  const [error, setError] = useState(false);

  const onClick = async () => {
    setDescargando(true);
    setError(false);
    try {
      await downloadNotebook();
    } catch {
      setError(true);
    } finally {
      setDescargando(false);
    }
  };

  return (
    <div className="flex flex-col items-center gap-2 rounded-lg border border-white/10 bg-[var(--surface-1)] p-6 text-center">
      <h2 className="text-lg font-semibold text-white">Notebook para Google Colab</h2>
      <p className="max-w-md text-sm text-[var(--text-secondary)]">
        Descargá el archivo <code>.ipynb</code> con todo el código de este análisis ya ejecutado,
        más las respuestas de interpretación y reflexión ética, listo para subir a Google Colab.
      </p>
      <button
        onClick={onClick}
        disabled={descargando}
        className="mt-2 rounded-md bg-[var(--series-2)] px-6 py-2.5 text-sm font-semibold text-white hover:opacity-90 disabled:opacity-50"
      >
        {descargando ? "Generando..." : "Descargar Caso2_PYE2_COMPAS.ipynb"}
      </button>
      {error && <p className="text-sm text-[var(--critical)]">No se pudo generar el notebook. Intentá de nuevo.</p>}
    </div>
  );
}
