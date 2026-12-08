# Relatório de testes do Robô 5

> **Tudo aqui é do simulador.** Nenhuma peça foi impressa e nenhum teste foi feito num robô de verdade. O simulador roda o programa real (as 7 abas de `codigo/robo5`, compiladas para o PC) num robô montado a partir do CAD, com a física do MuJoCo e o árbitro da regra de 2026. Ele mostra se a lógica e a geometria fazem sentido. Ele não garante que o robô real faça o mesmo (seção 4).

## 1. Como foi testado

- **Simulador:** `07-simulador`. O CAD (`3d/gerar_robo5.py`) exporta o robô: massa e inércia de cada peça, pedaços de colisão, posição dos 12 sensores e dos 2 motores. Os parafusos entram como metal.
- **Programa:** o mesmo sketch que vai para o ESP32-S3, sem nenhuma mudança para o simulador.
- **Sementes:** cada semente sorteia o ruído dos sensores e as diferenças entre os motores (±6 % na constante, ±25 % no atrito). O robô não anda reto com o mesmo comando nos dois lados, como na vida real. Uma mudança só foi aceita quando passou em várias sementes.
- **Árbitro:** pontos da regra (checkpoint, lombada, gap, rampa, obstáculo, gangorra, interseção, chegada) e falha de progresso automática quando o robô sai da arena por 0,5 s ou fica parado 10 s.
- **Para repetir:** `python testes/testar_robo5.py` na pasta `07-simulador` (opções no [codigo/LEIA-ME.md](codigo/LEIA-ME.md)).

## 2. Resultados finais

### Com a roda boba (a versão padrão)

Com o CAD e o programa finais (06/12/2026), depois dos itens 12 a 16 da seção 3:

| Pista | O que tem | Sementes | Resultado |
|---|---|---|---|
| `r5_n2_sem_sala` | zigue-zague, lombada, rampa de 25° (subida e descida), cruzamento com verde, gap, gangorra, curvas, cruzamento sem verde, obstáculo, canto vivo, linha ondulada e chegada | 1 a 12 | **9 de 12 com 240 pontos** (o máximo). As outras 3 chegaram ao fim depois de 1 ou 2 falhas de progresso (218, 235 e 229 pontos) |
| `r5_verdes` | cruzamento sem verde (reto), verde depois do cruzamento (reto), verde à direita, verde à esquerda | 1 a 6 | **6 de 6 com 105 pontos**, nenhuma falha |
| `r5_meia_volta` | beco sem saída (verde dos dois lados) | 1 a 8 | **7 de 8 com 75 pontos**; a semente 3 chegou com 1 falha (70 pontos) |

As falhas que sobraram:

- **Semente 2 (zigue-zague):** numa quina, o programa decidiu "gap" em vez de "curva" e saiu reto em diagonal. A regra de curva ou gap olha o rumo dos últimos 100 mm e foi ajustada com os TCRT a 62 mm do eixo; a 37,5 mm a quina passa embaixo da fileira em outro momento. O mais provável é que seja ajuste do programa (DECISOES, seção 7), não da mecânica.
- **Semente 3 da meia-volta:** no giro de 180°, o eixo escorregou ~36 mm para o lado (seção 4) e a fileira terminou fora da linha. A busca foi para o lado errado e achou a linha do cruzamento.
- **Sementes 11 e 12:** saíram da arena uma vez e voltaram ao checkpoint.

### Com o patim (pasta `versao-patim/`, a anterior)

Mesmo programa, com `D_TCRT_EIXO = 62` e `D_TCS_EIXO = 45`, antes da troca:

| Pista | Sementes | Resultado |
|---|---|---|
| `r5_n2_sem_sala` | 1 a 12 | **12 de 12 com 240 pontos**, nenhuma falha |
| `r5_verdes` | 1 a 6 | **6 de 6 com 105 pontos**, nenhuma falha |
| `r5_meia_volta` | 1 a 8 | **8 de 8 com 75 pontos**, nenhuma falha |

