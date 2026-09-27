# Robô 4 — Visão (Raspberry Pi 5 + câmera + base do Robô 3)

![Robô 4 montado](imagens/robo4_iso.png)

O robô com visão computacional. É o **Robô 3 inteiro** (chassi 4x4, barra QTR-8A, sensores de cor, lasers, garra com engrenagens) com um andar em cima para um **Raspberry Pi 5** e uma **câmera grande-angular de 160°**. O Pi enxerga (linha, marcações, vítimas, triângulos, saída) e decide; o ESP32-S3 continua cuidando do tempo real (motores, giroscópio, servos, sensores). Se a visão falhar num trecho, o robô ainda tem todos os sensores do Robô 3 para seguir em frente.

## Resumo

| | |
|---|---|
| Cérebro | Raspberry Pi 5 (2 GB basta) com cooler ativo, Python + OpenCV |
| Tempo real | ESP32-S3-DevKitC-1, ligado ao Pi por um cabo USB (energia, comandos e gravação) |
| Câmera | OV5647 com lente de 160°, no canto dianteiro esquerdo, 40° para baixo |
| Base | a do Robô 3: 4 N20 300 rpm (4x4), 2 TB6612, QTR-8A, 3 TCS34725, 2 VL53L0X, HC-SR04, MPU6050, TCA9548A |
| Garra | a do Robô 3: braço em U + pinça com dois mordentes engrenados, microchave e cobre |
| Energia | LiPo 2S 2200 mAh; step-down 1 (3 A) para servos e ultrassom; step-down 2 (5 A, XL4005) só para o Pi |
| Estrutura | 17 peças diferentes (26 no total), ~228 g de PLA |
| Tamanho | 157 x 195 x 159 mm (largura x comprimento x altura, garra recolhida) |
| Massa estimada | ~635 g |
| Compra | R$ 1.720,40 comprando tudo; **R$ 1.305,90 a mais que o Robô 3** (Pi, cooler, cartão, câmera, cabos, step-down de 5 A, LiPo maior) |

## Por que o Pi 5, e não o Pi 4

| | Pi 4 (2 GB) | Pi 5 (2 GB) |
|---|---|---|
| Preço na RoboCore (set/2026) | R$ 949,90 | **R$ 914,90** |
| Desempenho em OpenCV | 1x | ~2 a 3x |
| Portas de câmera | 1 | 2 |
| O que exige | fonte 5 V 3 A | **cooler ativo** (R$ 49,90) e fonte 5 V forte; cabo de câmera de 22 vias |

O Pi 5 sai mais barato e é bem mais rápido: é o recomendado. Visão sem rede neural roda folgada em 2 GB. Se a escola já tiver um Pi 4, ele serve: o andar tem os furos padrão (58 x 49 mm), a câmera usa o cabo comum de 15 vias, e o resto do robô não muda.

## O que ele faz na arena

| Desafio | Como o robô resolve |
|---|---|
| Seguir linha | a câmera vê a linha **à frente** (curva chegando, zigue-zague) e o Pi manda a direção; a QTR-8A fica de reserva e para confirmar |
| Verde (interseção, beco) | o Pi acha os quadrados verdes pela cor (HSV) antes do cruzamento e já sabe para onde virar; os TCS34725 do chão confirmam |
| Gap, lombada, rampa, gangorra | mesma mecânica do Robô 3 (4x4, MPU6050); a câmera vê onde a linha volta depois do gap |
| Obstáculo | HC-SR04 (vê transparente) + laser do lado para contornar; a câmera acha a linha depois |
| Sala de resgate | a lente de 160° vê boa parte da sala de uma vez: acha vítimas (círculo prata que brilha / círculo preto), triângulos (verde e vermelho) e a faixa preta da saída |
| Resgate | a garra do Robô 3, com a vítima identificada pela câmera e confirmada pelo cobre; o TCS34725 da frente confirma a cor do triângulo |
| Chegada | vermelho na câmera e nos sensores de cor do chão: para 5 s |

## A câmera no canto (e não no meio)

![Câmera no canto](imagens/montagem/robo4_passo_11.png)

A garra gira em torno de um eixo na frente do tampo, e a barra do braço em U varre o meio da frente do robô: qualquer câmera entre os braços ficaria no caminho em alguma posição. Por fora do braço esquerdo a garra nunca passa. O gerador 3D confere isso nas 3 posições da garra (pegar, soltar e carregar: livre nas três). Com a lente de 160° a câmera vê a linha e a sala mesmo fora do centro; o programa só precisa saber onde fica o "meio do robô" na imagem (uma calibração).

