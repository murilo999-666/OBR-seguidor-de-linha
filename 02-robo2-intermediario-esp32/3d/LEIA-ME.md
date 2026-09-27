# 3D do Robô 2

| Pasta / arquivo | O que é |
|---|---|
| `imprimir/` | as 12 peças em STL, já deitadas na posição de impressão (`_x2`, `_x4` = quantas imprimir) |
| `montagem/robo2_montado.glb` | robô inteiro colorido (abre no Visualizador 3D do Windows e no site) |
| `montagem/robo2_montado.stl` | robô inteiro num STL só |
| `montagem/robo2_pecas.json` | lista das peças com passo da montagem (usada pelo site) |
| `conferencia.json` | tamanho, massa estimada, centro de massa, raio de giro, peças fechadas e interferências |
| `gerar_robo2.py` | o gerador: todas as cotas no bloco PARÂMETROS do topo |

## Como imprimir

PLA, bico 0,4 mm, camada 0,2 mm, **4 paredes**, 25 % de preenchimento (giroide), mesa a 60 °C.

| Peça | Qtd | Tamanho na mesa (mm) | Massa | Orientação | Suporte |
|---|---|---|---|---|---|
| R2-01 Placa base | 1 | 118 x 184 x 28 | 60 g | de cabeça para baixo, berços para cima | não |
| R2-02 Presilha do N20 | 2 | 29 x 23 x 2 | 2 g | face de baixo na mesa | não |
| R2-03 Bloco de sensores | 1 | 87 x 63 x 27 | 28 g | patim na mesa | não |
| R2-04 Suporte do ultrassom | 2 | 52 x 28 x 14 | 5 g | face da frente na mesa | não |
| R2-06 Tampo | 1 | 114 x 190 x 8 | 54 g | face de baixo na mesa | não |
| R2-07 Suporte do servo de elevação | 1 | 25 x 40 x 14 | 4 g | deitado | não |
| R2-08 Mancal do braço | 1 | 22 x 26 x 10 | 2 g | deitado | não |
| R2-09 Garra: braço em U | 1 | 94 x 64 x 36 | 11 g | plano do U na mesa | **só embaixo da plataforma do servo** |
| R2-10 Garra: mordente móvel | 1 | 13 x 43 x 32 | 4 g | em pé | não (o reforço a 45° segura o cubo) |
| R2-11 Coluna | 4 | 9 x 9 x 32 | 2 g | em pé | não |
| R2-12 Alça | 1 | 106 x 48 x 12 | 10 g | deitada | não |
| R2-13 Garra: mordente fixo | 1 | 11 x 30 x 43 | 4 g | aba na mesa, placa em pé | não |

Total ~197 g de PLA. Não existe R2-05: os dois suportes de ultrassom são a mesma peça (R2-04).

**Imprima primeiro a placa base e as presilhas e teste um N20 no berço.** O resto só depois que o encaixe estiver bom.

## Cotas para CONFERIR com paquímetro

| O quê | Valor no projeto | Onde muda |
|---|---|---|
| Largura da roda de 43 mm | 19 mm | `L_RODA` |
| Seção do N20 (caixa de redução) | 12 x 10 mm | `N20_SECAO` em `05-comum/cad/pecas_comuns.py` |
| Comprimento do N20 (caixa + motor) | 26,5 mm | `N20_COMP` |
| ESP32 DevKit V1 de 30 pinos | fileiras a 25,4 mm | `05-comum/cad/componentes.py` e o desenho da placa ilhada |
| Furos da placa ilhada 7 x 9 | 62 x 82 mm entre centros | `FUROS_PLACA_ILHADA` |
| Módulo TCRT5000 | 14 x 32 mm, furo a 13 mm do sensor | `PASSO_IR` e furos em `bloco_sensores()` |
| Orelhas do SG90 / MG90S | entre 15,7 e 18,2 mm da base do corpo | `suporte_servo_elevacao()` e `garra_braco()` |
| Folga do berço do N20 | 0,3 mm | `FOLGA` em `05-comum/cad/pecas_comuns.py` |

## A conta da garra

O eixo do braço sai de `P.resolver_pivo(PEGAR, SOLTAR, Z_PIVO)`: dado o centro da bola ao pegar (no chão) e ao soltar (acima da parede de 6 cm), e a altura do eixo, a função acha o ponto à mesma distância dos dois. Hoje dá eixo a 75,6 mm à frente do centro do robô, braço de 71,5 mm, pegar a −51,6° e soltar a +13,8°. Mudou `PEGAR`, `SOLTAR` ou `Z_PIVO`: rode o gerador e tudo (braço, suporte do servo, mancal) acompanha.

A cada execução, o gerador confere se a garra bate em alguma peça nas posições de pegar e de soltar e mostra o ponto mais baixo dela (8,5 mm do chão ao pegar).

## Gerar de novo

```
cd 02-robo2-intermediario-esp32/3d
python gerar_robo2.py            (tudo: STL, GLB, conferências e imagens)
python gerar_robo2.py --rapido   (sem imagens)
```

Precisa de Python 3.11 com `manifold3d`, `trimesh`, `numpy` e `pyvista`. Depois de mudar o 3D, rode `python ../../05-comum/gerar_documentos.py 2` para os cálculos pegarem a massa nova.

## Coordenadas

X para a direita, Y para a frente, Z para cima, chão em Z = 0, origem no centro do robô (o eixo das rodas fica em Y = −10). Cadeia de alturas: eixo (21,5) → topo do N20 → placa base (26,8 a 29,8) → colunas de 32 → tampo (61,8 a 64,8) → placa ilhada e garra (eixo do braço a 78).
