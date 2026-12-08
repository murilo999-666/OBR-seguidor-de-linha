# Memória de cálculo do Robô 5 - Inicial

Contas que decidem o projeto, com fórmula, números e fonte. Refaça com as medidas do robô montado (massa na balança, tensão da bateria no multímetro). Gerado por `05-comum/gerar_documentos.py`.

## 1. Dados de entrada

| Grandeza | Valor | Fonte |
|---|---|---|
| Massa do robô | 583 g | estimada pelo CAD (impressas pelo volume, compradas pelo catálogo) |
| Motor | N20 12 V 200 rpm: 200 rpm e 2,0 kgf.cm travado a 12 V | estimativa (anúncio genérico + Servocity N20 150:1 12 V): CONFERIR |
| Motores | 2 | projeto |
| Roda | Ø 43 mm | anúncio / kit |
| Driver | TB6612FNG | Toshiba TB6612FNG: 0,5 Ω (alto + baixo), 1,2 A contínuo, 3,2 A pico |
| Bateria | 3x 18650 (3S, motores): 12,6 V cheia, 11,1 V nominal, 9,0 V vazia | química Li-ion/LiPo |

## 2. Tensão que chega no motor

A TB6612FNG usa MOSFET: perde pouco (0,50 Ω). A bateria passa quase inteira.

- Motor de 12 V com bateria cheia (12,6 V): **PWM máximo 95 %** (= 12 / 12,6). Na nominal (11,1 V) a bateria já fica abaixo dos 12 V do motor: o teto só age com ela quase cheia.
- Acima disso o motor gira mais rápido, mas esquenta e gasta a caixa de redução mais cedo. É um teto no código, não uma peça.
- No fim da bateria (9,0 V) o teto sobe sozinho: a compensação é `duty = duty_ref × V_ref / V_bat` (proporcional, porque a queda do MOSFET é pequena).

## 3. Subir a rampa de 25° (a regra dá ±1°: conta com 26°)

```
F = m·g·(sen θ + Crr·cos θ) = 0,583 × 9,81 × (sen 26° + 0,03 × cos 26°) = 2,66 N
centro de massa (CAD): 31,2 mm à frente do eixo e 49 mm acima do chão
sen 26° × 49 − cos 26° × 31,2 = -6,4 (× m·g·mm): o apoio da frente (roda boba) continua no chão
apoio da frente (roda boba, 81 mm do eixo) leva 0,08 × m·g = 8 % do peso; as 2 rodas ficam com cos 26° − 0,08 = 82 %
resistência ao rolamento da roda boba (≈ 0,05 × a carga) soma 0,02 N: força pedida = 2,68 N
torque por motor = F × r / n = 2,68 × 21,5 mm / 2 = 28,9 mN.m (0,29 kgf.cm)
torque travado a 11,1 V = 2,0 × 11,1/12 = 1,85 kgf.cm
uso = 16 % do torque travado
velocidade na rampa ≈ 156 rpm × π × 43 mm = 0,35 m/s
corrente por motor na rampa ≈ 0,17 A
aderência nas 2 rodas (μ ≈ 0,8) = 0,8 × 0,82 × 0,583 × 9,81 = 3,75 N  contra 2,68 N pedidos
```

**Resultado:** sobe com folga (16 % do torque travado; bom é ficar abaixo de ~50 %). A aderência sobra (1,4 vezes a força pedida).

Crr = 0,03 é a resistência ao rolamento de borracha em MDF (estimativa); μ = 0,8 é borracha em MDF limpo (estimativa: meça inclinando o ladrilho até o robô escorregar, μ = tan do ângulo).

## 4. Velocidade no plano

- Máxima teórica (sem carga, PWM no teto): 185 rpm × π × 43 mm = **0,42 m/s**.
- Seguindo linha, o normal é 30 a 60 % disso. O percurso tem uns 3 a 5 m de linha: com 0,25 m/s são 12 a 20 s andando, e o resto dos 5 minutos vai em verde, obstáculo, rampa e resgate.

## 5. Correntes e reguladores

