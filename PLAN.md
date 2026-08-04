# Plan del Proyecto — Estudio de Caso 2 (COMPAS)

**Curso:** FUN-07 Probabilidad y Estadística 2 · C2-2026
**Tema:** Regresión logística sobre el dataset COMPAS (sesgo algorítmico)
**Formato exigido por la consigna:** Notebook de Google Colab (`.ipynb`) con código ejecutado + respuestas en celdas Markdown.

---

## 1. Idea general

Se replica el **estilo del Caso 1** (app web con `backend/` FastAPI + `frontend/` React/Vite + `docker-compose`), pero adaptada al Caso 2:

- La **app web** corre el análisis completo de COMPAS (las 5 partes) y lo muestra con gráficos.
- Desde la misma web hay un botón **"Descargar notebook para Google Colab"** que genera el archivo **`.ipynb`** con todo el código + respuestas en Markdown.
- **El artefacto que se califica es el `.ipynb`.** La web es la herramienta para generarlo/visualizarlo y para tu portafolio (estilo Caso 1).

> Nota de honestidad académica: el notebook incluye una celda indicando que se usó IA para verificar el código (lo pide la consigna, punto 2 de instrucciones).

---

## 2. Arquitectura

Mismo stack del Caso 1:

| Capa | Tecnología |
|------|-----------|
| Backend | FastAPI (Python 3.12) + uvicorn + **pandas + scikit-learn** + numpy + **nbformat** (genera el `.ipynb`) |
| Frontend | React 18 + TypeScript + Vite + Tailwind + **Recharts** (gráficos) |
| Orquestación | docker-compose |

### Flujo de datos

```
Navegador ──HTTP──> [frontend :5101] ──/api/*──> [backend :8000 interno] ──> pandas/sklearn + CSV
```

### Endpoints del backend

| Método | Ruta | Qué hace |
|--------|------|----------|
| GET | `/api/health` | Estado del servicio (para healthcheck de docker) |
| GET | `/api/analysis` | Corre las 5 partes y devuelve JSON: exploración, condiciones/correlaciones, modelo (accuracy, matriz de confusión, coeficientes), contraste con COMPAS (accuracy + errores por raza), perfiles ejemplo |
| POST | `/api/predict` | Recibe un perfil `[age, priors_count, juv_fel_count, juv_misd_count, sex_num, cargo_grave]` y devuelve la probabilidad de reincidencia |
| GET | `/api/notebook` | Genera y descarga `Caso2_PYE2_COMPAS.ipynb` (código + respuestas Markdown) |

El análisis se calcula **una vez al arrancar** (cache en memoria) para respuesta rápida.

---

## 3. Despliegue con Docker — un solo puerto (5101)

Pensado para: **clonar el repo en tu server y levantarlo sin configurar nada, expuesto en el puerto 5101.**

- El **frontend** se construye estático (build de Vite) y se sirve con **nginx**, que es el único servicio expuesto: **`5101:80`**.
- nginx hace **proxy de `/api` → `backend:8000`** (mismo origen, sin CORS ni puertos extra).
- El **backend NO se expone** al exterior: solo vive en la red interna de docker. Más seguro en el server.
- El **CSV va dentro de la imagen** del backend (`backend/data/compas-scores-two-years.csv`, copiado en el build) → no hay que montar volúmenes.

### Pasos en el server (documentados en el README)

```bash
git clone <repo>
cd proyecto
docker compose up -d --build      # levanta todo
# App disponible en http://<ip-del-server>:5101
```

Para actualizar: `git pull && docker compose up -d --build`.
Para detener: `docker compose down`.

> En tu PC es idéntico: `docker compose up --build` y abrís `http://localhost:5101`.

### `docker-compose.yml` (diseño)

```yaml
services:
  backend:
    build: ./backend
    restart: unless-stopped
    healthcheck: [curl /api/health]
    # sin "ports": solo accesible dentro de la red interna

  frontend:
    build: ./frontend      # multi-stage: node build -> nginx
    restart: unless-stopped
    ports:
      - "5101:80"          # ÚNICO puerto expuesto
    depends_on:
      backend: { condition: service_healthy }
```

---

## 4. Estructura de carpetas

```
proyecto/
├── .github/
│   └── workflows/
│       └── deploy.yml          <- auto-deploy en push a main (self-hosted runner)
├── PLAN.md                     <- este archivo
├── README.md                   <- instrucciones de despliegue (server + local)
├── docker-compose.yml
├── backend/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py                 <- FastAPI + endpoints
│   ├── analysis.py             <- lógica pandas/sklearn (las 5 partes)
│   ├── notebook_builder.py     <- genera el .ipynb con nbformat
│   └── data/
│       └── compas-scores-two-years.csv
└── frontend/
    ├── Dockerfile              <- multi-stage build -> nginx
    ├── nginx.conf              <- sirve estáticos + proxy /api
    ├── package.json
    ├── vite.config.ts
    ├── tailwind.config.js
    ├── index.html
    └── src/
        ├── main.tsx
        ├── App.tsx
        ├── types.ts
        ├── api.ts
        └── components/         <- una sección por Parte + gráficos
```

---

## 5. Contenido del notebook `.ipynb` (lo que se califica)

