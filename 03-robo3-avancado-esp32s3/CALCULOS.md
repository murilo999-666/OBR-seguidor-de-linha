# Memória de cálculo do Robô 3 - Avançado

Contas que decidem o projeto, com fórmula, números e fonte. Refaça com as medidas do robô montado (massa na balança, tensão da bateria no multímetro). Gerado por `05-comum/gerar_documentos.py`.

## 1. Dados de entrada

| Grandeza | Valor | Fonte |
|---|---|---|
| Massa do robô | 472 g | estimada pelo CAD (impressas pelo volume, compradas pelo catálogo) |
| Motor | N20 300 rpm (6 V): 300 rpm e 1,7 kgf.cm travado a 6 V | RoboCore, micro motor 6 V 300 rpm (100:1) |
| Motores | 4 | projeto |
| Roda | Ø 43 mm | anúncio / kit |
| Driver | TB6612FNG (canais em paralelo) | Toshiba TB6612FNG: 1,2 A por canal; em paralelo, 2,4 A |
| Bateria | LiPo 2S: 8,4 V cheia, 7,4 V nominal, 6,6 V vazia | química Li-ion/LiPo |

## 2. Tensão que chega no motor

A TB6612FNG (canais em paralelo) usa MOSFET: perde pouco (0,25 Ω). A bateria passa quase inteira.

- Motor de 6 V com bateria cheia (8,4 V): **PWM máximo 71 %** (= 6 / 8,4). Na nominal (7,4 V), 81 %.
- Acima disso o motor gira mais rápido, mas esquenta e gasta a caixa de redução mais cedo. É um teto no código, não uma peça.
- No fim da bateria (6,6 V) o teto sobe sozinho: a compensação é `duty = duty_ref × V_ref / V_bat` (proporcional, porque a queda do MOSFET é pequena).

## 3. Subir a rampa de 25° (a regra dá ±1°: conta com 26°)

```
F = m·g·(sen θ + Crr·cos θ) = 0,472 × 9,81 × (sen 26° + 0,03 × cos 26°) = 2,15 N
torque por motor = F × r / n = 2,15 × 21,5 mm / 4 = 11,6 mN.m (0,12 kgf.cm)
torque travado a 6,0 V = 1,7 × 6,0/6 = 1,70 kgf.cm
uso = 7 % do torque travado
velocidade na rampa ≈ 279 rpm × π × 43 mm = 0,63 m/s
corrente por motor na rampa ≈ 0,22 A
aderência disponível (μ ≈ 0,8, as 4 rodas tracionando) = 3,33 N  contra 2,15 N pedidos
```

**Resultado:** sobe com folga (7 % do torque travado; bom é ficar abaixo de ~50 %). A aderência sobra (1,5 vezes a força pedida).

Crr = 0,03 é a resistência ao rolamento de borracha em MDF (estimativa); μ = 0,8 é borracha em MDF limpo (estimativa: meça inclinando o ladrilho até o robô escorregar, μ = tan do ângulo).

## 4. Velocidade no plano

- Máxima teórica (sem carga, PWM no teto): 300 rpm × π × 43 mm = **0,68 m/s**.
- Seguindo linha, o normal é 30 a 60 % disso. O percurso tem uns 3 a 5 m de linha: com 0,25 m/s são 12 a 20 s andando, e o resto dos 5 minutos vai em verde, obstáculo, rampa e resgate.

## 5. Correntes e reguladores

| Carga no 5 V | mA |
|---|---|
| ESP32-S3 pelo 5V (inclui o 3,3 V) | 280 |
| HC-SR04 | 15 |
| 2 servos parados | 20 |
| buzzer (quando apita) | 30 |
| **Total contínuo** | **345** |

- step-down 5 V 3 A: pico de 1,75 A no 5 V (servos movendo). Um step-down de 3 A aguenta. Na bateria isso vira ~1,39 A (eficiência ~85 %).

| Carga no 3,3 V | mA |
|---|---|
| ESP32-S3 sem Wi-Fi | 100 |
| QTR-8A a 3,3 V | 60 |
| 3 TCS34725 com LED | 45 |
| 2 VL53L0X medindo | 40 |
| MPU6050 + TCA9548A | 6 |
| **Total** | **251** |

- O regulador de 3,3 V da placa dá ~600 mA a 1 A: 251 mA cabem.

- Motores: ~0,13 A cada andando reto no plano (resistência ao rolamento), ~0,22 A cada na rampa, 1,60 A travado. Arrancada e curva no lugar puxam mais que o plano, por isso a autonomia abaixo usa a corrente da rampa (conta pessimista).
- Por canal do driver (2 motor(es)): travado = 3,20 A contra 2,4 A contínuos. Travar é exceção (empurrando parede); o código deve cortar o motor se a roda parar por mais de 1 s.

## 6. Quanto a bateria dura

```
corrente média ≈ 1,24 A (motores com a corrente da rampa + eletrônica)
autonomia ≈ 1.300 mAh × 0,8 / 1.236 mA = 50 minutos
```

Uma rodada da OBR tem 5 minutos: dá ~10 rodadas contínuas por carga. Leve bateria carregada para cada rodada e meça a tensão antes (não largue com a bateria perto do vazio).

## 7. Servo do braço da garra

```
momento com o braço na horizontal = vítima 80 g × 7,15 cm + garra ~30 g × 5,5 cm
= 572 + 165 = 737 gf.cm = 0,74 kgf.cm
MG90S no braço: 1,8 kgf.cm a 4,8 V -> uso de 41 %
```

A vítima pesa no máximo 80 g (manual, p. 42). O MG90S e o SG90 têm o mesmo torque a 4,8 V; o MG90S vai no braço porque a engrenagem de metal não espana quando a garra bate em algo.

## 8. Divisores de tensão (placas de 3,3 V)

- ECHO do HC-SR04 (5 V) no ESP32: `5 V × 2,2k / (1k + 2,2k) = 3,44 V` (entrada aguenta 3,6 V).
- Bateria no ADC: `8,4 V × 10k / (22k + 10k) = 2,62 V` com ela cheia; vazia (6,6 V) vira 2,06 V. Fica na faixa em que o ADC do ESP32 é linear (até ~2,9 V com atenuação de 11 dB). Corrente no divisor: 0,26 mA, nada para a bateria.

## 9. Tamanho contra a arena

| Medida | Robô | Limite | Situação |
|---|---|---|---|
| Largura | 157 mm | passagem ~230 mm livres (meta 190) | ok |
| Altura | 159 mm | passagem ~240 mm livres, ponte 250 mm (meta 200) | ok |
| Comprimento | 195 mm | sem limite, mas cabe no ladrilho de 300 mm | ok |
| Raio de giro | 112 mm (Mancal do braço) | linha a 115 mm da parede (100 na Nacional) | ok |

O raio de giro é a maior distância de uma peça até o centro do giro no lugar. Se ele passa de 115 mm, fazer curva de 90° girando parado perto de uma parede pode raspar. Saída no código: girar andando (uma roda mais rápida que a outra) quando o ultrassom lateral indicar parede perto.
