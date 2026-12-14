import os
import pickle
import time

import numpy as np
import sounddevice as sd
import openwakeword


# ============================================================
# CONFIGURAÇÕES
# ============================================================

SAMPLE_RATE = 16000

CHUNK_SIZE = 1280

DURACAO_GRAVACAO = 3

MICROFONE_INDICE = 1

NOME_MODELO = "hey_jarvis_v0.1"


# ============================================================
# DIRETÓRIOS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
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


# ============================================================
# CABEÇALHO
# ============================================================

print("==============================")
print("   J.A.R.B.A.S.")
print("   VALIDAÇÃO DO WAKE WORD")
print("==============================")
print()


# ============================================================
# VERIFICAR ARQUIVOS
# ============================================================

if not os.path.exists(MODELO_BASE):

    raise FileNotFoundError(
        f"""
Modelo base não encontrado:

{MODELO_BASE}
"""
    )


if not os.path.exists(VERIFICADOR):

    raise FileNotFoundError(
        f"""
Verificador não encontrado:

{VERIFICADOR}
"""
    )


# ============================================================
# CARREGAR MODELO BASE
# ============================================================

print("🧠 Carregando modelo base...")

oww = openwakeword.Model(
    wakeword_models=[MODELO_BASE],
    inference_framework="onnx"
)

print("✅ Modelo base carregado.")
print()


# ============================================================
# CARREGAR VERIFICADOR
# ============================================================

print("🧠 Carregando verificador JARBAS...")

with open(
    VERIFICADOR,
    "rb"
) as arquivo:

    verifier = pickle.load(
        arquivo
    )

print("✅ Verificador carregado.")
print()


# ============================================================
# MICROFONE
# ============================================================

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


# ============================================================
# GRAVAÇÃO
# ============================================================

