# Lista de materiais do Robô 5 - Inicial

Gerada a partir de `especificacao.py`. Preço é estimativa de set/2026 para planejar: confira no dia da compra. "Origem" diz de onde a peça vem.

## Controle

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| ESP32-S3-DevKitC-1 (N16R8 ou N8R8) | 1 | vocês já têm | - | fileiras a 22,86 mm; outra placa S3 serve, mas mude os pinos e o berço |
| Placa ilhada 7 x 9 cm | 1 | comprar | R$ 6,00 | ou protoboard só para a bancada |
| Barra de pinos fêmea 1x40 | 2 | comprar | R$ 3,00 | para ESP32-S3 (2x22) e TB6612 (2x8) |
| Barra de pinos macho 1x40 | 1 | comprar | R$ 2,00 | conectores dos sensores na placa |
| Borne KF301 2 vias | 4 | comprar | R$ 1,50 | 5 V, bateria dos motores, motores |

## Tração

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Micromotor N20 12 V 200 rpm | 2 | vocês já têm | - | dados elétricos do anúncio: CONFERIR (ver CALCULOS.md) |
| Roda 43 mm para N20 (furo D 3 mm) | 2 | conferir | R$ 12,00 | o chassi foi feito para 43 x 19 mm; outra roda: mude R_RODA no gerador |
| Ponte H TB6612FNG | 1 | vocês já têm | - | 1,2 A por canal, 3,2 A de pico |
| Roda boba: rodízio giratório de 1" (o dos kits de chassi 2WD) | 1 | vocês já têm | - | apoio da frente, em cima da ponta da base com o calço R5-10. MEDIR altura, furos e desvio do garfo antes de imprimir (3d/LEIA-ME.md) |

## Sensores

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Módulo TCRT5000 com saída AO | 5 | vocês já têm | - | placa 32 x 14 mm: MEDIR antes de imprimir o berço |
| Sensor de cor TCS34725 | 2 | vocês já têm | - | esquerdo e direito, um em cada I2C |
| MPU6050 (GY-521) | 1 | vocês já têm | - | giro para virar 90° e 180° certinho e andar reto no gap |
| Ultrassom HC-SR04 | 2 | vocês já têm | - | frente (obstáculo) e lado direito (contornar) |

## Energia

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Bateria 18650 Li-ion | 5 | conferir | R$ 25,00 | 3 para os motores + 2 para a eletrônica; todas iguais |
| Suporte 3x 18650 lado a lado (3S) | 1 | conferir | R$ 12,00 | 77 x 60 x 21 mm: CONFERIR |
| Suporte 2x 18650 lado a lado (2S) | 1 | conferir | R$ 9,00 | 77 x 41 x 21 mm: CONFERIR |
| Regulador 5 V (step-down LM2596 ou MP1584) | 1 | vocês já têm | - | step-down; um 7805 linear NÃO serve com 2S (precisa de 7 V na entrada): ver CALCULOS.md |
| Chave liga/desliga de 2 polos (DPDT), ex. KCD1 6 terminais | 1 | comprar | R$ 4,00 | a regra deixa no máximo UMA chave de energia (p. 14): a de 2 polos corta as duas baterias com uma alavanca |
| Carregador de 18650 | 1 | conferir | R$ 35,00 | as células saem do suporte para carregar |

## Passivos

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Resistor 1 kΩ | 2 | comprar | R$ 0,10 | divisores dos ECHO |
| Resistor 2,2 kΩ | 2 | comprar | R$ 0,10 | divisores dos ECHO |
| Resistor 47 kΩ | 1 | comprar | R$ 0,10 | divisor da bateria dos motores (opcional) |
| Resistor 10 kΩ | 1 | comprar | R$ 0,10 | divisor da bateria dos motores (opcional) |

## Interface

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Botão de pulso de painel 16 mm | 1 | comprar | R$ 6,00 | obrigatório (botão único de iniciar, p. 14); um botão táctil grande também serve |

## Fiação

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Fio 26 AWG (sinal) e 22 AWG (potência) | 1 | conferir | - |  |

## Fixação

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Parafuso M3 cabeça panela (8, 10 e 12 mm) | 28 | comprar | R$ 0,30 | 16 x 8 mm (colunas embaixo e as de trás em cima, placa ilhada, suporte do lado, roda boba), 8 x 10 mm (presilhas, ultrassom da frente, alça), 4 x 12 mm (bloco). NENHUM vai nos sensores |
| Parafuso M3 x 8 cabeça chata (escareada) | 2 | comprar | R$ 0,30 | topo das colunas da frente: fica rente ao tampo, embaixo dos suportes das baterias |
| Arruela lisa M3 | 4 | comprar | R$ 0,10 | embaixo da cabeça dos parafusos da roda boba: o furo da chapa dela tem 4 a 5 mm |
| Fita dupla-face de espuma ou velcro | 1 | conferir | R$ 0,00 | prende os suportes das baterias na bandeja do tampo (a borda da bandeja segura de lado) |

## Impressão

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Filamento PLA | 150 g | conferir | R$ 100,00 | ~150 g no modo econômico (preço por kg) |

## Opcional (depois)

| Item | Qtd | Origem | Preço unit. (estim.) | Observação |
|---|---|---|---|---|
| Capacitor eletrolítico 470 µF 25 V | 1 | opcional | R$ 1,50 | no VM da TB6612, se o ESP32 reiniciar quando os motores arrancam (com baterias separadas, difícil) |
| Multiplexador I2C TCA9548A | 1 | opcional | R$ 25,00 | para um 3º TCS34725 (cor do triângulo no resgate) sem trocar pinos |
| Par de rodas 60 a 70 mm para eixo D de 3 mm | 1 | opcional | - | só se a arena tiver lombada de borda reta acima de 6 mm: a de 43 mm sobe degrau reto até ~6 mm (com μ = 1); a de 70 mm, até ~10. Mude R_RODA no gerador e refaça a rampa no CALCULOS |

## Quanto sai

- **Para comprar agora:** R$ 40,00 (itens marcados "comprar"; o que vier da escola ou do kit não entra na conta).
- **Opcional:** R$ 26,50.
