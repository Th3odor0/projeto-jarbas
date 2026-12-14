import os
import pickle
import numpy as np
import sounddevice as sd
import openwakeword


# ==============================
# CONFIGURAÇÕES
# ==============================

SAMPLE_RATE = 16000
DURACAO = 3

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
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

VERIFICADOR = os.path.join(
    BASE_DIR,
    "models",
    "jarbas_verifier.joblib"
)

MICROFONE_INDICE = 1

NOME_MODELO = "hey_jarvis_v0.1"


# ==============================
# CABEÇALHO
# ==============================

print("==============================")
print("   TESTE DO VERIFICADOR")
print("      J.A.R.B.A.S.")
print("==============================")
print()


# ==============================
# VERIFICAR ARQUIVOS
# ==============================

if not os.path.exists(MODELO_BASE):
    raise FileNotFoundError(
        f"Modelo não encontrado:\n{MODELO_BASE}"
    )

if not os.path.exists(VERIFICADOR):
    raise FileNotFoundError(
        f"Verificador não encontrado:\n{VERIFICADOR}"
    )


# ==============================
# CARREGAR MODELO BASE
# ==============================

print("🧠 Carregando modelo base...")

oww = openwakeword.Model(
    wakeword_models=[MODELO_BASE],
    inference_framework="onnx"
)

print("✅ Modelo base carregado.")
print()


# ==============================
# CARREGAR VERIFICADOR
# ==============================

print("🧠 Carregando verificador JARBAS...")

with open(
    VERIFICADOR,
    "rb"
) as arquivo:

    verifier = pickle.load(arquivo)

print("✅ Verificador carregado.")
print()


# ==============================
# MICROFONE
# ==============================

try:

    dispositivo = sd.query_devices(
        MICROFONE_INDICE
    )

    print("🎤 Microfone:")
    print(
        f"   {dispositivo['name']}"
    )

    print(
        f"   Índice: {MICROFONE_INDICE}"
    )

except Exception as erro:

    print("❌ Erro ao acessar microfone:")
    print(erro)

    raise


print()


# ==============================
# FUNÇÃO DE GRAVAÇÃO
# ==============================

def gravar():

    print(
        f"🎙️ Grave durante {DURACAO} segundos."
    )

    print(
        "Fale agora..."
    )

    audio = sd.rec(
        int(
            DURACAO * SAMPLE_RATE
        ),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        device=MICROFONE_INDICE
    )

    sd.wait()

    print(
        "✅ Gravação encerrada."
    )

    return audio.flatten()


# ==============================
# EXTRAIR FEATURES DO ÁUDIO
# ==============================

def extrair_features_audio(audio):

    """
    Extrai as mesmas features utilizadas
    durante o treinamento do verificador.

    Aqui fazemos manualmente o processamento
    porque _get_positive_prediction_frames()
    da versão instalada aceita somente
    arquivos WAV.
    """

    oww.reset()

    features = []

    TAMANHO_FRAME = 1280

    for inicio in range(
        0,
        len(audio),
        TAMANHO_FRAME
    ):

        frame = audio[
            inicio:
            inicio + TAMANHO_FRAME
        ]

        if len(frame) < TAMANHO_FRAME:
            break

        # Executa o modelo base
        resultado = oww.predict(
            frame
        )

        # Obtemos as features internas
        try:

            feature = oww.preprocessor.get_features(
                oww.model_inputs[NOME_MODELO]
            )

            features.append(
                feature
            )

        except Exception:

            continue

    if not features:

        return None

    return np.vstack(
        features
    )


# ==============================
# ANALISAR ÁUDIO
# ==============================

def analisar(audio):

    print()
    print(
        "🧠 Analisando áudio..."
    )

    # ==========================
    # SCORE DO MODELO BASE
    # ==========================

    oww.reset()

    scores = []

    TAMANHO_FRAME = 1280

    for inicio in range(
        0,
        len(audio),
        TAMANHO_FRAME
    ):

        frame = audio[
            inicio:
            inicio + TAMANHO_FRAME
        ]

        if len(frame) < TAMANHO_FRAME:
            break

        resultado = oww.predict(
            frame
        )

        score = resultado.get(
            NOME_MODELO,
            0.0
        )

        scores.append(
            score
        )

    if not scores:

        print(
            "❌ Não foi possível analisar o áudio."
        )

        return

    maior_score = max(
        scores
    )


    # ==========================
    # EXTRAIR FEATURES
    # ==========================

    features = extrair_features_audio(
        audio
    )

    if features is None:

        print()
        print(
            "⚠️ Não foi possível extrair "
            "features do áudio."
        )

        return


    # ==========================
    # AJUSTAR FORMATO
    # ==========================

    # Durante o treinamento:
    #
    # (720, 16, 96)
    #
    # virou:
    #
    # (720, 1536)

    if len(features.shape) == 3:

        features = features.reshape(
            features.shape[0],
            -1
        )


    # ==========================
    # VERIFICADOR
    # ==========================

    probabilidades = verifier.predict_proba(
        features
    )[:, 1]

    maior_verificador = max(
        probabilidades
    )

    media_verificador = np.mean(
        probabilidades
    )


    # ==========================
    # RESULTADO
    # ==========================

    print()
    print("==============================")
    print("       RESULTADO")
    print("==============================")
    print()

    print(
        f"🎯 Score modelo base: "
        f"{maior_score:.4f}"
    )

    print(
        f"🧠 Score verificador JARBAS: "
        f"{maior_verificador:.4f}"
    )

    print(
        f"📊 Média do verificador: "
        f"{media_verificador:.4f}"
    )

    print()

    # ==========================
    # LIMIAR TEMPORÁRIO
    # ==========================

    LIMIAR = 0.80

    if maior_verificador >= LIMIAR:

        print(
            "🟢 JARBAS DETECTADO!"
        )

    else:

        print(
            "🔴 Não reconhecido como JARBAS."
        )

    print()


# ==============================
# LOOP
# ==============================

print("==============================")
print("       TESTE INTERATIVO")
print("==============================")
print()

print(
    'Quando estiver pronto, pressione ENTER.'
)

print()

print(
    'Depois fale: "JARBAS"'
)

print()

print(
    'Para sair, digite: sair'
)

print()


while True:

    entrada = input(
        "ENTER para testar > "
    )

    if entrada.lower().strip() == "sair":

        print()
        print(
            "Encerrando teste..."
        )

        break

    print()

    audio = gravar()

    analisar(
        audio
    )

    print()