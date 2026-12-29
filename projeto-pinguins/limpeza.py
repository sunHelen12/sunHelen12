"""Épico 2: lê o CSV bruto e gera data/processed/penguins_clean.csv.

Uso: python limpeza.py
"""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).resolve().parent
CSV_BRUTO = RAIZ / "data" / "raw" / "penguins.csv"
CSV_LIMPO = RAIZ / "data" / "processed" / "penguins_clean.csv"

# O dataset circula com dois nomes para o bico: "culmen" e "bill".
COLUNAS = {
    "species": "especie",
    "island": "ilha",
    "culmen_length_mm": "comprimento_bico_mm",
    "bill_length_mm": "comprimento_bico_mm",
    "culmen_depth_mm": "profundidade_bico_mm",
    "bill_depth_mm": "profundidade_bico_mm",
    "flipper_length_mm": "comprimento_nadadeira_mm",
    "body_mass_g": "massa_corporal_g",
    "sex": "sexo",
}
MEDIDAS = [
    "comprimento_bico_mm",
    "profundidade_bico_mm",
    "comprimento_nadadeira_mm",
    "massa_corporal_g",
]
COLUNAS_FINAIS = ["especie", "ilha", *MEDIDAS, "sexo"]
SEXOS = {"MALE": "MACHO", "FEMALE": "FEMEA"}


def padronizar_colunas(df: pd.DataFrame) -> pd.DataFrame:
    """Passa os nomes para snake_case em português e descarta o que sobra."""
    df = df.rename(columns=lambda nome: nome.strip().lower().replace(" ", "_"))
    df = df.rename(columns=COLUNAS)
    faltando = [coluna for coluna in COLUNAS_FINAIS if coluna not in df.columns]
    if faltando:
        raise ValueError(f"Colunas ausentes no CSV: {faltando}")
    return df[COLUNAS_FINAIS].copy()


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    df = padronizar_colunas(df)

    # Textos: sem espaços nas pontas e em maiúsculas.
    for coluna in ["especie", "ilha", "sexo"]:
        df[coluna] = df[coluna].astype("string").str.strip().str.upper()

    # Em alguns arquivos a espécie vem completa: "Adelie Penguin (Pygoscelis adeliae)".
    df["especie"] = df["especie"].str.split().str[0]

    # O que não for MALE nem FEMALE (nulo, ".") vira DESCONHECIDO.
    df["sexo"] = df["sexo"].map(SEXOS).fillna("DESCONHECIDO")

    # Texto no lugar de número vira nulo; medida <= 0 é impossível.
    for coluna in MEDIDAS:
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce")
        df[coluna] = df[coluna].where(df[coluna] > 0)

    df = df.dropna(subset=["especie", "ilha", *MEDIDAS])

    df["comprimento_nadadeira_mm"] = df["comprimento_nadadeira_mm"].round().astype(int)
    df["massa_corporal_g"] = df["massa_corporal_g"].round().astype(int)
    return df.reset_index(drop=True)


def main() -> None:
    bruto = pd.read_csv(CSV_BRUTO)
    limpo = limpar(bruto)
    CSV_LIMPO.parent.mkdir(parents=True, exist_ok=True)
    limpo.to_csv(CSV_LIMPO, index=False)
    print(f"Linhas: {len(bruto)} -> {len(limpo)} ({len(bruto) - len(limpo)} removidas)")
    print(f"Sexo desconhecido: {(limpo['sexo'] == 'DESCONHECIDO').sum()}")
    print(f"Arquivo gerado: {CSV_LIMPO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
