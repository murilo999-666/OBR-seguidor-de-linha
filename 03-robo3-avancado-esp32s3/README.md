# Robô 3 — Avançado (ESP32-S3, sem câmera)

![Robô 3 montado](imagens/robo3_iso.png)

O robô "muito bom" sem visão computacional, para a dupla que vai competir se o Raspberry Pi não chegar. Usa o que vocês já têm (ESP32-S3, barra QTR-8A, LiPo 2S, ponte H TB6612FNG, step-down, placa ilhada 5 x 7) e fica abaixo do teto de R$ 400 pegando rodas e uma ponte H da escola. Faz tudo o que o Robô 2 faz, com três vantagens que valem ponto: **tração 4x4**, **barra de 8 sensores sem zona morta** e **sabe qual triângulo é o verde**.

## Resumo

| | |
|---|---|
| Placa | ESP32-S3-DevKitC-1 (N16R8) numa placa ilhada 5 x 7 cm |
| Tração | 4 micromotores N20 300 rpm (4x4), rodas de 43 mm, 2 TB6612FNG (uma por lado, canais em paralelo: 2,4 A por lado) |
| Sensores de linha | barra QTR-8A: 8 sensores a 7 mm |
| Sensores de cor | 2 TCS34725 no chão, 18 mm atrás da barra, e 1 TCS34725 na frente (cor do triângulo) |
| Distância | 2 lasers VL53L0X (frente baixo, na altura da vítima; lado direito, para seguir parede) e 1 HC-SR04 na frente (vê obstáculo transparente) |
| Outros | MPU6050 sozinho no segundo I2C, multiplexador TCA9548A, medição da bateria pelo GPIO 10 |
| Garra | braço em U (MG90S) + pinça com os **dois mordentes móveis** ligados por engrenagens (SG90): a bola fica sempre no centro |
| Energia | LiPo 2S (a de vocês, 1300 mAh no projeto) + step-down 5 V 3 A |
| Estrutura | 14 peças diferentes (20 no total), ~192 g de PLA |
| Tamanho | 157 x 195 x 159 mm (largura x comprimento x altura, garra recolhida) |
| Massa estimada | ~472 g |
| Compra | R$ 414,50 comprando tudo; **R$ 354,50** pegando da escola as 4 rodas e 1 ponte H (teto de vocês: R$ 400) |

## O que ele faz na arena

| Desafio (pontos) | Como o robô resolve |
|---|---|
| Seguir linha | 8 sensores a 7 mm: a linha de 10 a 20 mm sempre cobre 1 ou 2 sensores, então a posição nunca "congela" no meio (sem zona morta); P+D |
| Curva de 90° e zigue-zague | a barra de 49 mm vê a curva chegando pelos sensores da ponta |
| Interseção e beco sem saída (10) | os TCS34725 do chão ficam 18 mm atrás da barra: quando a barra vê a faixa do cruzamento, eles estão **em cima da marcação verde** (ela ocupa os 25 mm antes do cruzamento). Decide sem andar mais |
| Gap (10 por ladrilho) | linha some pelo meio: segue reto até ~18 cm |
| Lombada (10) | 4x4 e chanfro de 45° na frente do bloco (sobe até 12 mm) |
| Rampa (10 por ladrilho) e gangorra (20) | 4 motores: cada um usa ~7 % do torque na rampa de 25°, e a aderência sobra (1,5 vez a força pedida) |
| Obstáculo (20) | HC-SR04 da frente vê até obstáculo transparente (o laser atravessa acrílico); contorna com o giroscópio e o laser do lado |
| Sala de resgate | laser da frente a 18 mm do chão (altura da vítima) acha as bolas girando parado; laser do lado segue a parede |
| Resgate (x1,3 por vítima certa) | a garra pega, o cobre diz se é viva ou morta, e o **TCS34725 da frente lê a parede do triângulo** com o para-choque encostado: cada vítima vai para a área certa |
| Chegada (até 60) | os 2 sensores de cor do chão veem vermelho: para e fica 5 s |

Com as 3 vítimas nas áreas certas, o multiplicador é x1,3³ = **x2,20**. O Robô 2, que não lê a cor do triângulo, fica em x1,72 na média.

