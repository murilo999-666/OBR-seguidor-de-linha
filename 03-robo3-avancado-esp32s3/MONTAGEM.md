# Manual de montagem do Robô 3 — Avançado

Tempo: ~6 h de montagem (com a solda da placa ilhada) + ~11 h de impressão. Em cada imagem, a **peça nova aparece colorida** e o que já foi montado aparece em cinza.

## Antes de começar

**Ferramentas:** chave Phillips pequena, alicate de corte, ferro de solda, multímetro, paquímetro, fita dupla-face de espuma, velcro, cola quente e abraçadeiras de nylon de 2,5 mm.

**Peças impressas** (PLA, camada 0,2 mm, 4 paredes, 25 % de preenchimento). Arquivos em [3d/imprimir/](3d/imprimir/):

| Código | Peça | Qtd | Massa | Como deitar na mesa |
|---|---|---|---|---|
| R3-01 | Placa base | 1 | 58 g | de cabeça para baixo (berços para cima), sem suporte |
| R3-02 | Presilha do N20 | 4 | 2 g | face de baixo na mesa |
| R3-03 | Bloco de sensores (com para-choque) | 1 | 18 g | fundo na mesa, sem suporte |
| R3-04 | Suporte do laser do lado | 1 | 3 g | aba na mesa |
| R3-05 | Tampo | 1 | 55 g | face de baixo na mesa |
| R3-06 | Suporte do servo de elevação | 1 | 3 g | deitado (placa vertical na mesa) |
| R3-07 | Mancal do braço | 1 | 2 g | deitado |
| R3-08 | Garra: braço em U | 1 | 13 g | plano do U na mesa; **suporte só embaixo da plataforma do servo** |
| R3-09 | Garra: mordente esquerdo (com engrenagem) | 1 | 5 g | de ponta-cabeça: engrenagem na mesa, placa em pé |
| R3-10 | Garra: mordente direito (com engrenagem) | 1 | 5 g | de ponta-cabeça: engrenagem na mesa, placa em pé |
| R3-11 | Suporte do ultrassom | 1 | 5 g | face da frente na mesa |
| R3-12 | Coluna | 4 | 2 g | em pé (ou espaçador M3 x 30) |
| R3-13 | Alça | 1 | 10 g | deitada |
| R3-14 | Suporte do sensor de cor da frente | 1 | 2 g | face da frente na mesa |

![Peças para imprimir](imagens/robo3_pecas_para_imprimir.png)

**Teste de encaixe:** imprima a placa base e uma presilha e prenda um N20. Ele tem que ficar justo, sem girar no berço. Imprima também os dois mordentes e veja se as engrenagens giram juntas sem pular dente, antes de imprimir o braço.

## Passo 1 — 4 motores na placa base

![Passo 1](imagens/montagem/robo3_passo_01.png)

1. **Solde os fios nos 4 motores antes**, ~15 cm cada. Marque qual é o + de cada um.
2. Deite cada N20 no berço (eixo para fora) e feche com a presilha (R3-02), **2 parafusos M3 x 10** em cada.
3. Passe os fios pelos furos perto de cada berço.

**Confira:** os 4 eixos na mesma altura. Numa 4x4, um motor torto faz as rodas brigarem.

## Passo 2 — Rodas

![Passo 2](imagens/montagem/robo3_passo_02.png)

Rodas de 43 mm no eixo em D, ~1,5 mm afastadas do berço.

## Passo 3 — Bloco de sensores

![Passo 3](imagens/montagem/robo3_passo_03.png)

1. **Barra QTR-8A** no rebaixo do bloco, com a fileira de pinos virada para trás (longe do para-choque), presa com 2 parafusos M2 nos furos das pontas. Os sensores ficam a ~4 mm do chão (o ideal da QTR é 3 mm, o máximo 6).
2. **2 TCS34725 do chão** nas janelas atrás da barra, LED para baixo.
3. **VL53L0X da frente** atrás da janela do para-choque, a 18 mm do chão (altura da vítima), com o sensor centralizado na janela. Tire o plástico de proteção do sensor, se tiver.
4. Solde e marque os fios de todos antes de fechar.
5. Bloco embaixo da placa base com **3 parafusos M3 x 12** vindos de cima (2 na frente, 1 atrás).

## Passo 4 — Ultrassom, laser do lado e sensor de cor da frente

![Passo 4](imagens/montagem/robo3_passo_04.png)

1. **HC-SR04** no suporte R3-11, na frente da placa base (2 parafusos M3 x 8).
2. **VL53L0X do lado** no suporte em L (R3-04), na borda direita da placa base, olhando para a direita (2 parafusos M3 x 8 na aba, 2 M2 no sensor).
3. **TCS34725 da frente** no suporte R3-14, na borda da frente à esquerda do ultrassom, olhando para a frente (2 parafusos M3 x 8). Com o para-choque encostado na parede do triângulo, ele fica a poucos milímetros dela.

## Passo 5 — LiPo, step-down, giroscópio e multiplexador

![Passo 5](imagens/montagem/robo3_passo_05.png)

1. **LiPo 2S** no meio, presa com velcro ou abraçadeira pelos 4 rasgos. Deixe o conector e o fio de balanceamento acessíveis: a bateria sai para carregar.
2. **Step-down** à esquerda, com fita dupla-face. **Ajuste para 5,0 V com o multímetro antes de ligar qualquer coisa nele.**
3. **MPU6050** no meio, na frente da bateria, com fita dupla-face de espuma (seta Y para a frente).
4. **TCA9548A** à direita, perto dos sensores I2C, com fita dupla-face. Os 5 sensores de mesmo endereço (3 TCS34725 e 2 VL53L0X) ligam nos canais 0 a 4.

