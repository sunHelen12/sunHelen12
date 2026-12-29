"""US4.1: compara KNN e árvore de decisão e salva o melhor modelo.

A escolha usa validação cruzada só nos dados de treino. O teste fica guardado
para medir, uma única vez, a acurácia do modelo escolhido.

Uso: python treinar.py
"""
import joblib
import pandas as pd
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from limpeza import CSV_LIMPO, MEDIDAS, RAIZ

ARQUIVO_MODELO = RAIZ / "modelos" / "modelo.joblib"


def candidatos() -> dict:
    return {
        # O KNN mede distâncias: sem escala, a massa (milhares de g) dominaria o bico (mm).
        "KNN": make_pipeline(StandardScaler(), KNeighborsClassifier(n_neighbors=5)),
        "Árvore de decisão": DecisionTreeClassifier(max_depth=4, random_state=42),
    }


def treinar(df: pd.DataFrame):
    x_treino, x_teste, y_treino, y_teste = train_test_split(
        df[MEDIDAS], df["especie"], test_size=0.2, stratify=df["especie"], random_state=42
    )

    modelos = candidatos()
    medias = {}
    for nome, modelo in modelos.items():
        medias[nome] = cross_val_score(modelo, x_treino, y_treino, cv=5).mean()
        print(f"{nome}: {medias[nome]:.1%} de acurácia na validação cruzada")

    escolhido = max(medias, key=medias.get)
    modelo = modelos[escolhido].fit(x_treino, y_treino)
    previsto = modelo.predict(x_teste)
    acuracia = accuracy_score(y_teste, previsto)
    print(f"\nEscolhido: {escolhido}. Acurácia no teste: {acuracia:.1%} ({len(y_teste)} pinguins)")
    print(classification_report(y_teste, previsto))
    return modelo, acuracia


def main() -> None:
    modelo, _ = treinar(pd.read_csv(CSV_LIMPO))
    ARQUIVO_MODELO.parent.mkdir(exist_ok=True)
    joblib.dump(modelo, ARQUIVO_MODELO)
    print(f"Modelo salvo em {ARQUIVO_MODELO.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
