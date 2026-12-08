# Manual de montagem do Robô 5 — Inicial

Tempo: ~4 h de montagem (com a solda da placa ilhada). A impressão são ~122 g de PLA; o tempo certo o fatiador mostra. Em cada imagem, a **peça nova aparece colorida** e o que já foi montado aparece em cinza.

> Nada deste robô foi montado ainda. Tudo aqui saiu do CAD e do simulador. Onde está escrito **CONFERIR**, meça a peça de vocês com o paquímetro antes de imprimir.

> Este manual é da versão com **roda boba**. Para a versão com **patim**, use as peças e as imagens de [versao-patim/](versao-patim/) e as diferenças do [versao-patim/LEIA-ME.md](versao-patim/LEIA-ME.md) (passos 2, 3 e 6 e os parafusos).

> Querem testar antes de soldar a placa ilhada? O [protótipo com protoboard](prototipo-protoboard/TUTORIAL.md) usa este manual pulando os passos 5 e 8.

## Antes de começar

**Ferramentas:** chave Phillips pequena, chave de fenda pequena (para soltar as linguetas), alicate de corte, ferro de solda, multímetro, paquímetro, fita dupla-face de espuma e abraçadeiras de nylon de 2,5 mm.

**Parafusos:** 28 parafusos M3 de cabeça panela (16 de 8 mm, 8 de 10 mm e 4 de 12 mm), 2 M3 x 8 de **cabeça chata** (escareada) e 4 arruelas lisas M3 (para a roda boba). Os furos das peças impressas são de 2,5 mm: o parafuso abre a rosca no plástico. **Nenhum parafuso vai nos sensores de linha e de cor.**

**Peças impressas** (PLA, camada 0,2 mm, modo econômico). Arquivos em [3d/imprimir/](3d/imprimir/):

| Código | Peça | Qtd | Massa | Paredes / preenchimento | Como deitar na mesa |
|---|---|---|---|---|---|
| R5-00 | Fatia de teste do encaixe do TCRT | 1 | 4,7 g | 3 / 15 % | como sai do arquivo. **Imprima primeiro** |
| R5-01 | Placa base | 1 | 35,0 g | 3 / 15 % | de cabeça para baixo (berços para cima), sem suporte |
| R5-02 | Presilha do N20 | 2 | 1,8 g | 3 / 15 % | face de baixo na mesa |
| R5-03 | Bloco de sensores | 1 | 21,6 g | 3 / 15 % | fundo na mesa, sem suporte |
| R5-04 | Suporte do ultrassom do lado | 1 | 3,9 g | 2 / 10 % | deitado, face da frente na mesa |
| R5-05 | Coluna | 4 | 1,3 g | 2 / 10 % | em pé (ou espaçador M3 de 25 mm) |
| R5-06 | Tampo | 1 | 40,0 g | 2 / 10 % | face de baixo na mesa |
| R5-07 | Alça | 1 | 8,8 g | 3 / 15 % | deitada (arco na mesa) |
| R5-08 | Suporte do ultrassom da frente | 1 | 2,7 g | 2 / 10 % | de cabeça para baixo (aba na mesa) |
| R5-10 | Calço da roda boba | 1 | 1,2 g | 100 % | face de baixo na mesa. São 2,4 mm para a roda boba de 33,5 mm: **meça a de vocês antes** (abaixo) |

A massa é a estimada pelo CAD. Total do robô: ~122 g; com a fatia de teste, ~127 g. Por que 3 paredes no bloco: as linguetas que seguram os sensores têm 1,2 mm, ou seja, 3 linhas de 0,4 mm. Com 2 paredes elas saem ocas e quebram.

![Peças para imprimir](imagens/robo5_pecas_para_imprimir.png)

### Teste de encaixe (R5-00)

A fatia tem um bolso de TCRT5000 com a trava e a lingueta, igual ao do bloco. Encaixe um módulo seu:

- **Justo e firme, sem folga:** imprima o bloco.
- **Não entra ou a lingueta não fecha:** meça a placa do TCRT e mude `PCB_TCRT` em `3d/gerar_robo5.py` (o padrão é 14,0 x 32,0 x 1,6 mm). Rode o gerador e imprima a fatia de novo.
- **Entra frouxo:** diminua `FOLGA_PCB` (padrão 0,2 mm de cada lado).

O mesmo vale para o TCS34725 (`PCB_TCS`, padrão 20,4 x 20,4 mm): meça antes. Placas de fabricantes diferentes mudam até 1 mm.

### Roda boba: meça antes de imprimir a base

As medidas da roda boba saíram de anúncios, e cada loja dá um número (altura de 32 a 35 mm, por exemplo). Com o paquímetro:

1. **Altura:** a roda boba em pé na mesa, com a rodinha embaixo. Da mesa até o topo da chapa: `RB_ALTURA` (CAD: 33,5 mm). Muda só o calço R5-10.
2. **Furos da chapa:** distância entre os centros, nos dois sentidos: `RB_FUROS` (CAD: 30 x 24 mm). Se der 29 x 23, mude antes de imprimir a base.
3. **Desvio do garfo:** na horizontal, do rebite do meio (o centro do giro) até o centro do eixo da rodinha: `RB_DESVIO` (CAD: 9 mm, estimado; nenhum anúncio dá).
4. **Rodinha:** diâmetro e largura: `RB_D_RODA` e `RB_L_RODA` (CAD: 25 x 12,7 mm).

