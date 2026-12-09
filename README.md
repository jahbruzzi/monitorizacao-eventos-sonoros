# Sistema distribuído de monitorização de eventos sonoros

## Objetivo
Desenvolvimento de um sistema distribuído que recolhe áudio num computador e envia blocos de som através de UDP para outro computador, onde são classificados.

## Arquitetura
- Nó 1 — emissor: recolhe áudio através do microfone e envia os blocos.
- Nó 2 — recetor: recebe os blocos, classifica os eventos e regista métricas.

## Comunicação
- Protocolo: UDP.
- Endereço do recetor: 192.168.1.160
- Porta: 5005.
- Áudio: mono, PCM 16-bit, 16 kHz.
- Bloco: 320 amostras (20 ms), 640 bytes.

## Classes
- SILENCIO
- POSSIVEL_PALMA
- RUIDO

A classificação utiliza os valores RMS e pico do sinal de áudio.

## Execução
1. Instalar as dependências: `py -m pip install -r requirements.txt`
2. No Nó 2, executar: `py no2_recetor.py`
3. No Nó 1, executar: `py no1_emissor.py`

## Métricas
O recetor regista métricas temporais e resultados da classificação em ficheiros CSV.

## Limitações
A execução é realizada em Windows e Python, sem garantias de tempo real rígido. Os resultados temporais são experimentais e dependem do sistema operativo, equipamento e carga de execução.
