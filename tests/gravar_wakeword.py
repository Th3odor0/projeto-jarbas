import sounddevice as sd
import wave
import os
import time


# ==========================================
# CONFIGURAÇÕES
# ==========================================

MICROFONE_INDICE = 1

SAMPLE_RATE = 16000
DURACAO = 2

PASTA_GRAVACOES = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "wakeword_data"
)


# ==========================================
# PREPARAÇÃO
# ==========================================

os.makedirs(PASTA_GRAVACOES, exist_ok=True)


def proximo_numero():

    arquivos = [
        arquivo
        for arquivo in os.listdir(PASTA_GRAVACOES)
        if arquivo.endswith(".wav")
    ]

    if not arquivos:
        return 1

    numeros = []

    for arquivo in arquivos:

        try:

            numero = int(
                os.path.splitext(arquivo)[0]
            )

            numeros.append(numero)

        except ValueError:
            pass

    if not numeros:
        return 1

    return max(numeros) + 1


def gravar():

    numero = proximo_numero()

    arquivo_saida = os.path.join(
        PASTA_GRAVACOES,
        f"{numero:03d}.wav"
    )

    print()
    print("==============================")
    print("   GRAVAÇÃO DO J.A.R.B.A.S.")
    print("==============================")
    print()

    print('Frase alvo:')
    print()
    print('        "J.A.R.B.A.S."')
    print()

    print(f"Gravação: {numero:03d}")
    print()

    input("Pressione ENTER para começar...")

    print()
    print("🎤 Preparando...")

    time.sleep(1)

    print("🔴 GRAVANDO!")

    audio = sd.rec(
        int(DURACAO * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        device=MICROFONE_INDICE
    )

    sd.wait()

    print("🟢 Gravação encerrada.")

    with wave.open(arquivo_saida, "wb") as arquivo:

        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)
        arquivo.setframerate(SAMPLE_RATE)

        arquivo.writeframes(
            audio.tobytes()
        )

    print()
    print("✅ Gravação salva!")
    print()
    print(arquivo_saida)
    print()


# ==========================================
# TESTE DO MICROFONE
# ==========================================

try:

    dispositivo = sd.query_devices(
        MICROFONE_INDICE
    )

    if dispositivo["max_input_channels"] <= 0:

        print("❌ O dispositivo selecionado não possui entrada de áudio.")
        exit()

except Exception as erro:

    print("❌ Erro ao acessar o microfone.")
    print(erro)
    exit()


# ==========================================
# INFORMAÇÕES
# ==========================================

print("==============================")
print(" GRAVADOR DE WAKE WORD")
print("==============================")
print()

print("🎤 Microfone:")
print(f"   {dispositivo['name']}")
print(f"   Índice: {MICROFONE_INDICE}")
print()

print("📁 Pasta:")
print(f"   {PASTA_GRAVACOES}")
print()

print("🎯 Frase:")
print('   "J.A.R.B.A.S."')
print()

print("Cada gravação terá 2 segundos.")
print()
print("Pressione CTRL+C para encerrar.")
print()


# ==========================================
# LOOP
# ==========================================

try:

    while True:

        gravar()

        continuar = input(
            "Pressione ENTER para gravar novamente "
            "ou digite 'sair': "
        )

        if continuar.lower().strip() == "sair":

            break


except KeyboardInterrupt:

    print()
    print()
    print("🛑 Gravação encerrada.")