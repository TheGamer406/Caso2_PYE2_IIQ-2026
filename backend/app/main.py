from fastapi import FastAPI

app = FastAPI(title="Caso 2 PYE2 - COMPAS")


@app.get("/api/health")
def health():
    return {"status": "ok"}