Mude no começo de `3d/gerar_robo5.py` e rode de novo. Se o desvio ou a rodinha forem maiores, o gerador recua o bloco de sensores sozinho, e o terminal avisa se a rodinha girando bater em alguma coisa. Depois, mude também `D_TCRT_EIXO` e `D_TCS_EIXO` no código (o terminal mostra os valores novos na primeira linha).

## Passo 1 — Motores na placa base

![Passo 1](imagens/montagem/robo5_passo_01.png)

1. **Solde os fios nos dois N20 antes**, com uns 15 cm: depois de presos, os terminais ficam difíceis de alcançar. Marque com caneta qual fio é o "+".
2. Deite cada motor no berço da placa base, com a caixa de redução para fora (o eixo sai do lado da roda).
3. Feche com a presilha (R5-02) por baixo: 2 parafusos M3 x 10 em cada uma. O motor tem que ficar justo, sem girar no berço.

## Passo 2 — Rodas e roda boba

![Passo 2](imagens/montagem/robo5_passo_02.png)

1. Encaixe as rodas de 43 mm no eixo D, deixando ~1,5 mm entre a roda e a caixa do motor. Encostada, a roda raspa e o motor perde força.
2. **Roda boba:** ela vai **em cima** da ponta da frente da placa base, com o garfo descendo pelo furo grande. Ela tem ~33 mm de altura e a base fica a 26,8 mm do chão: por baixo não cabe. Ordem, de baixo para cima: base, calço R5-10, chapa da roda boba.
3. Prenda com 4 parafusos M3 x 8 de cima, com uma arruela embaixo de cada cabeça (o furo da chapa tem 4 a 5 mm e a cabeça do M3 tem 5,6). O parafuso abre a rosca na base.
4. **Gire o garfo com o dedo:** ele tem que dar a volta inteira sem raspar no furo da base. Se raspar, aumente `RB_FURO_BASE` (31 mm) e imprima a base de novo.

## Passo 3 — Sensores no bloco e bloco embaixo da base

![Passo 3](imagens/montagem/robo5_passo_03.png)

1. **TCRT5000 (5 unidades):** cada módulo entra no seu bolso com o **sensor virado para o chão** e a placa para a frente (os pinos ficam na frente do bloco). Apoie a placa na trava fixa e empurre o outro lado até a lingueta estalar. Para tirar, empurre a lingueta para fora com a chave de fenda pequena.
2. **TCS34725 (2 unidades):** nos 2 bolsos de trás, com o chip e o LED virados para o chão e a **barra de pinos para a frente**. Mesmo encaixe de trava e lingueta.
3. Ligue os jumpers fêmea nos pinos **antes** de prender o bloco. Os dos TCRT sobem pela janela da placa base (logo atrás da roda boba) e dobram para trás por cima dela; os dos TCS sobem pelo rasgo de trás. Com a roda boba, os TCS ficam 3,3 mm mais altos e o topo do conector deles chega a ~3,5 mm da placa ilhada: use jumper de fio flexível e dobre o fio para trás logo na saída do conector, antes de pôr a placa ilhada.
4. Prenda o bloco embaixo da placa base com os **4 parafusos M3 x 12**, de cima para baixo. Eles abrem a rosca nas orelhas do bloco.
5. **Gire a roda boba com a mão:** a rodinha não pode encostar no bloco em nenhuma posição (o CAD deixa 1,5 mm).
6. **Confira a altura:** com o robô no chão, a face dos TCRT tem que ficar a ~6 mm da mesa e a dos TCS a ~11 mm (8 mm na versão com patim). Quem decide a altura da frente é a roda boba: se ela for mais alta ou mais baixa que 33,5 mm, a frente sobe ou desce junto (cada 1 mm na roda boba muda ~0,5 mm nos TCRT). Meça e ajuste `RB_ALTURA`: só o calço muda.

## Passo 4 — Ultrassom do lado direito

![Passo 4](imagens/montagem/robo5_passo_04.png)

1. **Dobre os 4 pinos do HC-SR04 a 90°, para trás**, antes de encaixar: retos, eles batem na coluna.
2. O sensor entra no suporte (R5-04) pelos dois transdutores (os "olhos"), sem parafuso.
3. Prenda a aba do suporte na placa base com 2 parafusos M3 x 8. O furo grande do meio da aba passa por cima da cabeça do parafuso da frente do bloco. O sensor olha para a **direita**: o robô contorna o obstáculo com ele do lado direito.

## Passo 5 — Placa ilhada

![Passo 5](imagens/montagem/robo5_passo_05.png)

Monte a placa ilhada 7 x 9 cm na bancada, seguindo o desenho [eletrica/placa_ilhada.svg](eletrica/placa_ilhada.svg) e a tabela [eletrica/PINOS.md](eletrica/PINOS.md):

