import pandas as pd
import pytest

from limpeza import COLUNAS_FINAIS, limpar


def bruto(bico="culmen", **trocas):
    linha = {
        "species": " Adelie ",
        "island": "Biscoe",
        f"{bico}_length_mm": 39.1,
        f"{bico}_depth_mm": 18.7,
        "flipper_length_mm": 181.0,
        "body_mass_g": 3750.0,
        "sex": "MALE",
    }
    return pd.DataFrame([linha | trocas])


@pytest.mark.parametrize("bico", ["culmen", "bill"])
def test_padroniza_colunas_textos_e_tipos(bico):
    limpo = limpar(bruto(bico))
    assert list(limpo.columns) == COLUNAS_FINAIS
    assert limpo.loc[0, ["especie", "ilha", "sexo"]].tolist() == ["ADELIE", "BISCOE", "MACHO"]
    assert limpo["massa_corporal_g"].dtype.kind == "i"


@pytest.mark.parametrize("sexo", [".", None])
def test_sexo_invalido_vira_desconhecido(sexo):
    assert limpar(bruto(sex=sexo)).loc[0, "sexo"] == "DESCONHECIDO"


@pytest.mark.parametrize("massa", [None, -1, "abc"])
def test_remove_linha_sem_medida_valida(massa):
    assert limpar(bruto(body_mass_g=massa)).empty


def test_avisa_quando_falta_coluna():
    with pytest.raises(ValueError, match="ilha"):
        limpar(bruto().drop(columns="island"))
