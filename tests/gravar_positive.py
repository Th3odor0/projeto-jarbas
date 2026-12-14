import sounddevice as sd
import wave
import os
import time


# ==============================
# CONFIGURAÇÕES
# ==============================

SAMPLE_RATE = 16000
DURACAO = 2
CANAIS = 1
BITS = 16

TOTAL_GRAVACOES = 30

PASTA_DESTINO = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "wakeword_data",
    "positive"
)

MICROFONE_INDICE = 1


# ==============================
# PREPARAÇÃO
# ==============================

os.makedirs(PASTA_DESTINO, exist_ok=True)

sd.default.device = MICROFONE_INDICE


def salvar_audio(audio, caminho):

    with wave.open(caminho, "wb") as arquivo:

        arquivo.setnchannels(CANAIS)
        arquivo.setsampwidth(BITS // 8)
        arquivo.setframerate(SAMPLE_RATE)

        arquivo.writeframes(audio.tobytes())


def gravar(numero):

    print()
    print("==============================")
    print(f" GRAVAÇÃO {numero} DE {TOTAL_GRAVACOES}")
    print("==============================")
    print()

    print('Diga: "Hey JARBAS"')
    print()

    input("Pressione ENTER quando estiver pronto...")

    print()
    print("🔴 GRAVANDO!")

    audio = sd.rec(
        int(DURACAO * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=CANAIS,
        dtype="int16"
    )

    sd.wait()

    print("🟢 Gravação encerrada.")

    caminho = os.path.join(
        PASTA_DESTINO,
        f"{numero:03d}.wav"
    )

    salvar_audio(audio, caminho)

    print(f"✅ Salvo: {caminho}")


# ==============================
# INÍCIO
# ==============================

print("==============================")
print(" J.A.R.B.A.S.")
print(" DATASET POSITIVO")
print("==============================")
print()

print("Microfone:")
print(f"Índice: {MICROFONE_INDICE}")
print()

print("Vamos gravar 30 exemplos de:")
print()
print('        "Hey JARBAS"')
print()

print("Fale naturalmente.")
print("Não grite.")
print("Faça pequenas variações entre as gravações.")
print()

input("Pressione ENTER para começar...")


# ==============================
# GRAVAÇÕES
# ==============================

for numero in range(1, TOTAL_GRAVACOES + 1):

    gravar(numero)

    if numero < TOTAL_GRAVACOES:

        print()
        print("Prepare-se para a próxima...")
        time.sleep(1)


# ==============================
# FINAL
# ==============================

print()
print("==============================")
print("       CONCLUÍDO!")
print("==============================")
print()

print(f"✅ {TOTAL_GRAVACOES} gravações realizadas.")
print()
print(f"📁 Pasta:")
print(PASTA_DESTINO)
print()