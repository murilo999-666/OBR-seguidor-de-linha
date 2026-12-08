# Robô 5: versão com patim

É o mesmo robô, com outro apoio na frente. No lugar da roda boba, o apoio é a **cabeça de um parafuso M3 x 8 de cabeça abaulada (ISO 7380)** embaixo do bloco de sensores. Ela desliza no chão, como um patim. O robô fica mais curto e gira num círculo menor: **é a versão para o Nacional**, que pede que o robô gire parado a 100 mm da parede (p. 24). No Regional (115 mm) as duas versões servem.

A versão com roda boba está na raiz da pasta do Robô 5. Os documentos gerais (DECISOES, RELATORIO, MONTAGEM, CALCULOS, LISTA, eletrica) estão lá e valem para as duas versões, com as diferenças desta página.

> Nada foi impresso nem montado. Os números saíram do CAD e do simulador.

## Roda boba ou patim

| | Roda boba (raiz da pasta) | Patim (esta pasta) |
|---|---|---|
| Apoio da frente | rodízio de 1" em cima da ponta da base | cabeça de parafuso embaixo do bloco, com um nariz cônico de 45° para subir a lombada |
| Tamanho | 153 x 184 x 98 mm | 153 x 173 x 98 mm |
| Massa | ~583 g | ~542 g |
| Raio de giro | 109 mm: Regional sim, **Nacional não** | 99 mm: Regional e Nacional |
| TCRT / TCS à frente do eixo | 37,5 / 20,7 mm | 62 / 45 mm |
| Altura dos TCS | 11,3 mm | 8 mm |
| Centro de massa | 31,2 mm à frente do eixo, 49 mm de altura | 31,0 mm à frente, 51 mm de altura (rampa de 26°: sobram 6,1 mm) |
| Simulador, pista do N2 (12 sementes) | 9 com pontuação máxima | **12 com pontuação máxima** |
| Simulador, verdes e beco | 6 de 6 e 7 de 8 | 6 de 6 e 8 de 8 |
| Programa | [codigo/robo5](../codigo/robo5/) | [codigo/robo5_patim](codigo/robo5_patim/) |

No simulador, o patim foi melhor (os detalhes estão no [RELATORIO.md](../RELATORIO.md), seção 2). O que ele perde: a cabeça do parafuso arrasta no chão em vez de rolar (atrito de ~0,3 da carga na frente, contra ~0,05 da rodinha; DECISOES, seção 3), então o robô gasta mais força para andar.

## O que tem aqui

| Pasta | O que tem |
|---|---|
| [3d/imprimir/](3d/imprimir/) | os STL desta versão. **Os nomes são iguais aos da roda boba, mas a base, o bloco, o tampo, o suporte do lado e a fatia de teste são diferentes: não misture as pastas** (presilhas, colunas, alça e suporte da frente são iguais) |
| [3d/montagem/](3d/montagem/) | o robô montado (GLB e STL) e a lista de peças |
| [3d/simulacao/](3d/simulacao/) | o modelo para o simulador (por enquanto o simulador só carrega o da roda boba) |
| [imagens/](imagens/) | vistas, explodida, peças e os 8 passos da montagem desta versão |
| [codigo/robo5_patim/](codigo/robo5_patim/) | o programa desta versão (sketch da Arduino IDE, 7 abas) |

Tudo aqui sai do gerador: `python 3d/gerar_robo5.py --patim`, rodado na pasta do Robô 5 (o gerador fica em `3d/` da raiz e grava nesta pasta).

| Frente | Lado | Embaixo |
|---|---|---|
| ![Frente](imagens/robo5_patim_frente.png) | ![Lado](imagens/robo5_patim_lado.png) | ![Embaixo](imagens/robo5_patim_baixo.png) |

## Peças para imprimir

PLA, camada de 0,2 mm, nenhuma com suporte. Paredes e preenchimento iguais aos da tabela do [MONTAGEM.md](../MONTAGEM.md).

| Peça | Qtd | Massa |
|---|---|---|
| R5-01 Placa base | 1 | 33,7 g |
| R5-02 Presilha do N20 | 2 | 1,8 g cada |
| R5-03 Bloco de sensores | 1 | 24,2 g |
| R5-04 Suporte do ultrassom do lado | 1 | 4,0 g |
| R5-05 Coluna | 4 | 1,3 g cada |
| R5-06 Tampo | 1 | 40,0 g |
| R5-07 Alça | 1 | 8,8 g |
| R5-08 Suporte do ultrassom da frente | 1 | 2,7 g |
| R5-09 Arruela cônica do patim (100 %, face larga na mesa) | 1 | 0,1 g |

Total: ~122 g (com a fatia de teste R5-00, ~127 g). Não tem o calço R5-10, que é da roda boba.

## Na compra

A [LISTA_DE_MATERIAIS.md](../LISTA_DE_MATERIAIS.md) é da versão com roda boba. Para o patim:

- **Não precisa:** a roda boba, as 4 arruelas lisas, 6 dos parafusos M3 x 8 de cabeça panela (os 4 da roda boba e os 2 de baixo das colunas da frente) e 2 dos M3 x 12.
- **A mais:** 2 parafusos M3 x 25 de cabeça panela (prendem a frente do bloco e a coluna da frente juntos) e 1 M3 x 8 de **cabeça abaulada** (ISO 7380), que é o patim.
- **Parafusos no total:** 22 de cabeça panela (10 de 8 mm, 8 de 10 mm, 2 de 12 mm e 2 de 25 mm), 2 M3 x 8 de cabeça chata e o M3 x 8 abaulado.

## Montagem

Siga o [MONTAGEM.md](../MONTAGEM.md) com as imagens desta pasta (`imagens/montagem/robo5_patim_passo_NN.png`). O que muda:

- **Passo 2:** só as rodas. Não tem calço nem roda boba.
- **Passo 3:** o parafuso-patim entra por baixo, passando pela arruela cônica R5-09, no fundo do bloco, com a cabeça para baixo. Atrás, o bloco é preso por 2 M3 x 12 de cima. A frente fica solta até o passo 6. Pule o "gire a roda boba". Na conferência de altura, os TCRT ficam a ~6 mm do chão e os TCS a ~8 mm.
- **Passo 6:** as colunas da frente são presas por baixo com os M3 x 25, que passam pela orelha do bloco, pela base e entram na coluna.

## Programa

Abra a pasta `codigo/robo5_patim/` na Arduino IDE e grave do mesmo jeito do [codigo/LEIA-ME.md](../codigo/LEIA-ME.md). A **única diferença** para o programa da roda boba está no começo de `manobras.ino`: `D_TCRT_EIXO = 62` e `D_TCS_EIXO = 45`, as distâncias dos sensores até o eixo nesta versão. Ao ligar, a serial mostra `Robo 5 (patim)`, e assim dá para saber qual programa está gravado.

Mudou alguma coisa no programa de uma versão? Copie para a outra. Todo o resto das 7 abas é igual.
