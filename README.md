# OBR 2026 — Robótica de Resgate: 4 modelos de robô

![Os 4 robôs, do mais simples ao com visão](imagens/familia_4_robos.png)

Quatro projetos completos de robô para a **OBR 2026, Modalidade Prática – Resgate, Nível 2**, pensados para as equipes do colégio: do robô "de garantia", feito só com o kit que a escola já tem, até um robô com visão computacional em Raspberry Pi. Cada modelo tem 3D para imprimir (paramétrico), esquema elétrico, lista de materiais com preços, contas de engenharia, manual de montagem com imagens e estratégia para a arena.

**Página para apresentar:** [murilo999-666.github.io/OBR-seguidor-de-linha](https://murilo999-666.github.io/OBR-seguidor-de-linha/) (a mesma informação, com o robô 3D girando no navegador).

## Comparação dos 4 modelos

| | [Robô 1 — Garantia](01-robo1-garantia-arduino/) | [Robô 2 — Intermediário](02-robo2-intermediario-esp32/) | [Robô 3 — Avançado](03-robo3-avancado-esp32s3/) | [Robô 4 — Visão](04-robo4-visao-raspberry-pi/) |
|---|---|---|---|---|
| Para quem | equipe começando agora | equipe que já passou do básico | dupla experiente, sem Raspberry Pi | dupla experiente, com Raspberry Pi |
| Placa | Arduino Uno R3 | ESP32 DevKit V1 | ESP32-S3 | Raspberry Pi 5 + ESP32-S3 |
| Tração | 4 motores TT (4x4), L298N | 2 N20 300 rpm + patim, TB6612 | 4 N20 300 rpm (4x4), 2 TB6612 | igual ao Robô 3 |
| Linha | 4 TCRT5000 | 5 TCRT5000 | barra QTR-8A (8) | câmera 160° + QTR-8A |
| Cor | 2 TCS34725 | 2 TCS34725 | 3 TCS34725 (1 lê o triângulo) | câmera + 3 TCS34725 |
| Distância | 1 ultrassom | 2 ultrassons | 2 lasers + 1 ultrassom | 2 lasers + 1 ultrassom |
| Garra (Nível 2) | fase 8, opcional | braço em U + pinça | braço em U + pinça com engrenagens | igual ao Robô 3 |
| Resgate | — | x1,72 em média (não vê a cor do triângulo) | **x2,20** (3 vítimas certas) | **x2,20** |
| Energia | 2x 18650 | 2x 18650 + step-down | LiPo 2S + step-down | LiPo 2S 2200 + 2 step-downs |
| Peças impressas | 9 (~163 g) | 17 (~197 g) | 20 (~192 g) | 26 (~228 g) |
| Tamanho (L x C x A) | 166 x 192 x 134 mm | 157 x 192 x 159 mm | 157 x 195 x 159 mm | 157 x 195 x 159 mm |
| Massa estimada | ~607 g | ~458 g | ~472 g | ~635 g |
| Compra (set/2026) | **~R$ 53** | **~R$ 111** | R$ 355 a 415 | R$ 1.306 a mais que o Robô 3 |

Os preços contam só o que falta comprar: o que vem do kit do governo, da lista de compras da escola ou do que a dupla já tem não entra. Detalhes na lista de materiais de cada robô.

## Robô 5 — Inicial (dez/2026)

[Robô 5](10-robo5-inicial-esp32s3/) é um robô para **começar os testes** só com peças que já existem: ESP32-S3, TB6612FNG, 2 N20 12 V 200 rpm, 5 TCRT5000, 2 TCS34725, 2 HC-SR04 e MPU6050, com 3 x 18650 nos motores e 2 x 18650 + step-down na eletrônica. Segue linha, vira no verde, atravessa gap, passa lombada e rampa, desvia de obstáculo e para no vermelho; ainda sem resgate. Roda boba de 1" (a dos kits 2WD) na frente; 153 x 184 x 98 mm, ~583 g, ~122 g de PLA, ~R$ 40 de compra. Raio de giro de 109 mm: cabe no Regional; para o Nacional, o gerador tem a versão com patim (`--patim`). **É o único que traz um programa**, e ele é uma base de estudo: a equipe tem que entender e reescrever (regra dos 50 %, abaixo). Testado só no simulador.

## Como distribuir entre as 4 equipes

| Equipe | Modelo sugerido |
|---|---|
| Iniciante A | Robô 1 |
| Iniciante B | Robô 1 **com mudanças** (ou Robô 2, se houver material) |
| Intermediária | Robô 2 |
| Dupla da visão | Robô 4 se o Raspberry Pi chegar; senão, Robô 3 |

**Regra dos 50 %:** o manual diz que robôs ou códigos com semelhança de 50 % ou mais podem ser desclassificados, e que cada equipe precisa ter o próprio robô e o próprio código (p. 8, p. 14, p. 56). Se duas equipes montarem o mesmo modelo, **cada uma muda a estrutura e escreve o próprio programa**: o ESTRATEGIA.md de cada robô lista o que dá para mudar sem estragar o projeto. Os Robôs 3 e 4 são alternativas para a **mesma** dupla, não para duas equipes.

**Os Robôs 1 a 4 não trazem código de competição**, de propósito: a programação tem que ser das equipes (p. 8 e p. 56). Cada pasta `codigo/` tem o roteiro: preparar a IDE, um teste por peça e a estrutura sugerida.

## O que tem em cada pasta de robô

| Arquivo | O que é |
|---|---|
| `README.md` | visão geral, decisões de projeto e limitações |
| `MONTAGEM.md` | manual passo a passo com uma imagem por passo |
| `ESTRATEGIA.md` | onde estão os pontos, ordem de desenvolvimento, dia da competição |
| `LISTA_DE_MATERIAIS.md` / `.csv` | peças, origem (kit, escola, comprar) e preços |
| `CALCULOS.md` | rampa, aderência, correntes, bateria, servo, tamanho contra a arena |
| `eletrica/` | esquema de ligações, alimentação, placa ilhada e tabela de pinos |
| `3d/` | STL para imprimir, robô montado (GLB e STL) e o gerador paramétrico |
| `imagens/` | vistas, explodida e passos da montagem |
| `codigo/` | roteiro de programação (o código é da equipe) |
| `especificacao.py` | fonte única de peças, pinos e dados das contas |

## Pastas gerais

| Pasta | O que tem |
|---|---|
| [00-regras/](00-regras/) | manuais oficiais 2026, [resumo das regras](00-regras/RESUMO_REGRAS_2026.md) e [conformidade dos 4 robôs](00-regras/CONFORMIDADE.md) com o rascunho de e-mail para a OBR |
| [05-comum/](05-comum/) | a biblioteca que gera tudo: CAD paramétrico em Python, desenhos elétricos, listas e contas |
| [06-codigo-2026/](06-codigo-2026/) | o código que a dupla escreveu em maio e junho de 2026 (seguidor PID, desvio de obstáculo, verde) |
| [docs/](docs/) | o site de apresentação (GitHub Pages) |

## Como foi feito (e como mudar)

- **3D paramétrico em Python** ([manifold3d](https://github.com/elalish/manifold)): cada robô tem um gerador com as cotas no topo. Mudou uma medida (roda de 68 mm em vez de 65, outro módulo), roda o script e saem STL, GLB e imagens novas.
- **O gerador confere o projeto sozinho:** peças fechadas e de um corpo só, cabendo na mesa de 25 x 25 cm, nenhuma peça atravessando outra, garra sem bater nas posições de pegar e soltar, câmera fora do caminho da garra, raio de giro e tamanho contra a arena.
- **Uma fonte só por robô** (`especificacao.py`): a elétrica, a lista de materiais e as contas são geradas dela, então não ficam uma diferente da outra.
- **Regerar tudo:** `python 05-comum/gerar_tudo.py` (Python 3.11 com `manifold3d`, `trimesh`, `numpy` e `pyvista`).

## Situação

- Os 4 projetos estão completos no papel e no 3D, **nada foi impresso nem montado ainda**.
- Medidas de módulos genéricos (TCRT5000, L298N, suporte de 18650, câmera, etc.) estão marcadas **CONFERIR**: meça com paquímetro antes de imprimir.
- Pontos de regra que só a organização resolve estão em [00-regras/CONFORMIDADE.md](00-regras/CONFORMIDADE.md).
