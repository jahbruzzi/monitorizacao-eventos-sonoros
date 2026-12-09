
import numpy as np
import time

LIMIAR_SILENCIO = 100
LIMIAR_PALMA_RMS = 1000
LIMIAR_PALMA_PICO = 7000

def classificar_bloco(audio_bytes):
    inicio = time.perf_counter_ns()

    audio = np.frombuffer(audio_bytes, dtype=np.int16)

    if len(audio) != 320:
        raise ValueError("Bloco de áudio inválido")

    bloco = audio.astype(np.float32)

    rms = float(np.sqrt(np.mean(bloco ** 2)))
    pico = int(np.max(np.abs(bloco.astype(np.int32))))

    if rms < LIMIAR_SILENCIO:
        evento = "SILENCIO"
    elif rms > LIMIAR_PALMA_RMS and pico > LIMIAR_PALMA_PICO:
        evento = "POSSIVEL_PALMA"
    else:
        evento = "RUIDO"

    fim = time.perf_counter_ns()
    tempo_us = (fim - inicio) / 1000

    return evento, rms, pico, tempo_us
