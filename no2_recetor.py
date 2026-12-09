
import socket
import struct
import time
import csv
import os
import numpy as np

from classificador_audio import classificar_bloco

# CONFIGURAÇÃO
IP = "0.0.0.0"
PORTA = 5005

TAMANHO_BLOCO = 640
DEADLINE_T3_US = 1000
DEADLINE_T4_US = 80000
TIMEOUT_COMUNICACAO_MS = 100

ID_ESPERADO = b"NO1AUDIO"
FORMATO = "!IQH8s"
TAMANHO_CABECALHO = struct.calcsize(FORMATO)

FICHEIRO_T3 = "metricas_no2_teste.csv"
FICHEIRO_T4 = "metricas_t4_teste.csv"

# CONTADORES E MEDIÇÕES
total_recebidos = 0
total_invalidos = 0
total_perdidos = 0
ultima_sequencia = None
ultimo_pacote_valido_ns = None
modo_degradado = False

tempos_t3 = []
tempos_t4 = []
tempos_resposta = []

incumprimentos_t3 = 0
incumprimentos_t4 = 0

# CRIAR SOCKET
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

try:
    sock.bind((IP, PORTA))
except OSError as erro:
    print(f"ERRO: Não foi possível abrir a porta {PORTA}.")
    print("Verifica se já existe outro Nó 2 em execução.")
    print(erro)
    sock.close()
    raise SystemExit

sock.settimeout(0.02)

print("\n====================================")
print("NÓ 2 - RECETOR E CLASSIFICADOR UDP")
print("====================================")
print(f"Porta: {PORTA}")
print(f"Deadline T3: {DEADLINE_T3_US} us")
print(f"Deadline T4: {DEADLINE_T4_US} us")
print(f"Timeout comunicação: {TIMEOUT_COMUNICACAO_MS} ms")
print("\nÀ espera do Nó 1...")
print("Os resultados serão apresentados ao terminar.")
print("Carrega Ctrl+C para terminar.\n")

