# Robô 2 — Intermediário (ESP32 + motores N20 + garra)

![Robô 2 montado](imagens/robo2_iso.png)

O robô para a equipe que já passou do básico. É feito com o que está na lista de compras da escola (ESP32, ponte H TB6612FNG, micromotores N20 e rodas de 43 mm) mais os sensores do kit. Ele faz o percurso inteiro e tem **garra para o Nível 2**: pega a vítima no chão e solta por cima da parede de 6 cm da área de resgate.

## Resumo

| | |
|---|---|
| Placa | ESP32 DevKit V1 (WROOM-32, 30 pinos) numa placa ilhada 7 x 9 cm |
| Tração | 2 micromotores N20 300 rpm (6 V), rodas de 43 mm, ponte H TB6612FNG; o fundo do bloco de sensores é o patim da frente |
| Sensores de linha | 5 TCRT5000 (saída analógica), passo de 14,5 mm |
| Sensores de cor | 2 TCS34725, 39 mm atrás da linha de IR, um em cada barramento I2C |
| Outros | MPU6050 (rampa e giros), 2 HC-SR04 (frente e lado direito) |
| Garra | braço em U com servo MG90S (sobe e desce) + SG90 (fecha a pinça); microchave (bola entrou) e uma tira de cobre em cada mordente (vítima viva conduz) |
| Energia | 2 baterias 18650 (7,4 V) + step-down de 5 V para o ESP32, os servos e os ultrassons |
| Estrutura | 12 peças diferentes (17 no total), ~197 g de PLA, mesa de 25 x 25 cm |
| Tamanho | 157 x 192 x 159 mm (largura x comprimento x altura, garra recolhida) |
| Massa estimada | ~458 g |
| Compra | ~R$ 111 (servo MG90S, microchave, fita de cobre, botão, chave, conectores, transistor, parafusos e carregador); o resto vem da lista da escola e do kit |

## O que ele faz na arena