**No simulador, o patim foi melhor.** Com a roda boba o robô perde a linha no pé da rampa (a roda boba sobe primeiro e a fileira fica no ar), escorrega no giro parado e a regra de curva ou gap precisa de ajuste. Vale testar as duas no robô de verdade: o patim é um parafuso.

### Lombadas

A regra deixa a lombada ter "qualquer formato" até 1 cm de altura (p. 29). Foram testados 7 formatos, cada um num ladrilho com partida e chegada (roda boba):

| Pista | Altura | Flanco | Sementes | Resultado |
|---|---|---|---|---|
| `r5_lombada_05mm_79graus` | 5 mm | 79° (quase um degrau) | 1 a 4 | passa (4 de 4) |
| `r5_lombada_06mm_72graus` | 6 mm | 72° | 1 a 4 | passa (4 de 4) |
| `r5_lombada_08mm_39graus` | 8 mm | 39° | 1 a 4 | passa (4 de 4) |
| `r5_lombada_10mm_27graus` | 10 mm | 27° | 1 a 4 | passa (4 de 4) |
| `r5_lombada_10mm_34graus` | 10 mm | 34° | 1 a 4 | passa (4 de 4) |
| `r5_lombada_10mm_45graus` | 10 mm | 45° | 1 a 4 | passa (4 de 4 sozinha; no lote das 7 seguidas, a semente 3 teve 1 falha depois da lombada) |
| `r5_lombada_10mm_73graus` | 10 mm | 73° (quase um degrau) | 1 a 4 | **não passa** |

Antes da correção do item 13, com o fundo do bloco todo a 3,65 mm, o robô ficou parado em cima das lombadas de 5 e de 8 mm em 3 das 24 rodadas, e em outras 5 só passou na segunda tentativa.

**Por que a de 10 mm a 73° não passa:** uma roda sobe um degrau vertical de altura até `h = r × (1 − 1/√(1 + μ²))` quando é ela que empurra, e bem menos quando é empurrada. Com a roda boba, quem para primeiro é a rodinha de 25 mm: empurrada contra um degrau de 10 mm, ela precisaria de uma força 4,9 vezes o peso em cima dela. Com o patim, quem parava era a roda de 43 mm (r = 21,5 mm, μ = 1 dá 6,3 mm; para 10 mm precisaria de μ ≥ 1,58). Nas duas versões, a saída, se a arena de vocês tiver essa lombada, é a roda de 60 a 70 mm (opcional, [DECISOES.md](DECISOES.md), seção 9).

## 3. Problemas que o simulador achou, e o que mudou

Em ordem. Cada um foi resolvido e testado de novo em várias sementes.

