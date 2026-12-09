
import sounddevice as sd
import socket
import struct
import time

DESTINO_IP = "192.168.1.160"
DESTINO_PORTA = 5005

DISPOSITIVO = 1
FREQUENCIA = 16000
CANAIS = 1

AMOSTRAS_POR_BLOCO = 320
BYTES_POR_BLOCO = 640

CABECALHO = struct.Struct("!IQH8s")
IDENTIFICADOR = b"NO1AUDIO"

sequencia = 0
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

print("NÓ 1 - EMISSOR DE ÁUDIO")
print("Dispositivo: Steinberg UR22")
print("Frequência: 16000 Hz")
print("Blocos: 20 ms")
print("Destino: 127.0.0.1:5005")
print("Prima Ctrl+C para terminar.\n")


def enviar_audio(indata, frames, time_info, status):
    global sequencia

    if status:
        print("Aviso de áudio:", status)

    timestamp = time.time_ns()
    audio = indata.tobytes()

    if len(audio) != BYTES_POR_BLOCO:
        print("Bloco com tamanho inesperado:", len(audio))
        return

    cabecalho = CABECALHO.pack(
        sequencia,
        timestamp,
        len(audio),
        IDENTIFICADOR
    )

    pacote = cabecalho + audio

    try:
        sock.sendto(pacote, (DESTINO_IP, DESTINO_PORTA))
        sequencia = (sequencia + 1) & 0xFFFFFFFF

    except OSError as erro:
        print("Erro UDP:", erro)


try:
    with sd.InputStream(
        device=DISPOSITIVO,
        samplerate=FREQUENCIA,
        channels=CANAIS,
        dtype="int16",
        blocksize=AMOSTRAS_POR_BLOCO,
        callback=enviar_audio
    ):
        print("Transmissão iniciada.")

        while True:
            time.sleep(1)

except KeyboardInterrupt:
    print("\nTransmissão terminada.")

except Exception as erro:
    print("Erro:", erro)

finally:
    sock.close()
