import os
import pickle
import numpy as np
import openwakeword

from sklearn.linear_model import LogisticRegression
from tqdm import tqdm


# ==============================
# CAMINHOS
# ==============================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

PASTA_POSITIVOS = os.path.join(
    BASE_DIR,
    "wakeword_data",
    "positive"
)

PASTA_NEGATIVOS = os.path.join(
    BASE_DIR,
    "wakeword_data",
    "negative"
)

MODELO_BASE = os.path.join(
    BASE_DIR,
    ".venv",
    "Lib",
    "site-packages",
    "openwakeword",
    "resources",
    "models",
    "hey_jarvis_v0.1.onnx"
)

PASTA_MODELOS = os.path.join(
    BASE_DIR,
    "models"
)

ARQUIVO_SAIDA = os.path.join(
    PASTA_MODELOS,
    "jarbas_verifier.joblib"
)


# ==============================
# PREPARAÇÃO
# ==============================

os.makedirs(PASTA_MODELOS, exist_ok=True)


print("==============================")
print(" J.A.R.B.A.S.")
print(" TREINAMENTO DO VERIFICADOR")
print("==============================")
print()

print("🟢 Positivos:")
print(PASTA_POSITIVOS)
print()

print("🔴 Negativos:")
print(PASTA_NEGATIVOS)
print()

print("🧠 Modelo base:")
print(MODELO_BASE)
print()

print("⚙️ Framework: ONNX")
print()

print("🚀 Carregando modelo base...")
print()


# ==============================
# VERIFICAR MODELO BASE
# ==============================

if not os.path.exists(MODELO_BASE):

    raise FileNotFoundError(
        "O modelo hey_jarvis_v0.1.onnx não foi encontrado:\n"
        + MODELO_BASE
    )


# ==============================
# CARREGAR MODELO
# ==============================

oww = openwakeword.Model(
    wakeword_models=[MODELO_BASE],
    inference_framework="onnx"
)

print("✅ Modelo base carregado.")
print()


# Nome interno do modelo
NOME_MODELO = "hey_jarvis_v0.1"


# ==============================
# FUNÇÃO PARA EXTRAIR FEATURES
# ==============================

def extrair_features(pasta, tipo):

    features = []

    arquivos = sorted(
        [
            os.path.join(pasta, arquivo)
            for arquivo in os.listdir(pasta)
            if arquivo.lower().endswith(".wav")
        ]
    )

    print(
        f"🎙️ Processando {tipo}: "
        f"{len(arquivos)} arquivos"
    )

    print()

    for arquivo in tqdm(arquivos):

        try:

            dados = oww._get_positive_prediction_frames(
                arquivo,
                threshold=0.0,
                return_type="features"
            )

            if NOME_MODELO in dados:

                features.append(
                    dados[NOME_MODELO]
                )

            else:

                print(
                    f"⚠️ Nenhuma feature encontrada em: "
                    f"{os.path.basename(arquivo)}"
                )

        except Exception as erro:

            print()
            print(
                f"⚠️ Erro em "
                f"{os.path.basename(arquivo)}:"
            )

            print(erro)

    if not features:

        return np.empty((0, 0))

    return np.vstack(features)


# ==============================
# EXTRAIR POSITIVOS
# ==============================

print("==============================")
print(" EXTRAINDO POSITIVOS")
print("==============================")
print()

features_positivas = extrair_features(
    PASTA_POSITIVOS,
    "positivos"
)

print()

print(
    f"🟢 Features positivas: "
    f"{features_positivas.shape}"
)

print()


# ==============================
# EXTRAIR NEGATIVOS
# ==============================

print("==============================")
print(" EXTRAINDO NEGATIVOS")
print("==============================")
print()

features_negativas = extrair_features(
    PASTA_NEGATIVOS,
    "negativos"
)

print()

print(
    f"🔴 Features negativas: "
    f"{features_negativas.shape}"
)

print()


# ==============================
# VERIFICAR FEATURES
# ==============================

if features_positivas.size == 0:

    raise ValueError(
        "Nenhuma feature positiva foi encontrada."
    )


if features_negativas.size == 0:

    raise ValueError(
        "Nenhuma feature negativa foi encontrada."
    )


# ==============================
# PREPARAR DATASET
# ==============================

X = np.vstack(
    (
        features_positivas,
        features_negativas
    )
)

# IMPORTANTE:
#
# As features estão no formato:
#
# (1440, 16, 96)
#
# O LogisticRegression precisa de:
#
# (1440, 1536)
#
# Portanto transformamos cada matriz
# 16 x 96 em um vetor único.

X = X.reshape(
    X.shape[0],
    -1
)


# ==============================
# CRIAR LABELS
# ==============================

y = np.concatenate(
    (
        np.ones(len(features_positivas)),
        np.zeros(len(features_negativas))
    )
)


# ==============================
# MOSTRAR DATASET
# ==============================

print("==============================")
print(" DATASET")
print("==============================")
print()

print(
    f"📊 Total de exemplos: "
    f"{len(X)}"
)

print(
    f"📐 Formato das features: "
    f"{X.shape}"
)

print(
    f"🟢 Positivos: "
    f"{sum(y == 1)}"
)

print(
    f"🔴 Negativos: "
    f"{sum(y == 0)}"
)

print()


# ==============================
# TREINAMENTO
# ==============================

print("🧠 Treinando classificador...")
print()

modelo = LogisticRegression(
    max_iter=1000
)

modelo.fit(
    X,
    y
)


# ==============================
# AVALIAÇÃO
# ==============================

acuracia = modelo.score(
    X,
    y
)

print()
print(
    f"📈 Acurácia no conjunto de treinamento: "
    f"{acuracia * 100:.2f}%"
)

print()


# ==============================
# SALVAR MODELO
# ==============================

with open(
    ARQUIVO_SAIDA,
    "wb"
) as arquivo:

    pickle.dump(
        modelo,
        arquivo
    )


# ==============================
# RESULTADO FINAL
# ==============================

print("==============================")
print("       TREINAMENTO OK!")
print("==============================")
print()

print(
    "✅ Verificador J.A.R.B.A.S. criado!"
)

print()

print("📁 Arquivo:")
print(ARQUIVO_SAIDA)

print()

print("🎤 Modelo base:")
print("hey_jarvis_v0.1.onnx")

print()

print(
    "🟢 Exemplos positivos:"
)
print(len(features_positivas))

print()

print(
    "🔴 Exemplos negativos:"
)
print(len(features_negativas))

print()

print(
    "📐 Features por exemplo:"
)
print(X.shape[1])

print()

print("🚀 Treinamento concluído!")
print()