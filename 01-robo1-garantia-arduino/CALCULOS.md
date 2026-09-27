# Memória de cálculo do Robô 1 - Garantia

Contas que decidem o projeto, com fórmula, números e fonte. Refaça com as medidas do robô montado (massa na balança, tensão da bateria no multímetro). Gerado por `05-comum/gerar_documentos.py`.

## 1. Dados de entrada

| Grandeza | Valor | Fonte |
|---|---|---|
| Massa do robô | 607 g | estimada pelo CAD (impressas pelo volume, compradas pelo catálogo) |
| Motor | TT 1:48: 200 rpm e 0,8 kgf.cm travado a 6 V | Adafruit 3777 / DAGU: 200 rpm e 0,8 kgf.cm a 6 V; 1,0 a 1,5 A travado |
| Motores | 4 | projeto |
| Roda | Ø 65 mm | anúncio / kit |
| Driver | L298N | ST L298: queda total típica ~1,8 V a 1 A (VCEsat alto + baixo) |
| Bateria | 2x 18650 (2S): 8,4 V cheia, 7,4 V nominal, 6,0 V vazia | química Li-ion/LiPo |

## 2. Tensão que chega no motor

A L298N é bipolar: come uma tensão quase fixa (~1,8 V), não uma fração.

- Bateria nominal: 7,4 − 1,8 = **5,6 V** no motor (PWM 100 %).
- Bateria no fim: 6,0 − 1,8 = **4,2 V**.
- O motor é de 6 V: a queda da ponte deixa ele abaixo do nominal, então aqui o PWM pode ir a 100 %.
- Compensação de bateria certa para este driver: `duty = duty_ref × (V_ref − V_queda) / (V_bat − V_queda)` (a forma `V_ref / V_bat` erra justamente quando a bateria cai).

## 3. Subir a rampa de 25° (a regra dá ±1°: conta com 26°)

```
F = m·g·(sen θ + Crr·cos θ) = 0,607 × 9,81 × (sen 26° + 0,03 × cos 26°) = 2,77 N
torque por motor = F × r / n = 2,77 × 32,5 mm / 4 = 22,5 mN.m (0,23 kgf.cm)
torque travado a 5,6 V = 0,8 × 5,6/6 = 0,75 kgf.cm
uso = 31 % do torque travado
velocidade na rampa ≈ 129 rpm × π × 65 mm = 0,44 m/s
corrente por motor na rampa ≈ 0,45 A
aderência disponível (μ ≈ 0,8, as 4 rodas tracionando) = 4,28 N  contra 2,77 N pedidos
```

**Resultado:** sobe com folga (31 % do torque travado; bom é ficar abaixo de ~50 %). A aderência sobra (1,5 vezes a força pedida).

Crr = 0,03 é a resistência ao rolamento de borracha em MDF (estimativa); μ = 0,8 é borracha em MDF limpo (estimativa: meça inclinando o ladrilho até o robô escorregar, μ = tan do ângulo).

## 4. Velocidade no plano

- Máxima teórica (sem carga, PWM no teto): 187 rpm × π × 65 mm = **0,64 m/s**.
- Seguindo linha, o normal é 30 a 60 % disso. O percurso tem uns 3 a 5 m de linha: com 0,25 m/s são 12 a 20 s andando, e o resto dos 5 minutos vai em verde, obstáculo, rampa e resgate.

## 5. Correntes e reguladores

| Carga no 5 V | mA |
|---|---|
| Arduino Uno | 50 |
| 4x TCRT5000 (LED IR + comparador) | 80 |
| 2x TCS34725 (com LED) | 40 |
| HC-SR04 | 15 |
| MPU6050 | 4 |
| buzzer (quando apita) | 30 |
| **Total contínuo** | **219** |

- regulador do Uno (NCP1117, linear): dissipa (V_bat − 5) × I = (8,4 − 5) × 0,219 = **0,74 W** com a bateria cheia. Esquenta (fica quente ao toque), mas está dentro do que o Uno aguenta. Não ligue servo nesse 5 V: o pico de ~0,7 A de um SG90 derruba o Uno.

- Motores: ~0,17 A cada andando reto no plano (resistência ao rolamento), ~0,45 A cada na rampa, 1,12 A travado. Arrancada e curva no lugar puxam mais que o plano, por isso a autonomia abaixo usa a corrente da rampa (conta pessimista).
- Por canal do driver (2 motor(es)): travado = 2,24 A contra 2,0 A contínuos. Travar é exceção (empurrando parede); o código deve cortar o motor se a roda parar por mais de 1 s.

## 6. Quanto a bateria dura

```
corrente média ≈ 2,01 A (motores com a corrente da rampa + eletrônica)
autonomia ≈ 2.000 mAh × 0,8 / 2.012 mA = 48 minutos
```

Uma rodada da OBR tem 5 minutos: dá ~10 rodadas contínuas por carga. Leve bateria carregada para cada rodada e meça a tensão antes (não largue com a bateria perto do vazio).

**Atenção às 18650 da lista:** o anúncio fala em "9900 mAh". Não existe 18650 com isso: as boas têm 2000 a 3500 mAh. Célula com rótulo falso costuma ter 800 a 1200 mAh e aguenta pouca corrente. A conta acima usou 2000 mAh; com as falsas, divida o tempo por 2.

## 8. Divisores de tensão (placas de 3,3 V)

- O Uno trabalha em 5 V: nenhum divisor é necessário.

## 9. Tamanho contra a arena

| Medida | Robô | Limite | Situação |
|---|---|---|---|
| Largura | 166 mm | passagem ~230 mm livres (meta 190) | ok |
| Altura | 134 mm | passagem ~240 mm livres, ponte 250 mm (meta 200) | ok |
| Comprimento | 192 mm | sem limite, mas cabe no ladrilho de 300 mm | ok |
| Raio de giro | 123 mm (Roda dianteiro esquerdo) | linha a 115 mm da parede (100 na Nacional) | girar parado perto de parede raspa |

O raio de giro é a maior distância de uma peça até o centro do giro no lugar. Se ele passa de 115 mm, fazer curva de 90° girando parado perto de uma parede pode raspar. Saída no código: girar andando (uma roda mais rápida que a outra) quando o ultrassom lateral indicar parede perto.
