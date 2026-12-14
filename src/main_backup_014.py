from dotenv import load_dotenv
from openai import OpenAI
import sounddevice as sd
import wave
import json
import os

load_dotenv()

client = OpenAI()

historico = []

SAMPLE_RATE = 44100
DURACAO_GRAVACAO = 5
ARQUIVO_AUDIO = "teste_audio.wav"
ARQUIVO_CONFIG = "config.json"


def carregar_configuracao():
    if not os.path.exists(ARQUIVO_CONFIG):
        print("⚠️ Arquivo de configuração não encontrado.")
        return {
            "audio": {
                "microfone_indice": 1,
                "microfone_nome": "Microfone (Realtek(R) Audio)"
            }
        }

    with open(ARQUIVO_CONFIG, "r", encoding="utf-8") as arquivo:
        return json.load(arquivo)


def configurar_microfone():
    config = carregar_configuracao()

    indice = config["audio"]["microfone_indice"]
    nome = config["audio"]["microfone_nome"]

    try:
        dispositivo = sd.query_devices(indice)

        if dispositivo["max_input_channels"] <= 0:
            print("⚠️ O dispositivo configurado não é um microfone.")
            return False

        sd.default.device = indice

        print(f"🎤 Microfone configurado: {nome}")
        print(f"   Índice: {indice}")
        print()

        return True

    except Exception as erro:
        print("⚠️ Não foi possível configurar o microfone.")
        print("Erro:", erro)
        print()

        return False


def ouvir():
    print()
    print("🎤 J.A.R.B.A.S. está ouvindo...")
    print(f"Fale durante {DURACAO_GRAVACAO} segundos.")

    audio = sd.rec(
        int(DURACAO_GRAVACAO * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype="int16"
    )

    sd.wait()

    print("🎤 Gravação encerrada.")
    print("Áudio capturado com sucesso!")

    return audio


def salvar_audio(audio):
    with wave.open(ARQUIVO_AUDIO, "wb") as arquivo:
        arquivo.setnchannels(1)
        arquivo.setsampwidth(2)
        arquivo.setframerate(SAMPLE_RATE)
        arquivo.writeframes(audio.tobytes())


def transcrever(audio):
    salvar_audio(audio)

    print("🧠 Transcrevendo...")

    with open(ARQUIVO_AUDIO, "rb") as arquivo:
        transcricao = client.audio.transcriptions.create(
            model="whisper-1",
            file=arquivo
        )

    return transcricao.text


def obter_comando():
    entrada = input(
        "Digite um comando (ou pressione ENTER para falar): "
    )

    if entrada.strip() == "":
        audio = ouvir()

        comando = transcrever(audio)

        print("📝 Você disse:", comando)
        print()

        return comando

    return entrada


def enviar_para_jarbas(comando):
    historico.append({
        "role": "user",
        "content": comando
    })

    response = client.responses.create(
        model="gpt-5.6-luna",
        input=historico
    )

    resposta = response.output_text

    historico.append({
        "role": "assistant",
        "content": resposta
    })

    return resposta


print("==============================")
print("        J.A.R.B.A.S.")
print("==============================")
print()
print("Sistema iniciado.")
print()

if configurar_microfone():
    print("J.A.R.B.A.S. online.")
else:
    print("⚠️ J.A.R.B.A.S. iniciou sem microfone configurado.")

print()


while True:

    comando = obter_comando()

    if comando.lower().strip() == "sair":
        print("J.A.R.B.A.S. encerrando...")
        break

    resposta = enviar_para_jarbas(comando)

    print("J.A.R.B.A.S.:", resposta)
    print()