## Passo 6 — Colunas e tampo

![Passo 6](imagens/montagem/robo3_passo_06.png)

4 colunas de 32 mm presas por baixo da base com M3 x 8; tampo por cima com mais 4 M3 x 8, depois de passar os fios pelos rasgos.

## Passo 7 — Placa ilhada, botão, chave e buzzer

![Passo 7](imagens/montagem/robo3_passo_07.png)

1. **Solde a placa ilhada 5 x 7** pelo [desenho](eletrica/placa_ilhada.svg): barras fêmea do S3 e das duas TB6612, os 4 resistores dos divisores, os bornes e, **embaixo do S3**, o transistor BC337 deitado e o resistor de 1 kΩ do buzzer.
2. Nas TB6612, **ligue os dois canais juntos** (AIN1 com BIN1, AIN2 com BIN2, AO1 com BO1, AO2 com BO2): cada ponte comanda um lado com 2,4 A.
3. Placa nos 4 ressaltos do tampo com M3 x 8.
4. Botão INICIAR (esquerda, atrás), chave liga/desliga (direita, atrás) e buzzer colado no meio, atrás.

## Passo 8 — Garra

![Passo 8](imagens/montagem/robo3_passo_08.png)

**Centralize os servos primeiro:** com o S3 ligado, mande os dois para 90° antes de encaixar os horns.

1. **Servo de elevação (MG90S)** no suporte R3-06 (2 M2 x 6 nas orelhas); suporte no tampo à esquerda (2 M3 x 8). **Mancal** (R3-07) à direita (2 M3 x 8).
2. **Braço em U** (R3-08): gira num parafuso M3 no mancal (sem travar) e no horn do servo do outro lado. Com o servo em 90°, o braço aponta para a frente ~25° acima da horizontal: pegar ≈ 14°, soltar ≈ 80°, carregar ≈ 166° (ou o contrário, conforme o lado).
3. **Servo da pinça (SG90)** de cabeça para baixo na plataforma do braço (2 M2 x 6).
4. **Mordente esquerdo** (R3-09) no horn do SG90, preso pelo parafuso do centro e um ponto de cola. **Mordente direito** (R3-10) num parafuso M3 que rosqueia no braço, com a engrenagem apoiada no ressalto. Com o servo em 90°, encaixe as engrenagens com os dois mordentes **paralelos** (garra aberta).
5. **Microchave** colada na barra, entre os mordentes, alavanca para a frente.
6. **Cobre:** uma tira de 10 mm na face de dentro de cada mordente, na altura do meio da bola. Fio fino e flexível em cada: a do direito no GPIO 9, a do esquerdo no GND. Teste com uma bola embrulhada em papel-alumínio: o multímetro tem que apitar.
7. Fios dos servos, da microchave e do cobre com folga para o braço ir de "pegar" a "carregar".

## Passo 9 — Alça

![Passo 9](imagens/montagem/robo3_passo_09.png)

2 parafusos M3 x 8 vindos de baixo do tampo.

![Robô montado, vista explodida](imagens/robo3_explodida.png)

## Fiação

Siga o [esquema de ligações](eletrica/esquema_ligacoes.svg), a [alimentação](eletrica/alimentacao.svg) e a [tabela de pinos](eletrica/PINOS.md).

1. **Tudo sem bateria e sem o S3 encaixado.**
2. LiPo → chave → VM das duas TB6612, entrada do step-down e o divisor 22 kΩ/10 kΩ (meio do divisor no GPIO 10).
3. Step-down (5,0 V) → pino 5V do S3, HC-SR04 e + do buzzer. **Servos com fio próprio (22 AWG) direto do step-down**: o pico deles não passa pela placa ilhada.
4. Motores: os 2 da esquerda em paralelo na TB6612 esquerda, os 2 da direita na direita.
5. I2C: TCA9548A no GPIO 15 (SDA) / 16 (SCL); MPU6050 sozinho no 17 / 18. Os 5 sensores de endereço 0x29 nos canais do TCA (0 e 1: cor do chão; 2: cor da frente; 3: laser da frente; 4: laser do lado).
6. QTR-8A nos GPIO 1 a 8, com VCC e LEDON no 3,3 V.

## Primeira vez que liga (checklist)

- [ ] LiPo carregada no balanceador: **8,2 a 8,4 V**, e as duas células com a mesma tensão (±0,05 V).
- [ ] Com a chave desligada, continuidade entre + e − da bateria: **não pode apitar**.
- [ ] **Sem o S3**, liga a chave: **5,0 V** no borne do step-down. Acima de 5,3 V, desligue e ajuste.
- [ ] Desliga, encaixa o S3, liga: **3,3 V** no pino 3V3 e nada esquenta em 30 s.
- [ ] Grave um **scanner de I2C** que passe pelos canais do TCA9548A: tem que achar 0x70 (o TCA) e 0x29 nos canais 0 a 4; no outro barramento, 0x68 (MPU6050).
- [ ] Robô **em cima de um apoio**: teste de motores, cada lado para frente e para trás. Lado invertido: troque os fios daquele lado na ponte.
- [ ] Servos com o braço solto do horn: confirme os ângulos antes de prender.
- [ ] Só depois: robô no chão.