## A garra

| Pegando a vítima | Soltando a vítima morta no triângulo vermelho |
|---|---|
| ![Garra pegando](imagens/robo3_garra_pegar.png) | ![Garra soltando](imagens/robo3_garra_soltar_iso.png) |

Mesmo cálculo do Robô 2 (`resolver_pivo`): eixo do braço equidistante da bola no chão e do ponto de soltar acima da parede de 6 cm, braço de 71,5 mm, pegar a −51,6° e soltar a +13,8°. A diferença está na pinça: o servo gira um mordente, e uma engrenagem de 20 dentes passa o movimento para o outro, ao contrário. Os dois fecham juntos e a bola, de 40 ou de 50 mm, fica sempre no meio. Cada mordente tem uma tira de cobre na altura do centro da bola: a vítima prata liga uma na outra.

## Arquivos desta pasta

| Arquivo | O que tem |
|---|---|
| [MONTAGEM.md](MONTAGEM.md) | Manual de montagem passo a passo, com imagens |
| [ESTRATEGIA.md](ESTRATEGIA.md) | Como vencer cada desafio, ordem de desenvolvimento e testes |
| [LISTA_DE_MATERIAIS.md](LISTA_DE_MATERIAIS.md) · [.csv](lista_de_materiais.csv) | Peças, o que vocês já têm, o que comprar e o orçamento contra os R$ 400 |
| [eletrica/](eletrica/) | [Esquema de ligações](eletrica/esquema_ligacoes.svg), [alimentação](eletrica/alimentacao.svg), [placa ilhada](eletrica/placa_ilhada.svg) e [tabela de pinos](eletrica/PINOS.md) |
| [CALCULOS.md](CALCULOS.md) | Contas: rampa, corrente por lado, bateria, servo, tamanho contra a arena |
| [3d/](3d/) | STL para imprimir, robô montado (.glb e .stl) e o gerador paramétrico (o Robô 4 usa este mesmo gerador) |
| [imagens/](imagens/) | Vistas do robô, explodida, garra e os passos da montagem |
| [codigo/](codigo/) | Por enquanto, só o roteiro: o código é da equipe (regra da OBR) |
| [especificacao.py](especificacao.py) | Fonte única de peças e pinos |
| [CLAUDE.md](CLAUDE.md) | Contexto para continuar o projeto com o Claude |

## Orçamento (teto de R$ 400)

| Cenário | Compra |
|---|---|
| Comprar tudo o que falta | R$ 414,50 |
| Pegar da escola as 4 rodas de 43 mm e 1 TB6612 (a lista da escola tem 20 rodas e 10 pontes H) | **R$ 354,50** |
| Idem, e 4 motores de 100 rpm em vez de 300 (vocês já têm 2; compram mais 2) | R$ 294,50 |
| Cada TCS34725 que vier da escola | −R$ 30 |

Os motores são o maior gasto (4 x R$ 30). Os 2 de 100 rpm e os 2 de 1000 rpm que vocês têm não servem juntos: numa 4x4 os dois motores de um lado precisam girar igual. **300 rpm é o recomendado:** 0,68 m/s de máxima, e seguir linha a 30-60 % do PWM dá resolução boa. Com 100 rpm a máxima cai para 0,23 m/s (anda, mas devagar); com 1000 rpm o robô usaria 10-20 % do PWM e perderia controle em baixa velocidade.

## Por onde começar

1. **Conferir o que vocês têm** contra a [lista de materiais](LISTA_DE_MATERIAIS.md): capacidade e C da LiPo, versão do ESP32-S3 (onde fica o LED RGB), medidas da barra QTR.
2. **Imprimir** as peças de [3d/imprimir/](3d/imprimir/), começando pela placa base e pelas 4 presilhas (teste do N20 no berço).
3. **Soldar a placa ilhada** pelo [desenho](eletrica/placa_ilhada.svg) e testar a alimentação **sem o S3 encaixado**.
4. **Montar** pelo [MONTAGEM.md](MONTAGEM.md) e ligar pelo [esquema](eletrica/esquema_ligacoes.svg) e pela [tabela de pinos](eletrica/PINOS.md).
5. **Programar** na ordem do [codigo/LEIA-ME.md](codigo/LEIA-ME.md).

