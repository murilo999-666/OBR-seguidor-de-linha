# CLAUDE.md — Robô 4 (Visão, Raspberry Pi 5)

Contexto para o Claude continuar este projeto sem refazer o que já foi decidido.

## O que é
O robô de visão computacional do Murilo e da dupla para a OBR 2026 (Resgate, Nível 2), se eles comprarem o Raspberry Pi. É o Robô 3 inteiro + andar do Pi 5 (cooler ativo) + câmera OV5647 160° + step-down de 5 A só para o Pi + LiPo 2S 2200 mAh. O Pi (Python/OpenCV) decide; o ESP32-S3 executa (motores, sensores, garra) e para tudo se o Pi calar 300 ms.

## Arquivos que mandam
- `especificacao.py` importa a do Robô 3 (`copy.deepcopy`) e troca/acrescenta: alimentação, arquitetura, notas, materiais (sem a LiPo pequena, com Pi, câmera, cabos, XL4005, LiPo 2200), cálculos (`CALC["pi"]`). Mudou o Robô 3, gere o 4.
- `3d/gerar_robo4.py` usa `R3.montar(..., com_pi=True, lipo=LIPO_R4)` e acrescenta andar, colunas, Pi, botão/chave no andar, cunha e câmera; confere câmera x garra.

## Decisões (não desfazer sem motivo)
- **Pi 5, não Pi 4:** mais barato (RoboCore set/2026: 2 GB R$ 914,90 contra R$ 949,90 do Pi 4) e 2 a 3x mais rápido. Pi 4 da escola serve (furos iguais, cabo de câmera comum).
- **Câmera no canto dianteiro esquerdo** (x = −60), por fora do braço da garra: entre os braços ela ficaria no caminho da barra do U. Lente em (−60, 74, 92), 40° para baixo. Recuada de 82 para 74 depois de modelar a lente real de 18 mm: o raio de giro tinha passado de 115 mm.
- **Modelo da câmera = desenho da Seeed (HBV-RPI1509B-160 V11):** placa 25 x 24, lente a 8,5 mm da borda oposta ao conector, furos Ø2,2 a 21 x 13,5 mm, conector FPC do lado da lente.
- **Step-down do Pi = XL4005** (entrada 5-32 V). O XL4015 pede 8-36 V e a LiPo 2S fica abaixo de 8 V quase a rodada toda.
- S3 alimentado pelo USB do Pi; o step-down não liga no pino 5V do S3.
- Botão e chave no andar do Pi (visíveis); borne de 5 V da placa ilhada vazio.
- Imagem da garra soltando: vítima viva no triângulo verde.

## Pendências
- Comprar/pedir o Pi (e decidir 2 GB ou 4 GB; 2 GB basta para OpenCV sem rede neural).
- CONFERIR a câmera comprada (furos e posição da lente variam entre fabricantes).
- Mesmo AMBÍGUO do Robô 3 sobre a QTR-8A (aqui ela é reserva).
- Nada impresso nem testado.

## Regras de trabalho
- ESP32: sketch da **Arduino IDE** (core esp32 3.x), nunca PlatformIO. Pi: Python 3 + OpenCV + Picamera2.
- O código é da dupla (regra da OBR); reconhecimento feito por eles (sem modelo pronto de terceiros).
- Separar obrigatório de opcional e justificar com número.
