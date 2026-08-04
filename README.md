# Caso 2 · PYE2 — Análisis COMPAS

App web (FastAPI + React) que corre el análisis de regresión logística sobre el dataset COMPAS y permite descargar el notebook `.ipynb` para Google Colab (formato exigido por la consigna). Ver [`PLAN.md`](./PLAN.md) para el diseño completo.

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

## Estructura

Ver [`PLAN.md`](./PLAN.md).