Sigue exactamente los pasos de la consigna, con **números reales** calculados del CSV:

- **Parte 1 — Exploración:** imports, carga CSV, `shape`, `head`, filtrar columnas, nulos, dtypes, distribución de `two_year_recid`. → Responde **a, b, c**.
- **Parte 2 — Condiciones del modelo:** valores únicos de Y, matriz de correlación, conversión de categóricas a numéricas. → Responde **d, e**.
- **Parte 3 — Modelo de regresión logística:** `train_test_split` (80/20), entrenar `LogisticRegression`, accuracy, matriz de confusión, coeficientes. **Sin usar `decile_score` como predictor.** → Responde **f, g, h**.
- **Parte 4 — Contraste con COMPAS:** accuracy de COMPAS vía `score_text`, errores (falsos positivos / negativos) por raza (African-American vs Caucasian). → Responde **i, j, k** (incluye teorema de imposibilidad de Chouldechova).
- **Parte 5 — Prueba con perfiles propios:** `predict_proba` sobre 3 perfiles inventados; cambiar `sex_num` y ver el efecto. → Responde **l, m**.
- **Preguntas de reflexión ética (1–10):** cada una con al menos un párrafo argumentado (lo exige la rúbrica).

Todas las respuestas en **celdas Markdown**, redactadas con interpretación propia (no solo "corre el código").

---

## 6. Iteraciones (trabajo por partes)

| # | Iteración | Entregable | Estado |
|---|-----------|-----------|--------|
| 0 | **Base + Docker** | Scaffold completo, `docker-compose` en puerto 5101, `/api/health`, frontend mínimo que arranca. **Se puede levantar en el server desde ya.** | ✅ (PR directo a main) |
| 0b | **CI/CD auto-deploy** | `deploy.yml` + `ci.yml`, self-hosted runner en el server | ✅ (PR directo a main) |
| 1+2 | **Análisis backend completo** | `analysis.py`, `/api/analysis`, `/api/predict`, números verificados contra la consigna | ✅ [PR #1](https://github.com/TheGamer406/Caso2_PYE2_IIQ-2026/pull/1) |
| 3 | **Generador de notebook** | `notebook_builder.py` + `/api/notebook`, outputs reales embebidos, respuestas a–m + ética | ✅ [PR #2](https://github.com/TheGamer406/Caso2_PYE2_IIQ-2026/pull/2) |
| 4 | **Frontend UI + gráficos** | React con las 5 secciones, Recharts, tester de perfiles, botón de descarga | ✅ [PR #3](https://github.com/TheGamer406/Caso2_PYE2_IIQ-2026/pull/3) |
| 5 | **Respuestas + pulido** | README final, entrega documentada | ✅ [PR #4](https://github.com/TheGamer406/Caso2_PYE2_IIQ-2026/pull/4) |

> **Nota:** los PRs #1–#4 quedaron listos y con CI en verde, pero el merge a
> `main` de cada uno requiere aprobación manual (bloqueado por el
> clasificador de permisos de auto mode) — mergearlos en orden 1→2→3→4
> antes de que el deploy final refleje todo el trabajo.

Cada iteración se prueba (levantar docker / verificar números) antes de pasar a la siguiente.

---

## 7. Auto-deploy (CI/CD) — self-hosted runner

**Repo remoto:** `https://github.com/TheGamer406/Caso2_PYE2_IIQ-2026.git`

Al hacer `push` a `main`, GitHub Actions ejecuta el deploy **dentro del server** mediante un *self-hosted runner* (un agente que corre en el server y escucha órdenes de GitHub). No expone puertos nuevos ni requiere guardar llaves SSH en GitHub.

```
push a main ──> GitHub Actions ──> [runner en el server] ──> git pull && docker compose up -d --build
```

### Workflow `.github/workflows/deploy.yml` (diseño)

```yaml
name: deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: [self-hosted, caso2]     # etiqueta del runner del server
    steps:
      - uses: actions/checkout@v4
      - name: Levantar con docker compose
        run: docker compose up -d --build --remove-orphans
      - name: Limpiar imágenes viejas
        run: docker image prune -f
```

### Setup del runner en el server (una sola vez)

1. En GitHub: **Settings → Actions → Runners → New self-hosted runner** (Linux x64) y seguir los comandos que da (`./config.sh ...`) usando la etiqueta `caso2`.
2. Instalarlo como servicio para que sobreviva reinicios: `sudo ./svc.sh install && sudo ./svc.sh start`.
3. Requisitos en el server: `git`, Docker y el plugin `docker compose`; el usuario del runner en el grupo `docker`.

> Alternativa futura si se quiere sin runner: build de imagen a GHCR + Watchtower (documentado como opción B).

---

## 8. Decisiones ya tomadas

- **Formato:** app web (estilo Caso 1) + descarga del `.ipynb` exigido por la consigna.
- **Integrantes:** individual (solo José Murillo).
- **Puerto expuesto:** 5101 (único, vía nginx en el frontend).
- **Backend interno** (no expuesto) por seguridad en el server.
- **CSV** empaquetado en la imagen (sin volúmenes).
- **Auto-deploy:** GitHub Actions con **self-hosted runner** en el server (push a `main` → redeploy).
