# Caso 2 · PYE2 — Análisis de sesgo algorítmico en COMPAS

App web (FastAPI + React) que corre el análisis real de regresión logística
sobre el dataset COMPAS (ProPublica / Broward County) y permite descargar
el notebook `.ipynb` para Google Colab — el formato de entrega que exige
la consigna. Ver [`PLAN.md`](./PLAN.md) para el diseño completo.

## Qué hace

- **Backend** (`backend/`, FastAPI + pandas + scikit-learn): reproduce las 5
  partes de la consigna sobre `compas-scores-two-years.csv` — exploración,
  verificación de condiciones, regresión logística (sin `decile_score` como
  predictor), contraste de precisión y errores por raza contra COMPAS, y
  predicción sobre perfiles propios.
  - `GET /api/analysis` — reporte completo con números reales.
  - `POST /api/predict` — probabilidad de reincidencia para un perfil custom.
  - `GET /api/notebook` — genera y descarga `Caso2_PYE2_COMPAS.ipynb`,
    ejecutando el código real server-side para que los outputs embebidos
    sean auténticos, con las respuestas a–m y las 10 preguntas de reflexión
    ética en celdas Markdown.
- **Frontend** (`frontend/`, React + Recharts + Tailwind): visualiza cada
  parte del análisis y expone el botón de descarga del notebook.

## Levantar en local

```bash
docker compose up --build
```

Abrir `http://localhost:5101`.

## Levantar en un server (deploy manual)

```bash
git clone https://github.com/TheGamer406/Caso2_PYE2_IIQ-2026.git
cd Caso2_PYE2_IIQ-2026
docker compose up -d --build
```

App disponible en `http://<ip-del-server>:5101`.

Para actualizar: `git pull && docker compose up -d --build`.
Para detener: `docker compose down`.

## Auto-deploy (CI/CD)

Cada `push` a `main` dispara `.github/workflows/deploy.yml`, que corre en un **self-hosted runner** instalado en el server y ejecuta `docker compose up -d --build`.

### Setup del runner (una sola vez, en el server)

1. En GitHub: **Settings → Actions → Runners → New self-hosted runner**, elegir Linux x64 y seguir los comandos que da GitHub (`./config.sh --url ... --token ...`). No hace falta agregar labels extra: el workflow usa `self-hosted`, y al ser un runner registrado a nivel de repo, solo atiende jobs de este repositorio.
2. Requisitos previos en el server:
   ```bash
   sudo apt install -y git docker.io docker-compose-plugin
   sudo usermod -aG docker $USER   # relogin después de esto
   ```
3. Instalar el runner como servicio para que sobreviva reinicios:
   ```bash
   sudo ./svc.sh install
   sudo ./svc.sh start
   ```
4. Verificar en GitHub → Settings → Actions → Runners que aparece "Idle".

A partir de ahí, cada push a `main` redespliega automáticamente.

## Entrega de la consigna

1. Abrir la app (local o `http://45.65.189.170:5101`) y hacer clic en
   **"Descargar Caso2_PYE2_COMPAS.ipynb"**.
2. Subir el archivo a [Google Colab](https://colab.research.google.com/) o a
   Moodle según indique el docente. Para que las celdas de código puedan
   volver a ejecutarse en Colab, subir también `compas-scores-two-years.csv`
   al entorno de Colab (el notebook ya lo referencia por ese nombre).
3. El notebook ya viene con el código ejecutado (outputs reales embebidos)
   y con las respuestas a–m y las 10 preguntas de reflexión ética
   redactadas en celdas Markdown.

## Estructura

Ver [`PLAN.md`](./PLAN.md).
