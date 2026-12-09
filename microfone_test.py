
import sounddevice as sd
import numpy as np
from scipy.io.wavfile import write

DISPOSITIVO = 1
FREQUENCIA = 16000
DURACAO = 5

# Confirmar se o dispositivo suporta o formato pretendido
try:
    sd.check_input_settings(
        device=DISPOSITIVO,
        channels=1,
        samplerate=FREQUENCIA,
        dtype="int16"
    )

    print("Dispositivo validado!")
    print("A gravar durante 5 segundos...")
    print("Fala para o microfone ou bate palmas.")

    audio = sd.rec(
        int(DURACAO * FREQUENCIA),
        samplerate=FREQUENCIA,
        channels=1,
        dtype="int16",
        device=DISPOSITIVO
    )

    sd.wait()

    # Calcular nível RMS
    audio_float = audio.astype(np.float32)
    rms = np.sqrt(np.mean(audio_float ** 2))

    print("\nGravação concluída!")
    print(f"Nível RMS: {rms:.2f}")

    write("microfone_test.wav", FREQUENCIA, audio)

    print("Ficheiro gravado: microfone_test.wav")

except Exception as erro:
    print("Erro durante o teste:")
    print(erro)
