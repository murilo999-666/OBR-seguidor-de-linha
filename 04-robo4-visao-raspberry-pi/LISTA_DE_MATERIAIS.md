# Lista de materiais do Robô 4 - Visão

Gerada a partir de `especificacao.py`. Preço é estimativa de set/2026 para planejar: confira no dia da compra. "Origem" diz de onde a peça vem.

## Controle

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| ESP32-S3-DevKitC-1 (N16R8) | 1 | vocês já têm | - | grave pelo conector 'UART' |
| Placa ilhada 5 x 7 cm | 1 | vocês já têm | - |  |
| Barra de pinos fêmea 1x40 | 2 | comprar | R$ 3,00 | S3 (2x22) e TB6612 (4x8) |

## Tração

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Micromotor N20 6 V 300 rpm | 4 | comprar | R$ 30,00 | os de 100 e 1000 rpm que vocês têm não formam par |
| Roda 43 mm para N20 | 4 | comprar | R$ 10,00 | ou pegar 4 das 20 da lista da escola |
| Ponte H TB6612FNG | 2 | vocês têm 1, falta 1 | R$ 20,00 | comprar 1 (ou pegar 1 das 10 da escola) |

## Sensores

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Barra QTR-8A (8 sensores, passo 7 mm) | 1 | vocês já têm | - | ligar no 3,3 V |
| Sensor de cor TCS34725 | 3 | comprar | R$ 30,00 | 2 no chão + 1 na frente; pegar da escola o que der |
| Laser VL53L0X (GY-VL53L0XV2) | 2 | comprar | R$ 21,00 | R$ 20,90 na Eletrogate (set/2026); laser classe 1 |
| Multiplexador I2C TCA9548A | 1 | comprar | R$ 25,00 | 5 sensores com o mesmo endereço |
| MPU6050 (GY-521) | 1 | kit do governo / escola | - |  |
| Ultrassom HC-SR04 | 1 | kit do governo / escola | - | do kit (vê obstáculo transparente) |

## Garra

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Servo MG90S (braço) | 1 | comprar | R$ 25,00 | engrenagem de metal |
| Servo SG90 (pinça) | 1 | kit do governo / escola | - |  |
| Microchave com alavanca (KW11) | 1 | comprar | R$ 3,00 |  |
| Fita de cobre adesiva 10 mm | 1 | comprar | R$ 15,00 | 1 tira em cada mordente, na altura do centro da bola: a vítima prata liga uma na outra, a preta não |

## Energia

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Step-down 5 V 3 A | 1 | vocês já têm | - | ajustar 5,0 V antes de ligar |
| Carregador de LiPo com balanceador | 1 | vocês já têm | - | LiPo só carrega com balanceador |
| Saco antichama para LiPo | 1 | opcional | R$ 20,00 | o manual recomenda saco de segurança no transporte (p. 14); se vocês ainda não têm |
| LiPo 2S 2200 mAh (25C ou mais) | 1 | comprar | R$ 120,00 | a de vocês serve para testar, mas dura pouco com o Pi |
| Step-down 5 A com XL4005 (para o Pi) | 1 | comprar | R$ 30,00 | entrada de 5 a 32 V; NÃO o XL4015 (pede 8 V ou mais, e a LiPo 2S fica abaixo disso) |
| Cabo USB-C macho com fios soltos (pigtail) | 1 | comprar | R$ 15,00 | step-down -> USB-C do Pi |

## Passivos

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Resistores 1k (2), 2k2, 10k, 22k | 5 | kit do governo / escola | - | divisores do ECHO e da bateria; base do transistor |
| Transistor NPN BC337 (ou BC547) | 1 | comprar | R$ 0,50 | liga o buzzer; pinagem C-B-E (o 2N2222 é E-B-C) |

## Interface

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Botão de pulso 16 mm | 1 | comprar | R$ 6,00 | INICIAR |
| Chave KCD11 | 1 | comprar | R$ 2,00 |  |
| Buzzer ativo 5 V | 1 | kit do governo / escola | - |  |

## Fixação

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Parafusos M3 e M2 (kit) | 1 | comprar | R$ 20,00 |  |
| Espaçadores M2,5 x 6 mm + parafusos | 4 | comprar | R$ 4,00 | Pi no andar |

## Impressão

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Filamento PLA | 200 g | kit do governo / escola | R$ 100,00 | ~200 g (preço por kg) |

## Visão

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Raspberry Pi 5 (2 GB ou 4 GB) | 1 | comprar | R$ 915,00 | RoboCore set/2026: 2 GB R$ 914,90, 4 GB R$ 1.574,90 (esgotados); ou um Pi 4 4 GB da escola |
| Cooler ativo oficial do Pi 5 | 1 | comprar | R$ 49,90 | RoboCore R$ 49,90; sem ele o Pi 5 reduz o clock |
| Cartão microSD 32 GB A1/A2 | 1 | comprar | R$ 40,00 |  |
| Câmera OV5647 grande-angular 160° | 1 | comprar | R$ 90,00 | a Rev 1.3 comum (R$ 49,90) tem lente de ~54°: estreita demais |
| Cabo flat de câmera para Pi 5 (22 -> 15 vias, 200 mm) | 1 | comprar | R$ 15,00 | o Pi 5 usa o conector estreito |

## Fiação

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Cabo USB-A -> USB-C curto (20 cm) | 1 | comprar | R$ 15,00 | Pi -> ESP32-S3 |

## Quanto sai

- **Para comprar agora:** R$ 1.720,40 (itens marcados "comprar"; o que vier da escola ou do kit não entra na conta).
- **Opcional:** R$ 20,00.
- **A mais em relação ao Robô 3:** R$ 1.305,90 (quem já montou o Robô 3 compra só o Pi, a câmera, o step-down de 5 A, a LiPo maior e os cabos). Com um Pi 4 emprestado da escola, tire o preço do Pi 5 dessa conta.