1. Barras de pinos fêmea para o ESP32-S3 (2 x 22) e para a TB6612 (2 x 8): o ESP e a ponte H saem da placa sem dessoldar nada.
2. O ESP32-S3 fica com o **USB para trás**: dá para gravar o programa com o robô montado.
3. O **MPU6050 deitado**, com o eixo X para a direita do robô e o Y para a frente (o desenho do eixo vem impresso no módulo). O código conta com essa posição.
4. Divisores do ECHO dos dois ultrassons (1 kΩ em série e 2,2 kΩ para o GND) e o da bateria dos motores (47 kΩ e 10 kΩ, no GPIO 7).
5. **Antes de ligar o ESP32:** alimente o regulador com a bateria 2S e gire o trimpot até o multímetro marcar **5,0 V** na saída. Um regulador novo pode sair de fábrica com 12 V ou mais e queimar o ESP32 na hora.
6. Prenda a placa nos 4 ressaltos da placa base com 4 parafusos M3 x 8. Se os furos dos cantos da placa de vocês forem de 2 mm, abra com broca de 3 mm. O CAD conta com eles a 3 mm das bordas: **CONFERIR**.

Os esquemas completos: [ligações](eletrica/esquema_ligacoes.svg) e [alimentação](eletrica/alimentacao.svg).

## Passo 6 — Colunas, tampo e ultrassom da frente

![Passo 6](imagens/montagem/robo5_passo_06.png)

1. **Colunas:** as 4 parafusadas na placa base, por baixo, com M3 x 8.
2. Prenda o HC-SR04 da frente no suporte R5-08, com os pinos também dobrados para trás, e o suporte **embaixo do tampo**, com 2 parafusos M3 x 10. O ultrassom fica pendurado no tampo, olhando para a frente.
3. Passe os fios para cima pelas janelas do tampo e feche o tampo nas colunas: M3 x 8 comum nas 2 de trás e **M3 x 8 de cabeça chata nas 2 da frente**. Os furos da frente têm escareado: a cabeça fica rente, porque os suportes das baterias ficam em cima dela.

## Passo 7 — Baterias, chave e botão

![Passo 7](imagens/montagem/robo5_passo_07.png)

1. **Suporte de 3 x 18650 (motores) e de 2 x 18650 (eletrônica)** na bandeja do tampo, presos com fita dupla-face de espuma ou velcro. A borda da bandeja segura os dois de lado. As baterias ficam em cima de propósito: elas são o maior peso do robô e decidem o centro de massa (ver [DECISOES.md](DECISOES.md)).
2. **Chave de 2 polos (DPDT, 6 terminais)** no rasgo retangular do tampo: um polo corta o + da 3S, o outro o + da 2S. A regra deixa uma chave só (p. 14), e com ela uma alavanca desliga tudo.
3. **Ligue o negativo das duas baterias juntos no GND.** Sem o GND comum a TB6612 não entende os sinais do ESP32 e os motores não andam, ou andam sozinhos.
4. Botão INICIAR de 16 mm no furo redondo: um terminal no GPIO 10 e o outro no GND (o código liga o resistor interno).

## Passo 8 — Alça

![Passo 8](imagens/montagem/robo5_passo_08.png)

Alça (R5-07) no tampo com 2 parafusos M3 x 10. Ela é obrigatória (regra p. 14) e serve para pegar o robô sem encostar nos fios.

## Primeiro teste (na bancada, rodas no ar)

1. **Sem as baterias:** grave o programa pelo USB ([codigo/LEIA-ME.md](codigo/LEIA-ME.md)). Abra o Monitor Serial em 115200. Tem que aparecer:
   ```
   Robo 5 | MPU6050 ok | TCS esq ok | TCS dir ok | bateria ... V
   ```
   Onde aparecer `FALTA`, confira os fios daquele sensor (SDA e SCL trocados é o erro mais comum).
2. **Com as baterias e o robô de rodas para cima:** aperte INICIAR. As duas rodas têm que girar **para a frente**. A que girar ao contrário: troque `INVERTE_ESQ` ou `INVERTE_DIR` no código, ou inverta os dois fios do motor.
3. **No chão, em cima de uma linha:** aperte INICIAR. O robô gira ~30° para cada lado (é a calibração dos TCRT) e começa a seguir. Na serial deve aparecer `Calibracao da linha ok`. Se aparecer `RUIM`, os TCRT não viram diferença entre o preto e o branco: confira a altura (passo 3) e os fios.
4. Meça a velocidade real e ajuste `MM_S_POR_UNIDADE` (instruções no [codigo/LEIA-ME.md](codigo/LEIA-ME.md)). Sem isso o gap, o desvio e o verde erram as distâncias.

## Cuidados

- **Recarregue a 2S quando ela chegar a ~6,8 V.** Abaixo disso o regulador não segura os 5 V e o ultrassom começa a medir errado (conta no [CALCULOS.md](CALCULOS.md)).
- As baterias 18650 saem do suporte para carregar, no carregador próprio. Nunca carregue em série dentro do robô.
- Não aperte demais os parafusos nas peças impressas: o plástico espana. Encostou e firmou, parou.
