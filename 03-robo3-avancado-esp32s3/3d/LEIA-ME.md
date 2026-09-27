# 3D do Robô 3

| Pasta / arquivo | O que é |
|---|---|
| `imprimir/` | as 14 peças em STL, já deitadas na posição de impressão (`_x4` = quantas imprimir) |
| `montagem/robo3_montado.glb` | robô inteiro colorido (abre no Visualizador 3D do Windows e no site) |
| `montagem/robo3_montado.stl` | robô inteiro num STL só |
| `montagem/robo3_pecas.json` | lista das peças com passo da montagem (usada pelo site) |
| `conferencia.json` | tamanho, massa, centro de massa, raio de giro, peças fechadas e interferências |
| `gerar_robo3.py` | o gerador (o Robô 4 importa este arquivo e acrescenta o andar do Pi e a câmera) |

## Como imprimir

PLA, bico 0,4 mm, camada 0,2 mm, **4 paredes**, 25 % de preenchimento (giroide), mesa a 60 °C.

| Peça | Qtd | Tamanho na mesa (mm) | Massa | Orientação | Suporte |
|---|---|---|---|---|---|
| R3-01 Placa base | 1 | 118 x 185 x 8 | 58 g | de cabeça para baixo | não |
| R3-02 Presilha do N20 | 4 | 29 x 23 x 2 | 2 g | face de baixo na mesa | não |
| R3-03 Bloco de sensores | 1 | 82 x 44 x 24 | 18 g | fundo na mesa | não |
| R3-04 Suporte do laser do lado | 1 | 14 x 26 x 22 | 3 g | aba na mesa | não |
| R3-05 Tampo | 1 | 114 x 195 x 8 | 55 g | face de baixo na mesa | não |
| R3-06 Suporte do servo de elevação | 1 | 20 x 40 x 14 | 3 g | deitado | não |
| R3-07 Mancal do braço | 1 | 22 x 26 x 10 | 2 g | deitado | não |
| R3-08 Garra: braço em U | 1 | 94 x 53 x 32 | 13 g | plano do U na mesa | **só embaixo da plataforma do servo** |
| R3-09 Mordente esquerdo | 1 | 30 x 58 x 26 | 5 g | engrenagem na mesa | não |
| R3-10 Mordente direito | 1 | 30 x 58 x 26 | 5 g | engrenagem na mesa | não |
| R3-11 Suporte do ultrassom | 1 | 52 x 28 x 14 | 5 g | face da frente na mesa | não |
| R3-12 Coluna | 4 | 9 x 9 x 32 | 2 g | em pé | não |
| R3-13 Alça | 1 | 106 x 48 x 12 | 10 g | deitada | não |
| R3-14 Suporte do sensor de cor da frente | 1 | 24 x 26 x 14 | 2 g | face da frente na mesa | não |

Total ~192 g de PLA. As engrenagens (módulo 1, 20 dentes) saem bem com 0,2 mm; se pularem dente, imprima os mordentes com 0,12 mm.

## Cotas para CONFERIR com paquímetro

| O quê | Valor no projeto | Onde muda |
|---|---|---|
| LiPo 2S de vocês | 72 x 35 x 18 mm, 85 g (1300 mAh típica) | `LIPO` |
| Barra QTR-8A (clone) | passo de 7 mm; furos M2 a ±29 mm | `componentes.qtr8a_clone` e furos em `bloco_sensores()` |
| ESP32-S3-DevKitC-1 | fileiras a 22,86 mm (desenho oficial da Espressif) | `componentes.esp32_s3_devkitc1` |
| Módulo VL53L0X | furos M2 a 19 mm | `suporte_laser_lado()` |
| Módulo TCS34725 | 20,4 x 20,4 mm | `suporte_cor_frente()` |
| Roda de 43 mm | 19 mm de largura | `L_RODA` |
| Folga do berço do N20 | 0,3 mm | `FOLGA` em `05-comum/cad/pecas_comuns.py` |

## Gerar de novo

```
cd 03-robo3-avancado-esp32s3/3d
python gerar_robo3.py            (tudo: STL, GLB, conferências e imagens)
python gerar_robo3.py --rapido   (sem imagens)
```

Mudou algo aqui? **Rode também o gerador do Robô 4**, que usa esta base. Depois, `python ../../05-comum/gerar_documentos.py 3` (e 4) para os cálculos pegarem a massa nova.

## Coordenadas

X para a direita, Y para a frente, Z para cima, chão em Z = 0, origem no centro (eixos em Y = ±45). Cadeia de alturas: eixo (21,5) → topo do N20 → placa base (26,8 a 29,8) → colunas de 32 → tampo (61,8 a 64,8) → placa ilhada e garra (eixo do braço a 78). O para-choque fica na frente do bloco (Y = 92); o laser da frente a 18 mm do chão.
