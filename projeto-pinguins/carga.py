"""Épico 3: cria as tabelas e carrega o CSV limpo no PostgreSQL.

Pode rodar várias vezes: espécies e ilhas não duplicam e a tabela pinguim é
recarregada do zero. Tudo em uma transação: se algo falhar, nada muda.

Uso: python carga.py
"""
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import URL, Connection, create_engine, text

from limpeza import CSV_LIMPO, RAIZ


def url_do_banco() -> URL:
    load_dotenv(RAIZ / ".env")
    return URL.create(
        "postgresql+psycopg2",
        username=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        host=os.getenv("POSTGRES_HOST", "localhost"),
        port=int(os.getenv("POSTGRES_PORT", "5432")),
        database=os.environ["POSTGRES_DB"],
    )


def inserir_nomes(conexao: Connection, tabela: str, nomes: pd.Series) -> dict[str, int]:
    """Insere os nomes que faltam e devolve {nome: id}."""
    # "tabela" vem só deste arquivo, nunca de entrada externa.
    conexao.execute(
        text(f"INSERT INTO {tabela} (nome) VALUES (:nome) ON CONFLICT (nome) DO NOTHING"),
        [{"nome": nome} for nome in sorted(nomes.unique())],
    )
    linhas = conexao.execute(text(f"SELECT nome, id FROM {tabela}"))
    return {linha.nome: linha.id for linha in linhas}


def carregar(conexao: Connection, df: pd.DataFrame) -> int:
    conexao.execute(text((RAIZ / "sql" / "schema.sql").read_text(encoding="utf-8")))

    especies = inserir_nomes(conexao, "especie", df["especie"])
    ilhas = inserir_nomes(conexao, "ilha", df["ilha"])

    pinguins = df.assign(
        especie_id=df["especie"].map(especies),
        ilha_id=df["ilha"].map(ilhas),
    ).drop(columns=["especie", "ilha"])

    conexao.execute(text("TRUNCATE TABLE pinguim RESTART IDENTITY"))
    pinguins.to_sql("pinguim", conexao, if_exists="append", index=False)

    total = conexao.execute(text("SELECT COUNT(*) FROM pinguim")).scalar_one()
    if total != len(df):
        raise RuntimeError(f"Esperava {len(df)} pinguins no banco, encontrei {total}")
    return total


def main() -> None:
    df = pd.read_csv(CSV_LIMPO)
    with create_engine(url_do_banco()).begin() as conexao:
        total = carregar(conexao, df)
    print(f"Carga concluída: {total} pinguins, igual ao CSV limpo.")


if __name__ == "__main__":
    main()
