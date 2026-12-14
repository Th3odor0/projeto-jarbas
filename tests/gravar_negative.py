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

MICROFONE_INDICE = 1

PASTA_DESTINO = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "wakeword_data",
    "negative"
)


# ==============================
# FRASES NEGATIVAS
# ==============================

FRASES = [
    "JARBAS",

    "Hey",
    "Olá JARBAS",
    "Bom dia JARBAS",
    "Boa noite JARBAS",
    "Tudo bem JARBAS",
    "JARBAS, venha aqui",
    "JARBAS, faça isso",
    "Pode vir JARBAS",

    "Bom dia",
    "Boa tarde",
    "Boa noite",
    "Olá",
    "Tudo bem?",
    "Como você está?",
    "Vamos testar o sistema",
    "Abra o computador",
    "Ligue o computador",
    "Qual é a hora?",
    "Que horas são?",

    "Hey Jarvis",
    "Jarvis",
    "Hey Jarb",
    "JARBAS está funcionando",
    "Estou testando o JARBAS",

    "Vamos começar",
    "Pode começar",
    "Preste atenção",
    "Escute isso",
    "Teste de microfone",
]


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


def gravar(numero, frase):

    print()
    print("==============================")
    print(f" GRAVAÇÃO {numero} DE {len(FRASES)}")
    print("==============================")
    print()

    print("Fale exatamente:")
    print()
    print(f'   "{frase}"')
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

    print(f"✅ Salvo: {numero:03d}.wav")


# ==============================
# INÍCIO
# ==============================

print("==============================")
print(" J.A.R.B.A.S.")
print(" DATASET NEGATIVO")
print("==============================")
print()

print("Microfone:")
print(f"Índice: {MICROFONE_INDICE}")
print()

print(f"Vamos gravar {len(FRASES)} exemplos.")
print()
print("IMPORTANTE:")
print("Estas gravações NÃO devem conter")
print('"Hey JARBAS" como wake word.')
print()

input("Pressione ENTER para começar...")


# ==============================
# GRAVAÇÕES
# ==============================

for numero, frase in enumerate(FRASES, start=1):

    gravar(numero, frase)

    if numero < len(FRASES):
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

print(f"✅ {len(FRASES)} gravações negativas realizadas.")
print()
print(f"📁 Pasta:")
print(PASTA_DESTINO)
print()