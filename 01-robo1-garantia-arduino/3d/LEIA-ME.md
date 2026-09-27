# 3D do Robô 1

| Pasta / arquivo | O que é |
|---|---|
| `imprimir/` | as 6 peças em STL, já deitadas na posição de impressão |
| `montagem/robo1_montado.glb` | robô inteiro colorido (abre no Visualizador 3D do Windows e no site) |
| `montagem/robo1_montado.stl` | robô inteiro num STL só |
| `montagem/robo1_pecas.json` | lista das peças com passo da montagem (usada pelo site) |
| `conferencia.json` | tamanho, massa estimada, raio de giro, peças fechadas e interferências |
| `gerar_robo1.py` | o gerador: todas as cotas no bloco PARÂMETROS do topo |

## Como imprimir

PLA, bico 0,4 mm, camada 0,2 mm, **4 paredes**, 25 % de preenchimento (giroide), mesa a 60 °C. A impressora da escola tem mesa de 25 x 25 cm: a maior peça (placa base, 112 x 185 mm) cabe.

| Peça | Qtd | Tamanho na mesa (mm) | Massa | Orientação | Suporte |
|---|---|---|---|---|---|
| R1-01 Placa base | 1 | 112 x 185 x 23 | 67 g | de cabeça para baixo, berços para cima | não |
| R1-02 Bloco de sensores | 1 | 66 x 74 x 40 | 30 g | fundo (patim) na mesa | não |
| R1-03 Tampo | 1 | 112 x 160 x 7 | 44 g | face de baixo na mesa | não |
| R1-04 Alça | 1 | 106 x 52 x 12 | 10 g | deitada | não |
| R1-05 Suporte do ultrassom | 1 | 52 x 28 x 14 | 5 g | face da frente na mesa | não |
| R1-06 Coluna | 4 | 9 x 9 x 32 | 2 g | em pé | não |

Total ~163 g de PLA. Massas estimadas pelo volume (4 paredes + 25 %); a balança dá a real.

**Imprima primeiro a placa base e teste um motor no berço.** O resto só depois que o encaixe estiver bom.

## Cotas para CONFERIR com paquímetro

O projeto usa datasheet quando existe e marca "CONFERIR" o que é módulo genérico (varia entre lotes). Meça e, se for diferente, mude no topo do `gerar_robo1.py`:

| O quê | Valor no projeto | Onde muda |
|---|---|---|
| Diâmetro da roda do kit | 65 mm (há kits com 68 mm) | `R_RODA` |
| Largura da caixa do motor TT | 18,8 mm | `MEIA_ESP_TT` (metade) |
| Módulo TCRT5000 | 14 x 32 mm, furo a 13 mm do sensor | `PASSO_IR` e furos em `bloco_sensores()` |
| Furos da L298N | 37 mm entre centros | furos em `placa_base()` |
| Suporte 2x 18650 | 77 x 41 mm, células lado a lado | rasgos da bateria em `placa_base()` |
| Folga do berço do motor | 0,3 mm | `FOLGA` em `05-comum/cad/pecas_comuns.py` |

## Gerar de novo

```
cd 01-robo1-garantia-arduino/3d
python gerar_robo1.py            (tudo: STL, GLB, conferências e imagens)
python gerar_robo1.py --rapido   (sem imagens)
```

Precisa de Python 3.11 com `manifold3d`, `trimesh`, `numpy` e `pyvista` (`pip install manifold3d trimesh numpy pyvista`). A cada execução o gerador confere se cada peça é um sólido fechado e de um corpo só, se cabe na mesa e se alguma peça atravessa outra (roda no eixo é de propósito e não conta). O resultado vai para `conferencia.json` e para a tela.

## Coordenadas

X para a direita, Y para a frente, Z para cima, chão em Z = 0, origem no centro entre os eixos. A cadeia de alturas sai do raio da roda: eixo (32,5) → topo da caixa do motor → placa base (44,1 a 47,1) → colunas de 32 → tampo (79,1 a 82,1) → alça.