try:
    with open(FICHEIRO_T3, "w", newline="", encoding="utf-8") as f3, \
         open(FICHEIRO_T4, "w", newline="", encoding="utf-8") as f4:

        csv_t3 = csv.writer(f3)
        csv_t4 = csv.writer(f4)

        csv_t3.writerow([
            "sequence_id",
            "execution_time_us",
            "response_time_us",
            "deadline_us",
            "deadline_missed",
            "total_lost",
            "payload_bytes"
        ])

        csv_t4.writerow([
            "sequence_id",
            "event",
            "rms",
            "peak",
            "execution_time_us",
            "deadline_us",
            "deadline_missed"
        ])

        while True:
            try:
                dados, endereco = sock.recvfrom(2048)

            except socket.timeout:
                if ultimo_pacote_valido_ns is not None:
                    silencio_ms = (
                        time.perf_counter_ns() -
                        ultimo_pacote_valido_ns
                    ) / 1_000_000

                    if silencio_ms >= TIMEOUT_COMUNICACAO_MS:
                        if not modo_degradado:
                            print(
                                "\nMODO DEGRADADO: "
                                "sem comunicação há 100 ms"
                            )
                            modo_degradado = True
                continue

            inicio_t3 = time.perf_counter_ns()

            if len(dados) < TAMANHO_CABECALHO:
                total_invalidos += 1
                continue

            try:
                sequencia, timestamp, tamanho, identificador = (
                    struct.unpack(
                        FORMATO,
                        dados[:TAMANHO_CABECALHO]
                    )
                )
            except struct.error:
                total_invalidos += 1
                continue

            audio_bytes = dados[TAMANHO_CABECALHO:]

            if (
                identificador != ID_ESPERADO
                or tamanho != TAMANHO_BLOCO
                or len(audio_bytes) != TAMANHO_BLOCO
            ):
                total_invalidos += 1
                continue

            # CONTAGEM DE PACOTES PERDIDOS
            if ultima_sequencia is not None:
                diferenca = (
                    sequencia - ultima_sequencia
                ) & 0xFFFFFFFF

                if diferenca > 1:
                    total_perdidos += diferenca - 1

            ultima_sequencia = sequencia
            ultimo_pacote_valido_ns = time.perf_counter_ns()

            if modo_degradado:
                print("\nCOMUNICAÇÃO RESTABELECIDA.")
                modo_degradado = False

            # MEDIÇÃO T3
            fim_t3 = time.perf_counter_ns()

            tempo_t3_us = (fim_t3 - inicio_t3) / 1000
            tempo_resposta_us = (time.time_ns() - timestamp) / 1000

            falhou_t3 = tempo_t3_us > DEADLINE_T3_US

            if falhou_t3:
                incumprimentos_t3 += 1

            total_recebidos += 1
            tempos_t3.append(tempo_t3_us)
            tempos_resposta.append(tempo_resposta_us)

            csv_t3.writerow([
                sequencia,
                round(tempo_t3_us, 3),
                round(tempo_resposta_us, 3),
                DEADLINE_T3_US,
                int(falhou_t3),
                total_perdidos,
                len(audio_bytes)
            ])

            f3.flush()

            # MEDIÇÃO T4
            try:
                evento, rms, pico, tempo_t4_us = (
                    classificar_bloco(audio_bytes)
                )
            except Exception as erro:
                print(f"\nErro na classificação: {erro}")
                continue

            falhou_t4 = tempo_t4_us > DEADLINE_T4_US

            if falhou_t4:
                incumprimentos_t4 += 1

            tempos_t4.append(tempo_t4_us)

            csv_t4.writerow([
                sequencia,
                evento,
                round(rms, 2),
                pico,
                round(tempo_t4_us, 3),
                DEADLINE_T4_US,
                int(falhou_t4)
            ])

            f4.flush()

            # MOSTRAR PROGRESSO
            if total_recebidos == 1 or total_recebidos % 50 == 0:
                print(
                    f"Recebidos: {total_recebidos} | "
                    f"Perdidos: {total_perdidos} | "
                    f"Inválidos: {total_invalidos} | "
                    f"Evento: {evento} | "
                    f"T3: {tempo_t3_us:.2f} us | "
                    f"T4: {tempo_t4_us:.2f} us"
                )

except KeyboardInterrupt:
    print("\n\nTESTE TERMINADO.")

finally:
    sock.close()

# RESUMO FINAL
print("\n====================================")
print("RESULTADOS DO TESTE")
print("====================================")

print(f"Pacotes recebidos: {total_recebidos}")
print(f"Pacotes perdidos: {total_perdidos}")
print(f"Pacotes inválidos: {total_invalidos}")

if tempos_t3:

    print("\nT3 - RECEÇÃO E VALIDAÇÃO")
    print(f"Média: {np.mean(tempos_t3):.2f} us")
    print(f"P95: {np.percentile(tempos_t3, 95):.2f} us")
    print(f"P99: {np.percentile(tempos_t3, 99):.2f} us")
    print(f"Máximo: {np.max(tempos_t3):.2f} us")
    print(f"Incumprimentos de 1 ms: {incumprimentos_t3}")

    print("\nRESPOSTA OBSERVADA DESDE O NÓ 1")
    print(f"Média: {np.mean(tempos_resposta):.2f} us")
    print(f"P95: {np.percentile(tempos_resposta, 95):.2f} us")
    print(f"Máximo: {np.max(tempos_resposta):.2f} us")

    print("\nT4 - CLASSIFICAÇÃO")
    print(f"Média: {np.mean(tempos_t4):.2f} us")
    print(f"P95: {np.percentile(tempos_t4, 95):.2f} us")
    print(f"P99: {np.percentile(tempos_t4, 99):.2f} us")
    print(f"Máximo: {np.max(tempos_t4):.2f} us")
    print(f"Incumprimentos de 80 ms: {incumprimentos_t4}")

else:
    print("\nATENÇÃO: Não foram recebidos pacotes válidos.")

print("\nFICHEIROS CSV:")
print(os.path.abspath(FICHEIRO_T3))
print(os.path.abspath(FICHEIRO_T4))
print("\n====================================")
