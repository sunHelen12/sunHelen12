-- US3.1: modelo relacional que a API Spring vai ler.
CREATE TABLE IF NOT EXISTS especie (
    id   SERIAL PRIMARY KEY,
    nome VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS ilha (
    id   SERIAL PRIMARY KEY,
    nome VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS pinguim (
    id                      SERIAL PRIMARY KEY,
    especie_id              INTEGER NOT NULL REFERENCES especie (id),
    ilha_id                 INTEGER NOT NULL REFERENCES ilha (id),
    comprimento_bico_mm     NUMERIC(5, 1) NOT NULL CHECK (comprimento_bico_mm > 0),
    profundidade_bico_mm    NUMERIC(5, 1) NOT NULL CHECK (profundidade_bico_mm > 0),
    comprimento_nadadeira_mm INTEGER NOT NULL CHECK (comprimento_nadadeira_mm > 0),
    massa_corporal_g        INTEGER NOT NULL CHECK (massa_corporal_g > 0),
    sexo                    VARCHAR(12) NOT NULL
                            CHECK (sexo IN ('MACHO', 'FEMEA', 'DESCONHECIDO'))
);

CREATE INDEX IF NOT EXISTS idx_pinguim_especie ON pinguim (especie_id);
CREATE INDEX IF NOT EXISTS idx_pinguim_ilha ON pinguim (ilha_id);
