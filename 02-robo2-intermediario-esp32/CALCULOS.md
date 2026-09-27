# Memória de cálculo do Robô 2 - Intermediário

Contas que decidem o projeto, com fórmula, números e fonte. Refaça com as medidas do robô montado (massa na balança, tensão da bateria no multímetro). Gerado por `05-comum/gerar_documentos.py`.

## 1. Dados de entrada

| Grandeza | Valor | Fonte |
|---|---|---|
| Massa do robô | 458 g | estimada pelo CAD (impressas pelo volume, compradas pelo catálogo) |
| Motor | N20 300 rpm (6 V): 300 rpm e 1,7 kgf.cm travado a 6 V | RoboCore, micro motor 6 V 300 rpm (100:1) |
| Motores | 2 | projeto |
| Roda | Ø 43 mm | anúncio / kit |
| Driver | TB6612FNG | Toshiba TB6612FNG: 0,5 Ω (alto + baixo), 1,2 A contínuo, 3,2 A pico |
| Bateria | 2x 18650 (2S): 8,4 V cheia, 7,4 V nominal, 6,0 V vazia | química Li-ion/LiPo |

## 2. Tensão que chega no motor

A TB6612FNG usa MOSFET: perde pouco (0,50 Ω). A bateria passa quase inteira.

- Motor de 6 V com bateria cheia (8,4 V): **PWM máximo 71 %** (= 6 / 8,4). Na nominal (7,4 V), 81 %.
- Acima disso o motor gira mais rápido, mas esquenta e gasta a caixa de redução mais cedo. É um teto no código, não uma peça.
- No fim da bateria (6,0 V) o teto sobe sozinho: a compensação é `duty = duty_ref × V_ref / V_bat` (proporcional, porque a queda do MOSFET é pequena).

## 3. Subir a rampa de 25° (a regra dá ±1°: conta com 26°)

```
F = m·g·(sen θ + Crr·cos θ) = 0,458 × 9,81 × (sen 26° + 0,03 × cos 26°) = 2,09 N
centro de massa (CAD): 8,9 mm à frente do eixo e 45 mm acima do chão
sen 26° × 45 − cos 26° × 8,9 = 11,7 (× m·g·mm): a frente alivia e o patim de trás encosta
patim de trás (80 mm do eixo) leva 0,15 × m·g = 15 % do peso; as 2 rodas ficam com cos 26° − 0,15 = 75 %
atrito do patim (μ ≈ 0,3) soma 0,20 N: força pedida = 2,29 N
torque por motor = F × r / n = 2,29 × 21,5 mm / 2 = 24,6 mN.m (0,25 kgf.cm)
torque travado a 6,0 V = 1,7 × 6,0/6 = 1,70 kgf.cm
uso = 15 % do torque travado
velocidade na rampa ≈ 256 rpm × π × 43 mm = 0,58 m/s
corrente por motor na rampa ≈ 0,34 A
aderência nas 2 rodas (μ ≈ 0,8) = 0,8 × 0,75 × 0,458 × 9,81 = 2,70 N  contra 2,29 N pedidos
```

**Resultado:** sobe com folga (15 % do torque travado; bom é ficar abaixo de ~50 %). **A aderência é o limite** (só 1,18 vezes a força pedida): o motor tem força, mas a roda patina se μ cair abaixo de 0,68. Pneu limpo (álcool antes da rodada), subir com velocidade constante (arrancar na rampa patina) e bateria mais para a frente ajudam.

Crr = 0,03 é a resistência ao rolamento de borracha em MDF (estimativa); μ = 0,8 é borracha em MDF limpo (estimativa: meça inclinando o ladrilho até o robô escorregar, μ = tan do ângulo).

## 4. Velocidade no plano

- Máxima teórica (sem carga, PWM no teto): 300 rpm × π × 43 mm = **0,68 m/s**.
- Seguindo linha, o normal é 30 a 60 % disso. O percurso tem uns 3 a 5 m de linha: com 0,25 m/s são 12 a 20 s andando, e o resto dos 5 minutos vai em verde, obstáculo, rampa e resgate.

