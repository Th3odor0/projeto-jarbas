import os
import wave


# ==============================
# CONFIGURAÇÕES
# ==============================

PASTA = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "wakeword_data",
    "positive"
)


# ==============================
# INÍCIO
# ==============================

print("==============================")
print("  VERIFICAÇÃO DO WAKE WORD")
print("==============================")
print()

print(f"📁 Pasta: {PASTA}")
print()


arquivos = sorted(
    [
        arquivo
        for arquivo in os.listdir(PASTA)
        if arquivo.lower().endswith(".wav")
    ]
)


print(f"🎙️ Gravações encontradas: {len(arquivos)}")
print()


validos = 0
problemas = 0

duracoes = []


for arquivo in arquivos:

    caminho = os.path.join(PASTA, arquivo)

    try:

        with wave.open(caminho, "rb") as audio:

            canais = audio.getnchannels()
            taxa = audio.getframerate()
            frames = audio.getnframes()
            largura = audio.getsampwidth()

            duracao = frames / taxa

            duracoes.append(duracao)

            erros = []

            if canais != 1:
                erros.append(f"{canais} canais")

            if taxa != 16000:
                erros.append(f"{taxa} Hz")

            if largura != 2:
                erros.append(f"{largura * 8} bits")

            if duracao < 1.5 or duracao > 2.5:
                erros.append(f"{duracao:.2f}s")

            if erros:

                print(
                    f"⚠️ {arquivo} → "
                    + ", ".join(erros)
                )

                problemas += 1

            else:

                print(
                    f"✅ {arquivo} → "
                    f"{duracao:.2f}s | "
                    f"{taxa} Hz | "
                    f"{canais} canal"
                )

                validos += 1

    except Exception as erro:

        print(f"❌ {arquivo} → erro: {erro}")

        problemas += 1


# ==============================
# RESULTADO
# ==============================

print()
print("==============================")
print("        RESULTADO")
print("==============================")
print()

print(f"🎙️ Total: {len(arquivos)}")
print(f"✅ Válidos: {validos}")
print(f"⚠️ Com problemas: {problemas}")
print()


if duracoes:

    media = sum(duracoes) / len(duracoes)

    print("⏱️ Duração:")
    print(f"   Média:  {media:.2f}s")
    print(f"   Menor:  {min(duracoes):.2f}s")
    print(f"   Maior:  {max(duracoes):.2f}s")
    print()


if len(arquivos) == 30 and problemas == 0:

    print("🟢 TODAS AS 30 GRAVAÇÕES ESTÃO OK!")

    print()
    print("As gravações positivas estão prontas.")


elif len(arquivos) == 0:

    print("🔴 Nenhuma gravação encontrada.")

else:

    print("🟡 ATENÇÃO!")

    print("Existem gravações que precisam ser verificadas.")


print()