| # | Problema | Causa | O que mudou |
|---|---|---|---|
| 1 | Lombada de borda reta travava o robô e o marcador de checkpoint prendia o bloco | TCRT a 4 mm do chão: o fundo do bloco ficava a 1,65 mm e a face da frente pegava na borda | TCRT a 6 mm (ainda ~60 % do sinal de pico), fundo do bloco a 3,65 mm e chanfro de 45° na frente até 12,5 mm |
| 2 | O patim tocava o chão no lugar errado | a calota do parafuso estava modelada de cabeça para baixo desde o começo | corrigido o centro da esfera no CAD |
| 3 | Degrau de 6 mm ainda travava em 2 de 4 sementes | primeiro um cone baixo deixava uma borda a 4 mm; depois, com o cone rente à face do bloco, o topo ficava a 6,45 mm, perto demais do degrau | nariz cônico de 45° até 9,45 mm, 3 mm à frente do bloco |
| 4 | Numa lombada, o robô girou 75° em cima dela | o robô balança, os TCRT mudam de altura e leem "preto" sem linha: o erro foi a −0,6 e virou uma "curva" | o MPU6050 mede a arfagem; depois de balançar, o último erro bom fica congelado até a linha aparecer limpa |
| 5 | Na crista da rampa, o robô saía torto (semente 5) | ele torce ~10° antes de o giro em X passar do limite de balanço | o rumo de referência é gravado quando a arfagem começa a mexer (1,2°), não quando o balanço dispara |
| 6 | Depois da gangorra, o robô saía da arena (semente 3) | a linha sumiu logo depois de balançar, e o programa tratou como gap: reto por 300 mm. Ali vinha uma curva | linha sumida logo depois de balançar: reto só até 150 mm, depois volta e gira para os dois lados |
| 7 | O robô serpenteava na subida da rampa (erro de +0,5 a −1,0, rumo de +19° a −18°) | o limitador de aceleração valia também para a direção, e o robô demorava a corrigir | o limite vale só para a média das rodas (que é o que empina o robô) |
| 8 | Chegada falsa e "linha" falsa no meio do percurso | o marcador laranja de checkpoint vira "vermelho" no TCS e "linha" nos TCRT, porque o bloco sobe no disco | a chegada exige os 2 TCS (o disco de 30 mm só cabe embaixo de um); a volta do desvio é confirmada pelo TCS |
| 9 | Os conectores dos TCRT batiam no ultrassom da frente; mexer no suporte dele fez o cristal do HC-SR04 bater | os TCRT subiram de 4 para 6 mm do chão (item 1), e os conectores dobram por baixo do ultrassom | ultrassom e tampo subiram 2 mm; o suporte voltou ao desenho original |
| 10 | No beco sem saída, o robô virou para um lado só e saiu da arena (semente 1) | a decisão era tomada no instante em que a fileira tocava o cruzamento, e os TCS mal tinham entrado no quadrado verde. A margem era de 1 ou 2 leituras de cor, e a mudança de massa do item 11 bastou para um lado chegar atrasado | antes de decidir, o robô anda mais 8 mm lendo as cores (os TCS continuam em cima do quadrado) |
| 11 | Três parafusos não tinham onde entrar (achado ao escrever a montagem) | o teste de interferência do CAD não modelava parafusos | o CAD passou a modelar cabeça e haste de cada parafuso. Mudou: a frente do bloco e a coluna da frente dividem um M3 x 25; um furo na aba do suporte lateral; parafuso de cabeça chata embaixo das baterias |

Depois dos itens 10 e 11, todas as pistas foram rodadas de novo (resultados do patim, seção 2).

Depois, a pedido da equipe, o patim foi trocado pela roda boba de 1" dos kits de chassi 2WD (DECISOES, seção 3). Isso trouxe problemas novos:

| # | Problema | Causa | O que mudou |
|---|---|---|---|
| 12 | A rodinha girando ocupa um círculo de Ø45 mm em volta do eixo do garfo | não cabe embaixo do bloco nem atrás dele | roda boba em cima da ponta da base (y = 90); o bloco recuou: TCRT a 37,5 mm do eixo (eram 62) e TCS a 20,7 (eram 45). O robô ficou 11 mm mais comprido e o raio de giro foi a 109 mm |
| 13 | Com a roda boba, o robô ficava parado em cima de lombadas de 5 e 8 mm, com as rodas no ar. Na pista inteira, 10 de 11 sementes tiveram falha | o bloco recuado fica em cima do centro de massa. Lombada embaixo de um fundo reto atrás do centro de massa faz o robô tombar para a frente na roda boba, e as rodas perdem o chão | atrás da janela dos TCRT, o fundo sobe a 45° até 10,5 mm; os TCS subiram para 11,3 mm (mais alto bate na presilha do N20) |
| 14 | No alto da rampa, o robô parou com o canto do bloco apoiado no ladrilho de cima (semente 2) | o canto de trás da parte baixa do bloco ficava só 1 mm à frente do centro de massa, e o bloco segurava 58 % do peso | baterias 5 mm para trás (`Y_BAT` 40): centro de massa a 31,2 mm. Na pista inteira, de 6 para 9 sementes limpas em 12 (e as 12 chegando ao fim) |
| 15 | A ferramenta de teste parava sem aviso no último formato de lombada | a descrição da pista tem "μ ≥", que o console do Windows (cp1252) não escreve | `testar_robo5.py` troca o caractere que o console não escreve |
| 16 | O simulador não tinha peça que gira solta | só havia motor e servo | junta `"livre"` (dobradiça com atrito pequeno): o garfo gira no eixo vertical e a rodinha no eixo dela |