| Desafio (pontos) | Como o robô resolve |
|---|---|
| Seguir linha | 5 TCRT5000 no ADC do ESP32 (0 a 4095), posição por média ponderada, controle P+D |
| Curva de 90° | sensor da ponta vê a linha e o do meio perde: gira pelo giroscópio até a linha voltar ao centro |
| Interseção e beco sem saída (10) | os 2 TCS34725 marcam verde à esquerda, à direita ou nos dois; no cruzamento o robô anda ~40 mm para os sensores de cor passarem pela marcação e decide |
| Gap (10 por ladrilho) | linha some pelo meio: segue reto até ~18 cm (no Nível 2 o gap tem até 15 cm) |
| Lombada (10) | o patim da frente é chanfrado: passa devagar, sem código especial |
| Rampa (10 por ladrilho) e gangorra (20) | MPU6050 mede a inclinação; sobe em velocidade constante (ver [limitações](#limitações-conhecidas)) |
| Obstáculo (20) | ultrassom da frente vê o bloco; o contorno usa o giroscópio e o ultrassom do lado para manter distância |
| Sala de resgate | entra pela fita prata, acha as vítimas com o ultrassom da frente, pega com a garra e sai pela fita preta |
| Resgate (x1,3 por vítima certa) | a garra desce, fecha quando a microchave sente a bola, sobe dobrada para trás e solta por cima da parede de 6 cm |
| Chegada (até 60) | os 2 sensores de cor veem vermelho: para em cima da faixa e fica 5 s parado |

## A garra

| Pegando a vítima no chão | Soltando por cima da parede de 6 cm |
|---|---|
| ![Garra pegando](imagens/robo2_garra_pegar.png) | ![Garra soltando](imagens/robo2_garra_soltar.png) |

Um servo MG90S gira o braço em U inteiro em torno de um eixo na frente do tampo. A posição desse eixo saiu de uma conta (`resolver_pivo` em [05-comum/cad/pecas_comuns.py](../05-comum/cad/pecas_comuns.py)): ele fica **à mesma distância** da bola no chão e do ponto de soltar, acima e além da parede. Assim um braço só, de 71,5 mm, faz os dois movimentos.

| Posição | Ângulo do braço | Onde fica o centro da bola |
|---|---|---|
| Pegar | −51,6° | no chão, 120 mm à frente do centro do robô (36 mm à frente do bloco de sensores) |
| Soltar | +13,8° | 95 mm de altura (a parede tem 60 mm), 145 mm à frente do centro |
| Carregar (andando) | 100° | dobrada para cima e para trás, fora da frente do robô |

Cada mordente tem uma tira de fita de cobre na altura do centro da bola. Quando a garra aperta, a bola encosta nas duas: a vítima viva é coberta de material prateado **condutor** e liga uma tira na outra; a morta é preta e isolante (manual, p. 42). Assim o robô sabe qual vítima pegou antes de levar. As duas tiras ficam em mordentes diferentes de propósito: uma esfera encosta numa face plana num ponto só, então duas tiras no mesmo mordente nunca seriam tocadas juntas.

## Arquivos desta pasta

| Arquivo | O que tem |
|---|---|
| [MONTAGEM.md](MONTAGEM.md) | Manual de montagem passo a passo, com imagens |
| [ESTRATEGIA.md](ESTRATEGIA.md) | Como vencer cada desafio, ordem de desenvolvimento e testes |
| [LISTA_DE_MATERIAIS.md](LISTA_DE_MATERIAIS.md) · [.csv](lista_de_materiais.csv) | Peças, quantidades, de onde vêm e quanto custa o que falta |
| [eletrica/](eletrica/) | [Esquema de ligações](eletrica/esquema_ligacoes.svg), [alimentação](eletrica/alimentacao.svg), [placa ilhada](eletrica/placa_ilhada.svg) e [tabela de pinos](eletrica/PINOS.md) |
| [CALCULOS.md](CALCULOS.md) | Contas: rampa e aderência, corrente, bateria, servo da garra, tamanho contra a arena |
| [3d/](3d/) | STL para imprimir, robô montado (.glb e .stl) e o gerador paramétrico |
| [imagens/](imagens/) | Vistas do robô, explodida, garra nas duas posições e os passos da montagem |
| [codigo/](codigo/) | Por enquanto, só o roteiro: o código é da equipe (regra da OBR) |
| [especificacao.py](especificacao.py) | Fonte única de peças e pinos (gera a elétrica e as listas) |
| [CLAUDE.md](CLAUDE.md) | Contexto para continuar o projeto com o Claude |

## Por onde começar

1. **Separar as peças** da [lista de materiais](LISTA_DE_MATERIAIS.md) e medir com paquímetro o que está marcado "CONFERIR" (lista no [3d/LEIA-ME.md](3d/LEIA-ME.md)).
2. **Imprimir** as peças de [3d/imprimir/](3d/imprimir/). Comece pela placa base e pelas presilhas: se o N20 não encaixar no berço, você descobre numa impressão só.
3. **Soldar a placa ilhada** pelo [desenho da placa](eletrica/placa_ilhada.svg): barras fêmea primeiro, depois bornes, resistores e o transistor do buzzer.
4. **Montar** seguindo o [MONTAGEM.md](MONTAGEM.md) e **ligar** pelo [esquema](eletrica/esquema_ligacoes.svg) e pela [tabela de pinos](eletrica/PINOS.md). Antes de ligar a bateria, faça o checklist do fim do manual.
5. **Programar** na ordem do [codigo/LEIA-ME.md](codigo/LEIA-ME.md): um teste por peça, depois seguir linha, depois o resto.

## Decisões de projeto (e o porquê)

- **2 motores e um patim.** É o que a lista da escola permite para este modelo. O N20 de 300 rpm tem força de sobra: na rampa de 25° (conta-se 26°) cada motor usa ~15 % do torque travado ([CALCULOS.md](CALCULOS.md)).
- **Eixo 10 mm atrás do meio do robô.** O centro de massa fica 8,9 mm à frente do eixo: o robô apoia nas duas rodas e no patim da frente, sem empinar. Atrás tem um patim de reserva, 2 mm acima do chão, que só encosta se o robô inclinar para trás.
- **Placa ilhada de 7 x 9 cm, não 5 x 7.** O ESP32 de 30 pinos tem as fileiras a 25,4 mm (10 furos). Ele e a TB6612 lado a lado não cabem numa 5 x 7 ([desenho da placa](eletrica/placa_ilhada.svg)).
- **Sensores de linha no ADC1** (GPIO 36, 39, 34, 35, 32). São pinos que só leem, então não servem para mais nada, e o ADC1 funciona mesmo que alguém ligue o rádio por engano (o ADC2 não).
- **Um sensor de cor em cada barramento I2C.** Os dois TCS34725 têm o mesmo endereço (0x29) e não dá para mudar. O ESP32 tem dois I2C: o esquerdo divide o Wire com o MPU6050 e o direito fica sozinho no Wire1.
- **PWM direto nos pinos IN da TB6612** (PWMA, PWMB e STBY no 3,3 V): economiza 3 pinos, e as entradas têm pull-down interno, então o motor fica parado enquanto o ESP32 liga.
- **Buzzer pelo transistor BC337.** O buzzer é de 5 V: ligado direto num pino de 3,3 V ele apita fraco (ou nem apita) e puxa ~20 mA do pino.
- **Garra com peças separadas** (braço em U, mordente fixo, mordente móvel, suporte do servo e mancal). Uma peça única precisaria de suporte em quase tudo; separada, só a plataforma do servo da pinça pede suporte.

## Limitações conhecidas

- **Na rampa, quem limita é a aderência, não o motor.** Subindo, o peso vai para trás: o patim de trás encosta e leva ~15 % do peso, e as rodas ficam com ~75 %. A força que o pneu consegue fazer é só 1,18 vez a pedida: com o pneu sujo (μ abaixo de ~0,68) a roda patina. Pneu limpo com álcool antes da rodada, velocidade constante na subida (arrancar na rampa patina) e bateria bem para a frente resolvem. A conta completa está no [CALCULOS.md](CALCULOS.md), item 3.
- **Não sabe qual triângulo é o verde.** No Nível 2 a área de resgate é uma caixa triangular com paredes de 6 cm, verde ou vermelha por fora (manual, p. 40), e os sensores de cor deste robô olham para o chão. Entregando as 3 vítimas no primeiro triângulo que achar, o multiplicador esperado é **x1,72** (x1,86 se for o verde, x1,57 se for o vermelho); lendo a cor seria x2,20. O upgrade custa ~R$ 55: um TCA9548A e um terceiro TCS34725 olhando para a frente, ligados como no Robô 3 (está na lista de materiais como opcional).
- **Com a garra abaixada, o ultrassom da frente fica tapado** pelo braço. A garra só desce quando a vítima já está a ~15 cm, e o resto da aproximação é às cegas até a microchave sentir a bola.
- **Raio de giro de 115 mm.** Cabe no Estadual (linha a 115 mm da parede), mas não na Nacional (100 mm): lá, girar perto de parede tem que ser andando (em arco).
- **Sem pino livre para medir a bateria.** Meça com o multímetro antes de cada rodada. Se precisar, troque a microchave (GPIO 33) por um divisor 22 kΩ/10 kΩ.
- **Baterias 18650 de "9900 mAh" do anúncio são falsas.** As de verdade têm 2000 a 3500 mAh.

## Regras da OBR que o projeto atende

Alça ✓ · um botão de iniciar visível + uma chave de energia ✓ · Wi-Fi e Bluetooth desligados (o programa não liga o rádio) ✓ · ponte H, bateria e sensores entre as placas ✓ · cabe na passagem (230 x 240 mm livres) ✓ · garra alcança por cima da parede de 6 cm ✓. A placa ilhada fica em cima do tampo, embaixo da alça e sem tampa: a regra pede circuitos protegidos de toque (p. 14) e não diz se isso basta (**AMBÍGUO**; se o juiz pedir, uma tampa de acrílico ou impressa resolve). A análise completa, regra por regra, está em [../00-regras/CONFORMIDADE.md](../00-regras/CONFORMIDADE.md).

**Se duas equipes forem montar este modelo:** o manual diz que robôs ou códigos com 50 % ou mais de semelhança podem ser desclassificados. Cada equipe escreve o próprio código e muda a estrutura. A lista do que dá para mudar está no [ESTRATEGIA.md](ESTRATEGIA.md).