## Arquitetura

![Arquitetura](eletrica/arquitetura.svg)

- **Pi → ESP32:** comandos curtos (velocidade de cada lado, posição da garra, apitar).
- **ESP32 → Pi:** leituras dos sensores (barra, cores, distâncias, ângulos, bateria, botão), ~50 vezes por segundo.
- **Segurança:** se o Pi ficar 300 ms sem mandar nada, o ESP32 para os motores sozinho.

## Arquivos desta pasta

| Arquivo | O que tem |
|---|---|
| [MONTAGEM.md](MONTAGEM.md) | Os 9 passos do Robô 3 + o andar do Pi e a câmera |
| [ESTRATEGIA.md](ESTRATEGIA.md) | O que a câmera resolve, em que ordem desenvolver, e o plano B |
| [LISTA_DE_MATERIAIS.md](LISTA_DE_MATERIAIS.md) · [.csv](lista_de_materiais.csv) | Tudo o que o robô usa e o que custa a mais que o Robô 3 |
| [eletrica/](eletrica/) | [Arquitetura](eletrica/arquitetura.svg), [esquema do ESP32-S3](eletrica/esquema_ligacoes.svg), [alimentação](eletrica/alimentacao.svg), [placa ilhada](eletrica/placa_ilhada.svg), [pinos](eletrica/PINOS.md) |
| [CALCULOS.md](CALCULOS.md) | Contas, com o consumo do Pi (autonomia de ~45 min) |
| [3d/](3d/) | STL, robô montado e o gerador (que importa o do Robô 3) |
| [codigo/](codigo/) | Roteiro: preparar o Pi, o protocolo Pi–ESP32 e os testes. O código é da equipe |
| [CLAUDE.md](CLAUDE.md) | Contexto para continuar o projeto com o Claude |

## Decisões de projeto (e o porquê)

- **Pi decide, ESP32 executa.** Linux não é tempo real: uma pausa de 50 ms do sistema no meio de uma curva tira o robô da linha. O ESP32 fecha as malhas rápidas (PWM, giro) e obedece o Pi.
- **Um cabo USB entre os dois.** Leva os 5 V para o ESP32, os comandos (serial) e ainda grava o ESP32 pelo próprio Pi. Por isso o step-down não liga no pino 5V do S3: duas fontes juntas brigam.
- **Step-down separado para o Pi, com XL4005.** O Pi 5 puxa picos de 2 a 3 A e não pode ter a tensão derrubada pelos servos. O XL4005 aceita de 5 a 32 V na entrada: funciona com a LiPo até vazia (6,6 V). O XL4015, que parece igual no anúncio, pede 8 V ou mais.
- **LiPo de 2200 mAh.** Com o Pi (~7 W vendo), a de 1300 mAh do Robô 3 duraria pouco; a de 2200 dá ~45 min, umas 9 rodadas.
- **Botão e chave no andar do Pi**, em cima: o juiz vê de longe, como a regra pede.

## Limitações conhecidas

- **O Pi demora ~20 a 30 s para ligar.** Na falha de progresso, **não** declare "desligar e ligar" como procedimento: declare "apertar o botão" (o programa recomeça do zero sem reiniciar o Pi).
- **Cortar a energia do Pi pode corromper o cartão SD.** Deixe o sistema em modo só leitura (overlay) para a competição.
- **Wi-Fi e Bluetooth do Pi precisam ser desligados** e a equipe precisa provar (manual, p. 12): `dtoverlay=disable-wifi` e `dtoverlay=disable-bt` no `config.txt`. Leve o arquivo para mostrar.
- **Câmera sem reconhecimento pronto:** a regra proíbe câmeras que já identificam coisas sozinhas (p. 13). A OV5647 só entrega a imagem; quem reconhece é o código de vocês.
- **Raio de giro de 113 mm** (a lente da câmera é a peça mais longe): ok no Estadual (115 mm), não na Nacional (100 mm). A câmera foi recuada até caber: a lente de 160° tem 18 mm de altura.
- **Mesmo ponto ambíguo do Robô 3** sobre a barra QTR-8A (ver [CONFORMIDADE](../00-regras/CONFORMIDADE.md)); aqui ela é reserva, e o robô segue linha pela câmera se for preciso.

## Regras da OBR que o projeto atende

Alça ✓ · botão de iniciar visível + chave ✓ · rádio desligado e comprovável ✓ · lasers classe 1 com datasheet ✓ · câmera comum, sem identificação pronta ✓ · cabe na passagem ✓. Análise completa em [../00-regras/CONFORMIDADE.md](../00-regras/CONFORMIDADE.md).
