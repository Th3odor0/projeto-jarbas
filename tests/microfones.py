import sounddevice as sd


print("==============================")
print("   MICROFONES DISPONÍVEIS")
print("==============================")
print()

dispositivos = sd.query_devices()

microfones = []

for indice, dispositivo in enumerate(dispositivos):
    if dispositivo["max_input_channels"] > 0:
        microfones.append((indice, dispositivo))

for numero, (indice, dispositivo) in enumerate(microfones, start=1):
    print(f"[{numero}] {dispositivo['name']}")
    print(f"    Índice do sistema: {indice}")
    print()

if not microfones:
    print("Nenhum microfone foi encontrado.")
else:
    escolha = input("Digite o número do microfone que deseja testar: ")

    try:
        escolha = int(escolha)

        if escolha < 1 or escolha > len(microfones):
            print("Opção inválida.")

        else:
            indice, dispositivo = microfones[escolha - 1]

            print()
            print(f"Microfone selecionado: {dispositivo['name']}")
            print(f"Índice: {indice}")
            print()
            print("🎤 Preparando...")
            
            sd.default.device = indice

            print("🎤 MICROFONE ATIVO!")
            print("Fale durante 5 segundos.")

            audio = sd.rec(
                int(5 * 44100),
                samplerate=44100,
                channels=1,
                dtype="int16"
            )

            sd.wait()

            print()
            print("🎤 Gravação encerrada.")
            print("Áudio capturado com sucesso!")

    except ValueError:
        print("Digite apenas o número da opção.")