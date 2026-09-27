# 05-comum — a biblioteca que gera os 4 robôs

Tudo o que os 4 robôs têm em comum: o CAD paramétrico, os desenhos elétricos e os geradores de documentos.

## Gerar tudo

```
python gerar_tudo.py
```

Roda os 4 geradores 3D (STL, GLB, conferências e imagens), depois `gerar_documentos.py` (elétrica, listas e contas) e por fim a imagem da família (`../imagens/familia_4_robos.png`). Leva alguns minutos. Um robô só: `python ../0N-*/3d/gerar_roboN.py` e `python gerar_documentos.py N`.

**Requisitos:** Python 3.11 com `pip install manifold3d trimesh numpy pyvista`. As imagens usam renderização fora da tela (VTK), sem abrir janela.

## cad/

| Arquivo | O que faz |
|---|---|
| `geo.py` | primitivas em mm sobre o [manifold3d](https://github.com/elalish/manifold): caixa, cilindro, placa arredondada, extrusão de perfil, rasgo, furo em gota, união, subtração, matrizes de posição |
| `componentes.py` | modelos 3D das peças compradas, com a fonte de cada cota (datasheet ou "CONFERIR"): motores TT e N20, rodas, Uno, ESP32, ESP32-S3, Raspberry Pi, pontes H, sensores, servos, bateria, step-downs, câmera, vítima |
| `pecas_comuns.py` | peças impressas que os robôs repetem: colunas, berço e presilha do N20, alça, suporte do HC-SR04, rasgo de abraçadeira, furos do painel, e `resolver_pivo` (a conta do eixo da garra) |
| `montagem.py` | a classe `Montagem`: cada item com cor, tipo (impressa/comprada), passo da montagem e posição na explodida; exporta STL por peça, GLB colorido e a lista de peças |
| `conferir.py` | as conferências: peça fechada e de um corpo, cabe na mesa de 25 x 25 cm, interferência entre peças, raio de giro, vão livre, tamanho contra a arena; grava `conferencia.json` e as imagens |
| `render.py` | imagens com pyvista: vistas, explodida, peças para imprimir e um quadro por passo da montagem (peças novas coloridas, as antigas em cinza) |
| `arena.py` | peças da arena para as imagens: ladrilho, triângulo de resgate do Nível 2, parede da sala, passagem |

**Convenções:** milímetros; X para a direita, Y para a frente, Z para cima, chão em Z = 0. Código de peça impressa `RN-XX`. Folga de encaixe `FOLGA = 0,3 mm`, furo M3 passante 3,4 mm e para rosca 2,5 mm (em `pecas_comuns.py`).

## eletrica/

| Arquivo | O que faz |
|---|---|
| `placas.py` | a pinagem física do Uno, do ESP32 DevKit V1 e do ESP32-S3-DevKitC-1 (ordem dos pinos, apelidos e pinos de alimentação) |
| `desenhos.py` | gera os SVG: esquema de ligações (placa no meio, periféricos dos lados, um fio por pino), alimentação e arquitetura (diagrama de blocos) e o desenho da placa ilhada |

## gerar_documentos.py

Lê `especificacao.py` de cada robô e o `3d/conferencia.json` (massa e centro de massa) e escreve `eletrica/*.svg`, `eletrica/PINOS.md`, `LISTA_DE_MATERIAIS.md`, `lista_de_materiais.csv` e `CALCULOS.md`. As contas (tensão no motor, rampa de 26° com aderência, velocidade, correntes, autonomia, servo, divisores e tamanho) mostram fórmula e números, para dar para refazer com as medidas do robô montado.

## Acrescentar um robô novo

1. Copie a pasta de um robô parecido e troque o prefixo das peças.
2. No gerador 3D, monte com `Montagem`, use `add_impressa` para peças impressas e `add` para compradas, com o passo da montagem de cada uma, e chame `conferir_e_exportar`.
3. Em `especificacao.py`, liste periféricos (pinos), materiais e o bloco `CALC`.
4. Acrescente a pasta em `gerar_tudo.py` e no dicionário `ROBOS` de `gerar_documentos.py`.
