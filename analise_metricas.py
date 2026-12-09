
import pandas as pd

ficheiro = "metricas_no2_teste.csv"

dados = pd.read_csv(ficheiro)

print("\n=====NÓ 2 - RECETOR UDP
A aguardar dados na porta 5005...
Timeout de comunicação: 100 ms
Prima Ctrl+C para terminar.

Traceback (most recent call last):
  File "F:\EDUCAÇÃO\UMAIA\DISCIPLINAS\SISTEMAS DISTRIBUÍDOS EM TEMPO REAL\PYTHON FOLDER\no2_recetor.py", line 35, in <module>
    sock.bind((IP, PORTA))
    ~~~~~~~~~^^^^^^^^^^^^^
OSError: [WinError 10048] Normalmente só é permitido uma utilização de cada endereço de socket (protocolo/endereço de rede/porta) ANÁLISE TEMPORAL DO NÓ 2 =====\n")

print("Número de blocos analisados:", len(dados))

# Estatísticas do tempo de execução
execucao = dados["execution_time_us"]

print("\nTEMPO DE EXECUÇÃO T3 (microsegundos)")
print(f"Média: {execucao.mean():.2f}")
print(f"P95:   {execucao.quantile(0.95):.2f}")
print(f"P99:   {execucao.quantile(0.99):.2f}")
print(f"Máximo observado: {execucao.max():.2f}")

# Estatísticas do tempo de resposta
resposta = dados["response_time_us"]

print("\nTEMPO DE RESPOSTA OBSERVADO (microsegundos)")
print(f"Média: {resposta.mean():.2f}")
print(f"P95:   {resposta.quantile(0.95):.2f}")
print(f"P99:   {resposta.quantile(0.99):.2f}")
print(f"Máximo observado: {resposta.max():.2f}")

# Cumprimento do deadline
deadline = dados["deadline_missed"].astype(str).str.lower().isin(
    ["true", "1"]
)

incumprimentos = deadline.sum()
percentagem = deadline.mean() * 100

print("\nCUMPRIMENTO DO DEADLINE T3")
print("Deadline: 1000 microsegundos")
print("Incumprimentos:", incumprimentos)
print(f"Percentagem de incumprimentos: {percentagem:.2f}%")

# Perdas de pacotes
perdidos = int(dados["total_lost"].max())
print("\nCOMUNICAÇÃO UDP")
print("Blocos recebidos:", len(dados))
print("Blocos perdidos:", perdidos)

print("\n===== FIM DA ANÁLISE =====")
