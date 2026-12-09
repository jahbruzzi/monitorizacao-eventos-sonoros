
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write

FREQUENCIA = 16000
DURACAO = 8
DISPOSITIVO = 1

print("A gravar durante 8 segundos...")
print("Fala ou bate palmas perto do microfone!")

audio = sd.rec(
    int(DURACAO * FREQUENCIA),
    samplerate=FREQUENCIA,
    channels=1,
    dtype="int16",
    device=DISPOSITIVO
)

sd.wait()

audio = audio.flatten()

write("teste_entrada.wav", FREQUENCIA, audio)

# Análise em blocos de 20 ms
blocos = audio[:len(audio) // 320 * 320].reshape(-1, 320)

rms = np.sqrt(np.mean(blocos.astype(float) ** 2, axis=1))
pico = np.max(np.abs(blocos))

print("\n===== RESULTADO DA ENTRADA DE SOM =====")
print("Amostras captadas:", len(audio))
print("Duração:", DURACAO, "segundos")
print("RMS máximo:", round(float(np.max(rms)), 2))
print("Pico máximo:", int(pico))
print("Ficheiro guardado: teste_entrada.wav")