## 5. Correntes e reguladores

| Carga no 5 V | mA |
|---|---|
| ESP32 pelo VIN (inclui o 3,3 V) | 200 |
| 2 HC-SR04 | 30 |
| 2 servos parados | 20 |
| buzzer (quando apita) | 30 |
| **Total contínuo** | **280** |

- step-down (ex.: LM2596): pico de 1,28 A no 5 V (servos movendo). Um step-down de 3 A aguenta. Na bateria isso vira ~1,02 A (eficiência ~85 %).

| Carga no 3,3 V | mA |
|---|---|
| ESP32 sem Wi-Fi | 100 |
| 5 TCRT5000 a 3,3 V | 50 |
| 2 TCS34725 com LED | 30 |
| MPU6050 | 4 |
| lógica TB6612 | 2 |
| **Total** | **186** |

- O regulador de 3,3 V da placa dá ~600 mA a 1 A: 186 mA cabem.

- Motores: ~0,13 A cada andando reto no plano (resistência ao rolamento), ~0,34 A cada na rampa, 1,60 A travado. Arrancada e curva no lugar puxam mais que o plano, por isso a autonomia abaixo usa a corrente da rampa (conta pessimista).
- Por canal do driver (1 motor(es)): travado = 1,60 A contra 1,2 A contínuos. Travar é exceção (empurrando parede); o código deve cortar o motor se a roda parar por mais de 1 s.

## 6. Quanto a bateria dura

```
corrente média ≈ 0,96 A (motores com a corrente da rampa + eletrônica)
autonomia ≈ 2.000 mAh × 0,8 / 957 mA = 100 minutos
```

Uma rodada da OBR tem 5 minutos: dá ~20 rodadas contínuas por carga. Leve bateria carregada para cada rodada e meça a tensão antes (não largue com a bateria perto do vazio).

**Atenção às 18650 da lista:** o anúncio fala em "9900 mAh". Não existe 18650 com isso: as boas têm 2000 a 3500 mAh. Célula com rótulo falso costuma ter 800 a 1200 mAh e aguenta pouca corrente. A conta acima usou 2000 mAh; com as falsas, divida o tempo por 2.

## 7. Servo do braço da garra

```
momento com o braço na horizontal = vítima 80 g × 7,15 cm + garra ~30 g × 5,5 cm
= 572 + 165 = 737 gf.cm = 0,74 kgf.cm
MG90S no braço: 1,8 kgf.cm a 4,8 V -> uso de 41 %
```

A vítima pesa no máximo 80 g (manual, p. 42). O MG90S e o SG90 têm o mesmo torque a 4,8 V; o MG90S vai no braço porque a engrenagem de metal não espana quando a garra bate em algo.

## 8. Divisores de tensão (placas de 3,3 V)

- ECHO do HC-SR04 (5 V) no ESP32: `5 V × 2,2k / (1k + 2,2k) = 3,44 V` (entrada aguenta 3,6 V).
- Este robô não mede a bateria (não sobrou pino): meça com o multímetro antes de cada rodada.

## 9. Tamanho contra a arena

| Medida | Robô | Limite | Situação |
|---|---|---|---|
| Largura | 157 mm | passagem ~230 mm livres (meta 190) | ok |
| Altura | 159 mm | passagem ~240 mm livres, ponte 250 mm (meta 200) | ok |
| Comprimento | 192 mm | sem limite, mas cabe no ladrilho de 300 mm | ok |
| Raio de giro | 115 mm (Tampo) | linha a 115 mm da parede (100 na Nacional) | ok |

O raio de giro é a maior distância de uma peça até o centro do giro no lugar. Se ele passa de 115 mm, fazer curva de 90° girando parado perto de uma parede pode raspar. Saída no código: girar andando (uma roda mais rápida que a outra) quando o ultrassom lateral indicar parede perto.
