# CAD do Robô 5

Tudo sai de um script só, `gerar_robo5.py`: as peças para imprimir, o robô montado, as imagens, o modelo do simulador e as contas do centro de massa. Mude uma medida no começo do arquivo e rode de novo.

```
python gerar_robo5.py            (tudo, com as imagens: alguns minutos)
python gerar_robo5.py --rapido   (sem as imagens: para conferir medidas)
python gerar_robo5.py --patim    (a versão com o patim de parafuso no lugar da roda boba: grava em ../versao-patim/)
python gerar_robo5.py --protoboard   (o protótipo: 2 protoboards num andar em cima das baterias; grava em ../prototipo-protoboard/)
```

O apoio da frente é a **roda boba** (rodízio giratório de 1" dos kits de chassi 2WD). A versão `--patim` é a primeira, com o apoio na cabeça de um parafuso embaixo do bloco: o robô fica 11 mm mais curto e gira a 100 mm da parede (Nacional), mas precisa do parafuso de cabeça abaulada. **Cada versão grava na sua pasta:** a roda boba aqui (`imprimir/`, `montagem/`, `simulacao/`, `conferencia.json` e `../imagens/`, que o simulador e os geradores de documentos e do site leem), o patim em `../versao-patim/` (`3d/` e `imagens/`, com os nomes começando por `robo5_patim`). O que muda no patim está no [versao-patim/LEIA-ME.md](../versao-patim/LEIA-ME.md).

O `--protoboard` tira a placa ilhada e a alça e põe o andar das protoboards (R5-11) em 3 pilares (R5-12), com o ESP32, o MPU6050 e a TB6612 espetados nos furos do esquema ([prototipo-protoboard/TUTORIAL.md](../prototipo-protoboard/TUTORIAL.md)). Em `../prototipo-protoboard/3d/imprimir/` ficam só as 2 peças novas; as outras são as do robô. Com `--patim --protoboard` ele grava em `../versao-patim/prototipo-protoboard/`. A posição de cada furo vem de `furo_pb()`, o mesmo referencial do gerador do esquema.

Precisa do Python com `manifold3d`, `trimesh` e `numpy`, as mesmas bibliotecas dos outros robôs (`05-comum/cad`).

## O que ele gera

| Pasta | O que tem |
|---|---|
| `imprimir/` | um STL por peça, já deitado do jeito de imprimir (`_x2`, `_x4` = quantas imprimir), e a fatia de teste `R5-00` |
| `montagem/` | robô montado (`.glb` para ver no navegador, `.stl`) e `robo5_pecas.json` (peças, posições e etapas) |
| `simulacao/` | o robô para o `07-simulador` (corpos, pedaços de colisão, sensores e motores) |
| `../imagens/` | vistas do robô, explodida, peças para imprimir e os 8 passos da montagem |

No terminal ele confere:

- se cada peça é um sólido fechado, de um corpo só e com uma face plana na mesa;
- se alguma peça ou parafuso entra em outra (**todos os parafusos têm cabeça e haste no modelo**);
- se a rodinha da roda boba gira 360° sem bater em nada (o volume que ela varre quando o garfo gira);
- se o robô cabe na passagem da arena e gira sem raspar a 100 e a 115 mm da parede;
- o centro de massa contra a rampa de 26°, subindo e descendo.

## Meça antes de imprimir

Medidas de anúncio e de datasheet mudam de fabricante para fabricante. Com o paquímetro, confira:

| O quê | Constante | Valor no CAD | Se for diferente |
|---|---|---|---|
| Placa do TCRT5000 (largura, comprimento, espessura) | `PCB_TCRT` | 14,0 x 32,0 x 1,6 mm | mude e imprima a fatia R5-00 de novo |
| Do centro do sensor TCRT até a borda da placa | `TCRT_BORDA` | 5,0 mm | muda a posição do sensor no bolso |
| Placa do TCS34725 | `PCB_TCS` | 20,4 x 20,4 x 1,6 mm | mude e confira no bolso |
| Folga de cada lado da placa no bolso | `FOLGA_PCB` | 0,2 mm | encaixe frouxo: diminua; não entra: aumente |
| Roda (diâmetro, largura) | `R_RODA`, `L_RODA` | 43 x 19 mm (raio 21,5) | muda a altura de tudo; refaça a conta da rampa no CALCULOS |
| Roda boba: do chão ao topo da chapa, com a rodinha na mesa | `RB_ALTURA` | 33,5 mm (anúncios: 32 a 35) | muda só o calço R5-10: imprima de novo só ele (~1 g). Abaixo de 31,5 mm não cabe |
| Roda boba: furos da chapa, entre os centros | `RB_FUROS` | 30 x 24 mm | há versão de 29 x 23: mude e imprima a base de novo |
| Roda boba: do centro do giro (o rebite do meio) ao centro do eixo da rodinha, na horizontal | `RB_DESVIO` | 9 mm (**nenhum anúncio dá: estimado**) | muda o círculo que a rodinha varre girando: o gerador recua o bloco de sensores sozinho |
| Roda boba: rodinha (diâmetro, largura) | `RB_D_RODA`, `RB_L_RODA` | 25 x 12,7 mm | idem |
| Roda boba: o que gira logo embaixo da chapa (pista de baixo e alto do garfo) | `RB_FURO_BASE` | cabe num furo de 31 mm | se raspar no furo da base, aumente |
| Cabeça do parafuso-patim (só na versão `--patim`) | `H_CABECA`, `D_CABECA` | 1,65 x Ø5,7 mm | muda a altura dos sensores: a dos TCRT tem que dar 6 mm |
| Suportes das baterias | `BAT3`, `BAT2` | 60 x 77 x 21 e 41 x 77 x 21 mm | muda a bandeja do tampo e o centro de massa |
| Furos dos cantos da placa ilhada 7 x 9 | `FUROS_PLACA_ILHADA` | a 3 mm das bordas | furo de 2 mm: abra com broca de 3 mm |
| N20: comprimento da caixa + motor | `N20_COMP` | 26,5 mm | muda o berço |

## Imprimir no modo econômico

O filamento é compartilhado, então tudo foi pensado para gastar pouco: janelas de alívio, paredes finas onde não tem carga e nenhuma peça com suporte.

| Peça | Massa | Paredes | Preenchimento |
|---|---|---|---|
| R5-00 Fatia de teste | 4,7 g | 3 | 15 % |
| R5-01 Placa base | 35,0 g | 3 | 15 % |
| R5-02 Presilha do N20 (x2) | 1,8 g cada | 3 | 15 % |
| R5-03 Bloco de sensores | 21,6 g | **3** (linguetas de 1,2 mm) | 15 % |
| R5-04 Suporte do ultrassom do lado | 3,9 g | 2 | 10 % |
| R5-05 Coluna (x4) | 1,3 g cada | 2 | 10 % |
| R5-06 Tampo | 40,0 g | 2 | 10 % |
| R5-07 Alça | 8,8 g | 3 | 15 % |
| R5-08 Suporte do ultrassom da frente | 2,7 g | 2 | 10 % |
| R5-10 Calço da roda boba | 1,2 g | — | 100 % (são 2,4 mm) |
| R5-09 Arruela cônica do patim (só na versão `--patim`) | 0,1 g | — | 100 % |

PLA, camada de 0,2 mm, sem suporte em nenhuma peça. Total do robô: **~122 g** (com a fatia de teste, ~127 g). A massa é a estimada pelo CAD; o fatiador dá o valor certo para as configurações de vocês. As colunas podem ser trocadas por espaçadores M3 de 25 mm.

**Ordem sugerida:** R5-00 (confere o encaixe) → R5-01 e R5-02 (confere o N20 no berço e a roda boba na ponta) → o resto.

## Fixação

Ver o [MONTAGEM.md](../MONTAGEM.md). Os pontos que não são óbvios:

- a roda boba fica **em cima** da ponta da base (ela tem ~33 mm de altura e a base está a 26,8 mm do chão), com o calço R5-10 no meio e o garfo descendo pelo furo de 31 mm. 4 M3 x 8 de cima, com arruela, rosca na base;
- o bloco vai preso por 4 M3 x 12 de cima, com rosca nas orelhas dele;
- o topo das colunas da frente usa parafuso de cabeça chata, porque os suportes das baterias ficam em cima;
- a aba do suporte do ultrassom do lado tem um furo para a cabeça do parafuso da frente do bloco.

Na versão `--patim`, a frente do bloco e as colunas da frente usam o mesmo parafuso (M3 x 25, de baixo) e o furo da aba fica no parafuso de trás.
