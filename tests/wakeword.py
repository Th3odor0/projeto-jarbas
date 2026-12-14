import sounddevice as sd
import numpy as np
from openwakeword.model import Model


# ==============================
# CONFIGURAÇÕES
# ==============================

SAMPLE_RATE = 16000
CHUNK = 1280

MICROFONE_INDICE = 1

LIMIAR = 0.5


# ==============================
# INICIALIZAÇÃO
# ==============================

print("==============================")
print("     TESTE WAKE WORD")
print("==============================")
print()

print("🧠 Carregando modelo...")

model = Model(
    wakeword_models=["hey_jarvis_v0.1"]
)

print("✅ Modelo carregado.")
print()


# ==============================
# MICROFONE
# ==============================

try:

    dispositivo = sd.query_devices(MICROFONE_INDICE)

    print("🎤 Microfone:")
    print(f"   {dispositivo['name']}")
    print(f"   Índice: {MICROFONE_INDICE}")
    print()

except Exception as erro:

    print("❌ Não foi possível acessar o microfone.")
    print("Erro:", erro)
    exit()


# ==============================
# INICIAR TESTE
# ==============================

print("==============================")
print("   AGUARDANDO WAKE WORD")
print("==============================")
print()
print('Diga: "Hey Jarvis"')
print()
print("Fale normalmente para testar.")
print("Pressione CTRL+C para sair.")
print()


try:

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16",
        device=MICROFONE_INDICE,
        blocksize=CHUNK
    ) as stream:

        while True:

            audio, overflow = stream.read(CHUNK)

            audio = np.squeeze(audio)

            resultado = model.predict(audio)

            for nome, confianca in resultado.items():

                if confianca >= LIMIAR:

                    print(
                        f"🟢 DETECTADO: {nome} "
                        f"| confiança: {confianca:.2f}"
                    )

except KeyboardInterrupt:

    print()
    print("🛑 Teste encerrado.")

except Exception as erro:

    print()
    print("❌ Erro durante o teste:")
    print(erro)