def gravar_audio():

    print()

    print(
        f"🎙️ Gravando durante "
        f"{DURACAO_GRAVACAO} segundos..."
    )

    print(
        "Fale agora!"
    )

    print()

    audio = sd.rec(
        int(
            DURACAO_GRAVACAO
            *
            SAMPLE_RATE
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


# ============================================================
# EXTRAIR FEATURES
# ============================================================

def extrair_features(frame):

    try:

        # Processa o áudio pelo modelo
        oww.predict(
            frame
        )

        # Obtém as features internas
        feature = (
            oww.preprocessor.get_features(
                oww.model_inputs[NOME_MODELO]
            )
        )

        feature = np.asarray(
            feature
        )

        return feature

    except Exception as erro:

        print()
        print(
            "⚠️ Erro ao extrair features:"
        )

        print(erro)

        return None


# ============================================================
# ANALISAR ÁUDIO COMPLETO
# ============================================================

def analisar_audio(audio):

    # --------------------------------------------------------
    # RESET
    # --------------------------------------------------------

    oww.reset()


    scores_base = []

    scores_verificador = []


    # --------------------------------------------------------
    # PROCESSAR ÁUDIO
    # --------------------------------------------------------

    for inicio in range(
        0,
        len(audio),
        CHUNK_SIZE
    ):

        frame = audio[
            inicio:
            inicio + CHUNK_SIZE
        ]


        if len(frame) != CHUNK_SIZE:

            continue


        # ----------------------------------------------------
        # MODELO BASE
        # ----------------------------------------------------

        try:

            resultado = oww.predict(
                frame
            )

            score_base = float(
                resultado.get(
                    NOME_MODELO,
                    0.0
                )
            )

        except Exception:

            score_base = 0.0


        scores_base.append(
            score_base
        )


        # ----------------------------------------------------
        # FEATURES
        # ----------------------------------------------------

        features = extrair_features(
            frame
        )

        if features is None:

            continue


        features = np.asarray(
            features
        )


        # ----------------------------------------------------
        # FORMATAR FEATURES
        # ----------------------------------------------------

        if len(features.shape) == 3:

            features = features.reshape(
                features.shape[0],
                -1
            )

        elif len(features.shape) == 2:

            pass

        elif len(features.shape) == 1:

            features = features.reshape(
                1,
                -1
            )

        else:

            continue


        # ----------------------------------------------------
        # VERIFICADOR
        # ----------------------------------------------------

        try:

            probabilidades = (
                verifier.predict_proba(
                    features
                )[:, 1]
            )

            score_verificador = float(
                np.max(
                    probabilidades
                )
            )

            scores_verificador.append(
                score_verificador
            )

        except Exception:

            continue


    # ========================================================
    # RESULTADOS
    # ========================================================

    if not scores_base:

        return {
            "base_max": 0.0,
            "base_media": 0.0,
            "verificador_max": 0.0,
            "verificador_media": 0.0
        }


    return {
        "base_max": float(
            np.max(
                scores_base
            )
        ),

        "base_media": float(
            np.mean(
                scores_base
            )
        ),

        "verificador_max": (
            float(
                np.max(
                    scores_verificador
                )
            )
            if scores_verificador
            else 0.0
        ),

        "verificador_media": (
            float(
                np.mean(
                    scores_verificador
                )
            )
            if scores_verificador
            else 0.0
        )
    }


# ============================================================
# MOSTRAR RESULTADO
# ============================================================

def mostrar_resultado(
    categoria,
    numero,
    resultado
):

    print()

    print("==============================")

    print(
        f" TESTE {categoria} #{numero}"
    )

    print("==============================")

    print()

    print(
        f"🎯 Base máximo: "
        f"{resultado['base_max']:.4f}"
    )

    print(
        f"🎯 Base média:  "
        f"{resultado['base_media']:.4f}"
    )

    print(
        f"🧠 Verificador máximo: "
        f"{resultado['verificador_max']:.4f}"
    )

    print(
        f"🧠 Verificador média:  "
        f"{resultado['verificador_media']:.4f}"
    )

    print()


# ============================================================
# TESTE INTERATIVO
# ============================================================

resultados = []


def executar_teste(
    categoria,
    numero,
    instrucao
):

    print()
    print("==============================")

    print(
        f"TESTE {categoria} #{numero}"
    )

    print("==============================")

    print()

    print(
        instrucao
    )

    print()

    input(
        "Pressione ENTER quando estiver pronto..."
    )

    audio = gravar_audio()

    print()

    print(
        "🧠 Analisando..."
    )

    resultado = analisar_audio(
        audio
    )

    mostrar_resultado(
        categoria,
        numero,
        resultado
    )

    resultados.append(
        (
            categoria,
            numero,
            resultado
        )
    )

    input(
        "Pressione ENTER para continuar..."
    )


# ============================================================
# MENU
# ============================================================

while True:

    print()
    print("==============================")
    print("       MENU DE VALIDAÇÃO")
    print("==============================")
    print()

    print("1 - Testar JARBAS")
    print("2 - Testar outra frase")
    print("3 - Testar silêncio")
    print("4 - Ver resumo")
    print("5 - Sair")

    print()

    opcao = input(
        "Escolha: "
    ).strip()


    # ========================================================
    # JARBAS
    # ========================================================

    if opcao == "1":

        numero = sum(
            1
            for categoria, _, _ in resultados
            if categoria == "JARBAS"
        ) + 1

        executar_teste(
            "JARBAS",
            numero,
            'Fale claramente: "JARBAS".'
        )


    # ========================================================
    # OUTRA FRASE
    # ========================================================

    elif opcao == "2":

        numero = sum(
            1
            for categoria, _, _ in resultados
            if categoria == "OUTRA FRASE"
        ) + 1

        executar_teste(
            "OUTRA FRASE",
            numero,
            'Fale qualquer coisa, mas NÃO diga "JARBAS".'
        )


    # ========================================================
    # SILÊNCIO
    # ========================================================

    elif opcao == "3":

        numero = sum(
            1
            for categoria, _, _ in resultados
            if categoria == "SILÊNCIO"
        ) + 1

        executar_teste(
            "SILÊNCIO",
            numero,
            "Fique completamente em silêncio durante a gravação."
        )


    # ========================================================
    # RESUMO
    # ========================================================

    elif opcao == "4":

        print()
        print("==============================")
        print("          RESUMO")
        print("==============================")
        print()

        if not resultados:

            print(
                "Nenhum teste realizado."
            )

            continue


        for categoria, numero, resultado in resultados:

            print(
                f"{categoria} #{numero}"
            )

            print(
                f"  Base máximo: "
                f"{resultado['base_max']:.4f}"
            )

            print(
                f"  Base média: "
                f"{resultado['base_media']:.4f}"
            )

            print(
                f"  Verificador máximo: "
                f"{resultado['verificador_max']:.4f}"
            )

            print(
                f"  Verificador média: "
                f"{resultado['verificador_media']:.4f}"
            )

            print()


    # ========================================================
    # SAIR
    # ========================================================

    elif opcao == "5":

        print()
        print(
            "🛑 Validação encerrada."
        )

        break


    else:

        print()
        print(
            "❌ Opção inválida."
        )