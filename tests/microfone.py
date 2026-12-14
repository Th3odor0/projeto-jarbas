import sounddevice as sd

print("================================")
print("      TESTE DE MICROFONE")
print("================================")
print()
print("Preparando...")
sd.sleep(1000)

print("🎤 MICROFONE ATIVO!")
print("Fale alguma coisa durante 5 segundos.")
print()

audio = sd.rec(
    int(5 * 44100),
    samplerate=44100,
    channels=1,
    dtype="float32"
)

sd.wait()

print()
print("🎤 Gravação encerrada.")
print("Áudio capturado com sucesso!")