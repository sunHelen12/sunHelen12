"""US4.2: API que recebe as medidas e devolve a espécie.

Uso: uvicorn api.main:app --reload   (documentação em /docs)
"""
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

# Carregado ao subir: sem modelo treinado, a API falha logo e não na primeira chamada.
modelo = joblib.load(Path(__file__).resolve().parent.parent / "modelos" / "modelo.joblib")

app = FastAPI(title="Previsão de espécie de pinguim")


class Medidas(BaseModel):
    # Limites folgados em torno do dataset, para barrar erro de digitação ou de unidade.
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "comprimento_bico_mm": 39.1,
                "profundidade_bico_mm": 18.7,
                "comprimento_nadadeira_mm": 181,
                "massa_corporal_g": 3750,
            }
        }
    )

    comprimento_bico_mm: float = Field(ge=20, le=80)
    profundidade_bico_mm: float = Field(ge=8, le=30)
    comprimento_nadadeira_mm: float = Field(ge=130, le=280)
    massa_corporal_g: float = Field(ge=1500, le=9000)


class Previsao(BaseModel):
    especie: str
    probabilidades: dict[str, float]


@app.get("/saude")
def saude() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/prever")
def prever(medidas: Medidas) -> Previsao:
    # O modelo guarda a ordem das colunas do treino; usá-la evita trocar as medidas.
    entrada = pd.DataFrame([medidas.model_dump()])[list(modelo.feature_names_in_)]
    probabilidades = modelo.predict_proba(entrada)[0]
    return Previsao(
        especie=modelo.predict(entrada)[0],
        probabilidades={
            especie: round(float(p), 3) for especie, p in zip(modelo.classes_, probabilidades)
        },
    )
