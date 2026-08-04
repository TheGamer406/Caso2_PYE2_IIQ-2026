from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "compas-scores-two-years.csv"

COLUMNAS = [
    "age", "sex", "race", "priors_count", "juv_fel_count",
    "juv_misd_count", "c_charge_degree", "decile_score",
    "score_text", "two_year_recid",
]
VARIABLES_NUMERICAS = ["age", "priors_count", "juv_fel_count", "juv_misd_count", "decile_score"]
VARIABLES_X = ["age", "priors_count", "juv_fel_count", "juv_misd_count", "sex_num", "cargo_grave"]
RAZAS_COMPARADAS = ["African-American", "Caucasian"]

PERFILES_EJEMPLO = {
    "Perfil A": [19, 0, 0, 0, 1, 1],
    "Perfil B": [45, 8, 1, 2, 1, 0],
    "Perfil C": [28, 0, 0, 0, 0, 0],
}


class Analysis:
    """Replica las 5 partes de la consigna sobre el dataset COMPAS."""

    def __init__(self, data_path: Path = DATA_PATH):
        datos = pd.read_csv(data_path)
        self.raw_shape = datos.shape

        self.df = datos[COLUMNAS].copy()
        self.df["sex_num"] = (self.df["sex"] == "Male").astype(int)
        self.df["cargo_grave"] = (self.df["c_charge_degree"] == "F").astype(int)
        self.df["es_afroamericano"] = (self.df["race"] == "African-American").astype(int)

        X = self.df[VARIABLES_X].dropna()
        y = self.df.loc[X.index, "two_year_recid"]
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )

        self.model = LogisticRegression(max_iter=1000)
        self.model.fit(self.X_train, self.y_train)
        self.y_pred = self.model.predict(self.X_test)

    # Parte 1
    def exploration(self) -> dict[str, Any]:
        vc = self.df["two_year_recid"].value_counts()
        vc_pct = self.df["two_year_recid"].value_counts(normalize=True).round(4) * 100
        return {
            "shape_original": list(self.raw_shape),
            "shape_filtrado": list(self.df.shape),
            "nulos_por_columna": {k: int(v) for k, v in self.df.isnull().sum().to_dict().items()},
            "dtypes": {k: str(v) for k, v in self.df.dtypes.items()},
            "distribucion_y": {
                "no_reincide": int(vc.get(0, 0)),
                "si_reincide": int(vc.get(1, 0)),
                "pct_no_reincide": float(vc_pct.get(0, 0)),
                "pct_si_reincide": float(vc_pct.get(1, 0)),
            },
        }

    # Parte 2
    def conditions(self) -> dict[str, Any]:
        correlacion = self.df[VARIABLES_NUMERICAS].corr().round(3)
        return {
            "valores_unicos_y": [int(v) for v in sorted(self.df["two_year_recid"].unique())],
            "correlacion": correlacion.to_dict(),
        }

    # Parte 3
    def model_metrics(self) -> dict[str, Any]:
        precision = accuracy_score(self.y_test, self.y_pred)
        matriz = confusion_matrix(self.y_test, self.y_pred)
        vn, fp, fn, vp = int(matriz[0][0]), int(matriz[0][1]), int(matriz[1][0]), int(matriz[1][1])
        coeficientes = {var: float(coef) for var, coef in zip(VARIABLES_X, self.model.coef_[0])}
        return {
            "filas_entrenamiento": int(self.X_train.shape[0]),
            "filas_prueba": int(self.X_test.shape[0]),
            "precision": float(precision),
            "matriz_confusion": {
                "verdaderos_negativos": vn,
                "falsos_positivos": fp,
                "falsos_negativos": fn,
                "verdaderos_positivos": vp,
            },
            "coeficientes": coeficientes,
            "intercepto": float(self.model.intercept_[0]),
        }

    # Parte 4
    def compas_contrast(self) -> dict[str, Any]:
        df_limpio = self.df.dropna(subset=["score_text", "two_year_recid"])
        prediccion_compas = (df_limpio["score_text"] == "High").astype(int)
        real = df_limpio["two_year_recid"]
        precision_compas = accuracy_score(real, prediccion_compas)
        precision_modelo = accuracy_score(self.y_test, self.y_pred)

        errores_compas = {
            raza: self._errores_compas_raza(df_limpio, raza) for raza in RAZAS_COMPARADAS
        }

        df_prueba = self.df.loc[self.X_test.index].copy()
        df_prueba["pred"] = self.y_pred
        df_prueba["real"] = self.y_test.values
        errores_modelo = {
            raza: self._errores_modelo_raza(df_prueba, raza) for raza in RAZAS_COMPARADAS
        }

        return {
            "precision_compas": float(precision_compas),
            "precision_modelo": float(precision_modelo),
            "diferencia_pp": float((precision_modelo - precision_compas) * 100),
            "errores_compas_por_raza": errores_compas,
            "errores_modelo_por_raza": errores_modelo,
        }

    @staticmethod
    def _errores_compas_raza(df_limpio: pd.DataFrame, raza: str) -> dict[str, Any]:
        sub = df_limpio[df_limpio["race"] == raza]
        n = len(sub)
        fp = len(sub[(sub["score_text"] == "High") & (sub["two_year_recid"] == 0)])
        fn = len(sub[(sub["score_text"] == "Low") & (sub["two_year_recid"] == 1)])
        return {
            "n": n,
            "falsos_positivos": fp,
            "falsos_negativos": fn,
            "pct_falsos_positivos": round(fp / n * 100, 1) if n else None,
            "pct_falsos_negativos": round(fn / n * 100, 1) if n else None,
        }

    @staticmethod
    def _errores_modelo_raza(df_prueba: pd.DataFrame, raza: str) -> dict[str, Any]:
        sub = df_prueba[df_prueba["race"] == raza]
        n = len(sub)
        fp = len(sub[(sub["pred"] == 1) & (sub["real"] == 0)])
        fn = len(sub[(sub["pred"] == 0) & (sub["real"] == 1)])
        return {
            "n": n,
            "falsos_positivos": fp,
            "falsos_negativos": fn,
            "pct_falsos_positivos": round(fp / n * 100, 1) if n else None,
            "pct_falsos_negativos": round(fn / n * 100, 1) if n else None,
        }

    # Parte 5
    def example_profiles(self) -> dict[str, Any]:
        resultados = {}
        for nombre, valores in PERFILES_EJEMPLO.items():
            resultados[nombre] = {
                "valores": dict(zip(VARIABLES_X, valores)),
                **self.predict_profile(valores),
            }
        return resultados

    def predict_profile(self, perfil: list[float]) -> dict[str, Any]:
        proba = self.model.predict_proba([perfil])[0]
        pred = self.model.predict([perfil])[0]
        return {
            "probabilidad_no_reincidencia": float(proba[0]),
            "probabilidad_reincidencia": float(proba[1]),
            "prediccion": "reincide" if pred == 1 else "no_reincide",
        }

    def full_report(self) -> dict[str, Any]:
        return {
            "exploracion": self.exploration(),
            "condiciones": self.conditions(),
            "modelo": self.model_metrics(),
            "contraste_compas": self.compas_contrast(),
            "perfiles_ejemplo": self.example_profiles(),
        }