| Carga no 5 V | mA |
|---|---|
| ESP32-S3 pelo pino 5V (inclui o 3,3 V) | 220 |
| 2 HC-SR04 | 30 |
| **Total contínuo** | **250** |

- step-down 5 V (LM2596 ou MP1584): 0,25 A no 5 V, alimentado pela 2x 18650 (2S, eletrônica) (separada da dos motores). Na entrada isso vira ~0,20 A (eficiência ~85 %). A bateria vai de 8,4 V (cheia) a 6,0 V (vazia). O LM2596 precisa de ~1,5 V acima da saída: abaixo de ~6,5 V na entrada o 5 V começa a cair. Com 2S isso só acontece no fim da carga (3,25 V por célula); o ESP32 continua funcionando (o regulador de 3,3 V da placa aguenta 4,5 V na entrada), mas o HC-SR04 pode medir errado. Recarregue a 2S quando ela chegar a ~6,8 V. O MP1584 precisa de menos folga.
- Um 7805 linear **não** combina com 2S: ele precisa de ~2 V acima (7 V na entrada), e a 2S passa de 7,4 V para 7 V antes da metade da descarga.

| Carga no 3,3 V | mA |
|---|---|
| ESP32-S3 sem Wi-Fi | 100 |
| 5 TCRT5000 a 3,3 V | 65 |
| 2 TCS34725 com LED | 25 |
| MPU6050 | 4 |
| lógica TB6612 | 2 |
| **Total** | **196** |

- O regulador de 3,3 V da placa dá ~600 mA a 1 A: 196 mA cabem.

- Motores: ~0,07 A cada andando reto no plano (resistência ao rolamento), ~0,17 A cada na rampa, 0,74 A travado. Arrancada e curva no lugar puxam mais que o plano, por isso a autonomia abaixo usa a corrente da rampa (conta pessimista).
- Por canal do driver (1 motor(es)): travado = 0,74 A contra 1,2 A contínuos. Travar é exceção (empurrando parede); o código deve cortar o motor se a roda parar por mais de 1 s.

## 6. Quanto as baterias duram

São duas baterias separadas: cada uma tem a sua conta, e a que acaba primeiro manda.

```
motores (3x 18650 (3S, motores)): 0,34 A (2 motores com a corrente da rampa, pessimista)
  2.000 mAh × 0,8 / 336 mA = 285 minutos
eletrônica (2x 18650 (2S, eletrônica)): 199 mA na bateria (5 V passando pelo step-down)
  2.000 mAh × 0,8 / 199 mA = 483 minutos
```

Quem acaba primeiro é a dos motores: ~57 rodadas de 5 minutos por carga. Meça as duas com o multímetro antes de cada rodada (o robô mede sozinho só a dos motores, pelo divisor).

## 7. Divisores de tensão (placas de 3,3 V)

- ECHO do HC-SR04 (5 V) no ESP32: `5 V × 2,2k / (1k + 2,2k) = 3,44 V` (entrada aguenta 3,6 V).
- Bateria no ADC: `12,6 V × 10k / (47k + 10k) = 2,21 V` com ela cheia; vazia (9,0 V) vira 1,58 V. Fica na faixa em que o ADC do ESP32 é linear (até ~2,9 V com atenuação de 11 dB). Corrente no divisor: 0,22 mA, nada para a bateria.

## 8. Tamanho contra a arena

| Medida | Robô | Limite | Situação |
|---|---|---|---|
| Largura | 153 mm | passagem ~230 mm livres (meta 190) | ok |
| Altura | 98 mm | passagem ~240 mm livres, ponte 250 mm (meta 200) | ok |
| Comprimento | 184 mm | sem limite, mas cabe no ladrilho de 300 mm | ok |
| Raio de giro | 109 mm (Placa base) | linha a 115 mm da parede (100 na Nacional) | ok |

O raio de giro é a maior distância de uma peça até o centro do giro no lugar. Se ele passa de 115 mm, fazer curva de 90° girando parado perto de uma parede pode raspar. Saída no código: girar andando (uma roda mais rápida que a outra) quando o ultrassom lateral indicar parede perto.