## 4. O que o simulador não garante

- **Dados dos motores:** os N20 genéricos não têm datasheet. Rotação e torque vêm de anúncios e de um N20 parecido (ServoCity, relação 150:1, 12 V). Meça a rotação real com comando fixo e ajuste `MM_S_POR_UNIDADE`.
- **Atrito:** borracha 1,0 e PLA 0,3 são estimativas. O limite da lombada (seção 2) depende dele: com borracha mais aderente, o robô sobe um pouco mais.
- **Cores:** os números ópticos dos materiais são de datasheet. O verde, o vermelho e o laranja da arena de vocês, com a luz do local, podem cair em outro lugar. Calibre com `DEPURAR_COR`.
- **Arena perfeita:** sem degrau entre ladrilhos, fita sem bolha, chão sem poeira.
- **Tempo de processamento:** o ESP32 simulado roda no PC e o tempo de CPU é estimado (±50 %). O programa usa ~500 Hz no `tick()`, longe do limite.
- **Montagem:** folgas, parafuso mais ou menos apertado e fio puxando a placa não existem no simulador.
- **Roda boba:** a altura (33,5 mm), os furos e principalmente o desvio entre o eixo do garfo e o eixo da rodinha (9 mm) são estimados: os anúncios não dão o desvio. Meça a de vocês.
- **Giro parado com a roda boba:** no simulador, o robô trepida (~200 Hz) no começo do giro, o garfo demora a alinhar e o eixo escorrega até 36 mm para o lado num giro de 180°. Parte disso vem do modelo: rodas e rodinha são cilindros rígidos que tocam o chão nas duas bordas, e um pneu de verdade amortece. O empurrão de lado quando o garfo vira ("carrinho de supermercado") existe de verdade. Com o patim isso não acontecia.
- **Pé da rampa com a roda boba:** a roda boba sobe primeiro e o robô inclina com as rodas ainda embaixo. Os TCRT, entre as rodas e a roda boba, ficam até ~22 mm acima do chão e perdem a linha por ~80 mm. O programa trata isso como "linha sumiu depois de balançar" (reto 150 mm). Antes de as baterias irem para trás, na semente 10 o robô repetiu isso 4 vezes no pé da rampa e terminou tombado do lado dela; na rodada final, passou.

## 5. Próximos testes, no robô de verdade

1. Roda boba: medir altura, furos e desvio (MONTAGEM) e girar o garfo com a mão depois de montada.
2. Fatia de teste R5-00: o TCRT encaixa justo?
3. Altura dos TCRT com o robô no chão: 6 mm?
4. Rodas no ar: as duas giram para a frente?
5. `Calibracao da linha ok` na serial, com diferença grande entre o branco e o preto em todos os sensores.
6. Medir `MM_S_POR_UNIDADE` (2 s com comando 0,4).
7. Reta e curva de 90° com `VEL_BASE` 0,30; ajustar `KP` e `KD`.
8. Cores com `DEPURAR_COR`: verde, vermelho, preto, branco **e o marcador laranja**.
9. Giro de 90° e de 180° parado: o ângulo fecha? Marque o chão embaixo do eixo: com a roda boba, ele sai do lugar no giro?
10. Lombada de vocês, rampa de 25° (subir e descer) e gangorra. No pé da rampa, veja na serial se a linha some.
11. Obstáculo de 120 mm (o maior da regra) e de 50 mm.
12. Pista inteira, cronometrada, várias vezes. Anotar cada falha e a mensagem da serial antes dela.
