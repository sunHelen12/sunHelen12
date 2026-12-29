import importlib

import joblib
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from limpeza import CSV_BRUTO, limpar
from treinar import treinar

ADELIE = {
    "comprimento_bico_mm": 39.1,
    "profundidade_bico_mm": 18.7,
    "comprimento_nadadeira_mm": 181,
    "massa_corporal_g": 3750,
}


@pytest.fixture(scope="module")
def treinado():
    return treinar(limpar(pd.read_csv(CSV_BRUTO)))


@pytest.fixture(scope="module")
def cliente(treinado):
    # Usa o modelo recém-treinado, sem depender de modelos/modelo.joblib.
    with pytest.MonkeyPatch.context() as troca:
        troca.setattr(joblib, "load", lambda _: treinado[0])
        principal = importlib.import_module("api.main")
    return TestClient(principal.app)


def test_modelo_acerta_pelo_menos_90_por_cento(treinado):
    assert treinado[1] >= 0.9


def test_preve_a_especie(cliente):
    resposta = cliente.post("/prever", json=ADELIE)
    assert resposta.status_code == 200
    assert resposta.json()["especie"] == "ADELIE"


@pytest.mark.parametrize("erro", [{"massa_corporal_g": -5}, {"comprimento_bico_mm": "abc"}])
def test_recusa_medida_invalida(cliente, erro):
    assert cliente.post("/prever", json=ADELIE | erro).status_code == 422


def test_recusa_medida_ausente(cliente):
    assert cliente.post("/prever", json={"massa_corporal_g": 3750}).status_code == 422
