from dotenv import load_dotenv
from openai import OpenAI
import sounddevice as sd
import wave

load_dotenv()

client = OpenAI()

print("==============================")
print("     TESTE DE TRANSCRIÇÃO")
print("==============================")
print()

print("Preparando...")
print("🎤 Fale durante 5 segundos.")

audio = sd.rec(
    int(5 * 44100),
    samplerate=44100,
    channels=1,
    dtype="int16"
)

sd.wait()

print()
print("🎤 Gravação encerrada.")
print("🧠 Enviando áudio para transcrição...")

with wave.open("teste_audio.wav", "wb") as arquivo:
    arquivo.setnchannels(1)
    arquivo.setsampwidth(2)
    arquivo.setframerate(44100)
    arquivo.writeframes(audio.tobytes())

with open("teste_audio.wav", "rb") as arquivo:
    transcricao = client.audio.transcriptions.create(
        model="whisper-1",
        file=arquivo
    )

print()
print("📝 Você disse:")
print(transcricao.text)