import openwakeword
from openwakeword.model import Model
import sounddevice as sd
import numpy as np
import time

SAMPLE_RATE = 16000
MICROFONE = 1

print("==============================")
print("   J.A.R.B.A.S. WAKE WORD")
print("==============================")
print()

print("🧠 Carregando modelo...")

model = Model(
    wakeword_models=["hey_jarvis_v0.1"]
)

print("✅ Modelo carregado.")
print()

print("🎤 Microfone:")
print(f"   Índice: {MICROFONE}")
print()

print("==============================")
print("   AGUARDANDO WAKE WORD")
print("==============================")
print()
print('Diga: "Hey JARBAS"')
print("Pressione CTRL+C para sair.")
print()

def callback(indata, frames, time_info, status):

    if status:
        print("⚠️", status)

    audio = indata[:, 0]

    audio = (audio * 32767).astype(np.int16)

    prediction = model.predict(audio)

    for nome, confianca in prediction.items():

        if confianca > 0.5:
            print(
                f"🟢 DETECTADO: {nome} | "
                f"confiança: {confianca:.2f}"
            )


try:

    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="float32",
        device=MICROFONE,
        blocksize=1280,
        callback=callback
    ):

        while True:
            time.sleep(0.1)

except KeyboardInterrupt:

    print()
    print("🛑 Teste encerrado.")

except Exception as erro:

    print()
    print("❌ Erro:")
    print(erro)