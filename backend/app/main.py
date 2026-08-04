from fastapi import FastAPI
from pydantic import BaseModel, Field

from .analysis import Analysis, VARIABLES_X

app = FastAPI(title="Caso 2 PYE2 - COMPAS")

_analysis = Analysis()


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/analysis")
def get_analysis():
    return _analysis.full_report()


class PerfilRequest(BaseModel):
    age: float = Field(ge=0, le=120)
    priors_count: float = Field(ge=0)
    juv_fel_count: float = Field(ge=0)
    juv_misd_count: float = Field(ge=0)
    sex_num: int = Field(ge=0, le=1)
    cargo_grave: int = Field(ge=0, le=1)


@app.post("/api/predict")
def predict(perfil: PerfilRequest):
    valores = [getattr(perfil, campo) for campo in VARIABLES_X]
    return _analysis.predict_profile(valores)