## Decisões de projeto (e o porquê)

- **ESP32-S3.** É o que vocês têm, e sobra pino: 8 entradas analógicas no ADC1 para a barra, 2 I2C, e ainda o GPIO 10 para medir a bateria. O S3 tem USB nativo, mas este projeto grava pela porta "UART" e deixa os GPIO 19/20 livres.
- **Duas TB6612, uma por lado, com os canais em paralelo.** Cada lado tem 2 motores; com os dois canais juntos a ponte dá 2,4 A. O pior caso (2 motores travados) é 3,2 A: o código corta o motor se a roda travar por mais de 1 s.
- **Barra QTR-8A com passo de 7 mm.** Mais sensores e mais juntos que os 5 TCRT5000 do Robô 2 (passo de 14,5 mm). A linha sempre cobre algum sensor, então não existe faixa em que a média ponderada fica parada.
- **Sensores de cor 18 mm atrás da barra.** É a distância em que eles caem em cima da marcação verde no instante em que a barra vê o cruzamento.
- **Um multiplexador para 5 sensores I2C.** Os 3 TCS34725 e os 2 VL53L0X têm o mesmo endereço (0x29). O TCA9548A dá um canal para cada. O MPU6050 fica sozinho no outro I2C, para o giro ser lido rápido.
- **Laser baixo e ultrassom alto na frente.** O VL53L0X a 18 mm do chão enxerga a vítima (40 a 50 mm) com feixe estreito; o HC-SR04 a 45 mm vê o obstáculo, mesmo transparente, onde o laser falharia.
- **Pinça com engrenagens.** Os dois mordentes fecham juntos: a bola não precisa estar no centro exato para ser pega, e fica centrada para passar por cima da parede.
- **Buzzer pelo transistor BC337** (GPIO 45), e resistor e transistor embaixo do S3, no vão da barra fêmea: a placa 5 x 7 não tem outro espaço.

## Limitações conhecidas

- **Orçamento no limite.** Comprando tudo, passa dos R$ 400; pegando rodas e uma ponte H da escola, cabe.
- **Raio de giro de 112 mm.** Cabe no Estadual (linha a 115 mm da parede), não na Nacional (100 mm).
- **LiPo pede cuidado:** carregar só com balanceador, nunca abaixo de 3,3 V por célula (o GPIO 10 mede), guardar em saco antichama.
- **Pinos da placa N16R8:** GPIO 35, 36 e 37 são da memória PSRAM e não podem ser usados. O LED RGB fica no GPIO 38 (v1.1) ou 48 (v1.0 e clones): se o seu for no 48, o botão muda para o 42.
- **Módulos genéricos variam** (QTR, TCS34725, VL53L0X, TB6612): medidas marcadas "CONFERIR" no [3d/LEIA-ME.md](3d/LEIA-ME.md).

## Regras da OBR que o projeto atende

Alça ✓ · um botão de iniciar visível + uma chave de energia ✓ · Wi-Fi e Bluetooth desligados ✓ · lasers VL53L0X são classe 1 (a regra aceita classe 1 e 2: **leve o datasheet**, p. 13) ✓ · cabe na passagem ✓.

**Ponto AMBÍGUO: a barra QTR-8A.** A regra proíbe "componentes, câmeras e sensores especificamente projetados ou comercializados para completar qualquer tarefa principal" da OBR (p. 13). A QTR-8A é um sensor de refletância genérico, que só entrega tensões analógicas (quem segue a linha é o programa de vocês), e muitas equipes usam; mas ela é vendida pensando em seguidor de linha, e o texto não diz onde fica o limite. A pergunta à organização está no rascunho de e-mail de [../00-regras/CONFORMIDADE.md](../00-regras/CONFORMIDADE.md). Se a resposta for "não pode", dá para trocar a barra por 5 TCRT5000 como no Robô 2: seria preciso refazer o bloco de sensores e religar os pinos da barra; o resto do robô fica igual.
