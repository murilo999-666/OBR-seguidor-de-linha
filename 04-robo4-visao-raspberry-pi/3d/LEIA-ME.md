# 3D do Robô 4

| Pasta / arquivo | O que é |
|---|---|
| `imprimir/` | as 17 peças em STL (R4-01 a R4-14 = peças do Robô 3; R4-15 a R4-17 = andar do Pi, colunas e cunha da câmera) |
| `montagem/robo4_montado.glb` | robô inteiro colorido (abre no Visualizador 3D do Windows e no site) |
| `montagem/robo4_montado.stl` | robô inteiro num STL só |
| `montagem/robo4_pecas.json` | lista das peças com passo da montagem (usada pelo site) |
| `conferencia.json` | tamanho, massa, centro de massa, raio de giro, peças fechadas e interferências |
| `gerar_robo4.py` | o gerador: importa `../../03-robo3-avancado-esp32s3/3d/gerar_robo3.py` e acrescenta o Pi e a câmera |

## Como imprimir

PLA, bico 0,4 mm, camada 0,2 mm, 4 paredes, 25 % de preenchimento. As peças R4-01 a R4-14 seguem a [tabela do Robô 3](../../03-robo3-avancado-esp32s3/3d/LEIA-ME.md) (o tampo R4-05 tem 4 furos a mais para as colunas do Pi e 1 para a cunha). As novas:

| Peça | Qtd | Tamanho na mesa (mm) | Massa | Orientação | Suporte |
|---|---|---|---|---|---|
| R4-15 Andar do Raspberry Pi | 1 | 96 x 86 x 5 | 19 g | face de baixo na mesa | não |
| R4-16 Coluna do Pi | 4 | 9 x 9 x 35 | 2 g | em pé | não |
| R4-17 Suporte da câmera (cunha) | 1 | 37 x 34 x 25 | 9 g | deitada de lado (perfil na mesa) | não |

Total do robô ~228 g de PLA.

## Cotas para CONFERIR

| O quê | Valor no projeto | Onde muda |
|---|---|---|
| Câmera OV5647 160° | placa 25 x 24 mm, lente a 8,5 mm da borda, furos a 21 x 13,5 mm, 18 mm de altura (desenho da Seeed, HBV-RPI1509B-160) | `componentes.camera_pi` e `furos_cam` em `suporte_camera()` |
| LiPo 2S 2200 mAh | 105 x 34 x 18 mm, 120 g | `LIPO_R4` |
| Step-down de 5 A (XL4005) | ~54 x 23,5 x 18 mm | `componentes.buck_5a` |
| Raspberry Pi 5 + cooler | furos 58 x 49 mm (desenho oficial) | `componentes.raspberry_pi` |

## As conferências deste robô

Além das do Robô 3 (peças fechadas, interferências, garra nas posições de pegar e soltar), o gerador confere a **câmera contra a garra** nas 3 posições (carregar, pegar, soltar). E o raio de giro: com a lente de 18 mm, a câmera é a peça mais longe do centro (113,4 mm). Ela foi recuada até ficar abaixo dos 115 mm da regra; se mudar `CAM_POS` para a frente, confira o raio de giro no `conferencia.json`.

## Gerar de novo

```
cd 04-robo4-visao-raspberry-pi/3d
python gerar_robo4.py            (tudo)
python gerar_robo4.py --rapido   (sem imagens)
```

## Coordenadas

As do Robô 3. Andar do Pi em cima de colunas de 35 mm apoiadas no tampo; centro da lente da câmera em (−60, 74, 92) mm, inclinada 40° para baixo.
