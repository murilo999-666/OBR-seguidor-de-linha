# Robô 5 — Inicial (ESP32-S3)

![Robô 5 montado](imagens/robo5_iso.png)

Um robô para **começar os testes da OBR 2026 (Resgate, Nível 2)** usando só as peças que já existem: ESP32-S3, TB6612FNG, 2 micromotores N20, TCRT5000, TCS34725, HC-SR04 e MPU6050. Ele segue a linha, vira no verde, atravessa gap, passa lombada, sobe a rampa, desvia do obstáculo e para no vermelho. **Ainda não faz o resgate**, mas sobram pinos e espaço para a garra.

> **Estado:** projetado no CAD e testado no simulador, que roda o programa de verdade. **Nada foi montado nem testado num robô real.** As medidas marcadas CONFERIR dependem das peças de vocês.

## Resumo

| | |
|---|---|
| Placa | ESP32-S3-DevKitC-1 numa placa ilhada 7 x 9 cm |
| Tração | 2 N20 12 V 200 rpm, rodas de 43 mm, ponte H TB6612FNG + a roda boba de 1" dos kits de chassi 2WD na frente |
| Linha | 5 TCRT5000 analógicos a 15,6 mm um do outro, 6 mm acima do chão |
| Cor | 2 TCS34725, um de cada lado da linha (verde e vermelho) |
| Distância | 2 HC-SR04: frente (obstáculo) e lado direito (contorno) |
| Giroscópio | MPU6050: giros de 90° e 180°, reta no gap, aviso de lombada e rampa |
| Energia | 3 x 18650 em série para os motores; 2 x 18650 + step-down 5 V para a eletrônica; uma chave de 2 polos desliga as duas |
| Estrutura | 9 peças diferentes (13 no total), ~122 g de PLA no modo econômico, nenhuma com suporte |
| Tamanho | 153 x 184 x 98 mm (largura x comprimento x altura), raio de giro de 109 mm (cabe no Regional; para o Nacional, versão com patim: ver abaixo) |
| Massa estimada | ~583 g |
| Compra | ~R$ 40 (placa ilhada, barras de pinos, bornes, resistores, chave, botão, parafusos e arruelas); o protótipo com protoboard pede mais ~R$ 42 ([lista completa](LISTA_DE_MATERIAIS_COMPLETA.md)) |
| Protótipo | 2 protoboards num andar impresso em cima das baterias, para testar tudo antes de soldar: [prototipo-protoboard/](prototipo-protoboard/TUTORIAL.md) |

## O que ele faz na arena

| Desafio | Como |
|---|---|
| Seguir linha | PD sobre a posição da linha, com os 5 TCRT calibrados sozinhos no começo da rodada |
| Verde | os TCS ficam 17 mm atrás dos TCRT: quando a fileira chega no cruzamento, eles estão em cima do quadrado verde. Decide sem andar mais; verde depois do cruzamento não conta |
| Curva fechada x gap | o giroscópio guarda o rumo dos últimos 160 mm: se o rumo mudou, a linha sumiu numa curva; se não, é gap (reto pelo giroscópio) |
| Lombada | a rodinha da roda boba sobe rolando; o bloco tem chanfro na frente e, atrás do centro de massa, fica acima de 10 mm do chão (o robô não fica pendurado na lombada); o MPU6050 percebe o balanço e o robô não confunde a lombada com linha |
| Rampa e gangorra | centro de massa 31 mm à frente do eixo (o mínimo para não empinar na rampa de 26° é 24,0 mm); aceleração limitada na subida |
| Obstáculo | contorna pela esquerda com o ultrassom do lado; a volta para a linha é confirmada pelos sensores de cor |
| Chegada | os dois TCS veem vermelho juntos (o marcador laranja de checkpoint só cabe embaixo de um) e o robô para |

## No simulador

Com o programa e o CAD finais, com a roda boba:

- **Pista do Nível 2 sem a sala** (zigue-zague, lombada, rampa, verde, gap, gangorra, cruzamento, obstáculo e chegada): pontuação máxima em 9 das 12 sementes; as outras 3 chegaram ao fim depois de 1 ou 2 falhas. Com o patim, eram 12 de 12.
- **Verdes:** 6 de 6. **Beco sem saída:** 7 de 8 (a outra chegou com 1 falha).
- **Lombadas:** passa até 10 mm com flanco de até 45° e degrau reto de até 6 mm. **Degrau reto de 10 mm não passa** (limite físico: ver [DECISOES.md](DECISOES.md), seção 9).

No simulador o patim foi melhor: com a roda boba o robô perde a linha no pé da rampa e escorrega no giro parado. Vale testar os dois no robô de verdade.

Detalhes por semente e por pista no [RELATORIO.md](RELATORIO.md).

## Duas versões: roda boba ou patim

| | **Roda boba** (esta pasta) | **Patim** ([versao-patim/](versao-patim/)) |
|---|---|---|
| Apoio da frente | a roda boba que vocês já têm (rodízio de 1" dos kits 2WD), na ponta da base | cabeça de um parafuso M3 x 8 embaixo do bloco |
| Tamanho e massa | 153 x 184 x 98 mm, ~583 g | 153 x 173 x 98 mm, ~542 g |
| Raio de giro | 109 mm: Regional (115) sim, **Nacional (100) não** | 99 mm: os dois |
| Simulador, pista do N2 | 9 de 12 sementes com pontuação máxima | 12 de 12 |
| Peças para imprimir | [3d/imprimir/](3d/imprimir/) | [versao-patim/3d/imprimir/](versao-patim/3d/imprimir/) |
| Imagens | [imagens/](imagens/) | [versao-patim/imagens/](versao-patim/imagens/) |
| Programa | [codigo/robo5/](codigo/robo5/) | [versao-patim/codigo/robo5_patim/](versao-patim/codigo/robo5_patim/) |

Os documentos desta pasta (MONTAGEM, DECISOES, RELATORIO, CALCULOS, LISTA, eletrica) descrevem a versão com roda boba e valem para as duas. O que muda no patim (peças, parafusos, passos 2, 3 e 6 da montagem e 2 números do programa) está no [versao-patim/LEIA-ME.md](versao-patim/LEIA-ME.md). **Não misture as pastas de STL:** os nomes são iguais, mas a base, o bloco, o tampo, o suporte do lado e a fatia de teste são diferentes (presilhas, colunas, alça e suporte da frente são iguais).

Com a roda boba, o bloco de sensores recuou para dar espaço à rodinha girando, e por isso o robô ficou 11 mm mais comprido. O gerador faz as duas: `python 3d/gerar_robo5.py` (roda boba) e `python 3d/gerar_robo5.py --patim` (grava em `versao-patim/`).

**Antes de imprimir a base, meçam a roda boba de vocês** (altura, furos e o desvio entre o eixo de giro e o eixo da rodinha): os números dos anúncios variam, e o desvio nenhum anúncio dá ([MONTAGEM.md](MONTAGEM.md)).

## Protótipo com protoboard

Para testar sensores, motores e o programa **antes de soldar a placa ilhada**: a eletrônica vai em 2 protoboards de 400 furos num andar impresso (R5-11, 15 g) em cima das baterias, preso em 3 pilares (R5-12) que usam os furos da alça. Os pinos são os mesmos da placa ilhada, então o programa não muda. **Só para treino:** a regra pede circuito protegido contra toque (p. 14).

| | |
|---|---|
| ![Protótipo com protoboard](prototipo-protoboard/imagens/robo5_protoboard_iso.png) | [Tutorial](prototipo-protoboard/TUTORIAL.md) passo a passo, em 7 etapas com conferência<br>[Esquema](prototipo-protoboard/esquema_protoboard.svg) das 2 protoboards e [um desenho por etapa](prototipo-protoboard/etapas/)<br>[Lista furo por furo](prototipo-protoboard/LIGACOES.md) (71 ligações)<br>153 x 184 x 104,5 mm, ~630 g, rampa de 26° ainda OK |

As peças R5-11 e R5-12 servem nas duas versões. O gerador faz o protótipo com `python 3d/gerar_robo5.py --protoboard`.

## Arquivos desta pasta

| Arquivo | O que tem |
|---|---|
| [MONTAGEM.md](MONTAGEM.md) | Manual de montagem passo a passo, com imagens, e o primeiro teste |
| [DECISOES.md](DECISOES.md) | Por que cada coisa é do jeito que é, com os números, e as **regras da OBR** que tocam o robô (seção 8) |
| [RELATORIO.md](RELATORIO.md) | O que foi testado no simulador, os resultados e os erros achados no caminho |
| [LISTA_DE_MATERIAIS_COMPLETA.md](LISTA_DE_MATERIAIS_COMPLETA.md) | **Tudo o que o robô pede**: as duas versões, o protótipo, as ferramentas e os opcionais, separando o obrigatório do opcional |
| [LISTA_DE_MATERIAIS.md](LISTA_DE_MATERIAIS.md) · [.csv](lista_de_materiais.csv) | Peças do robô final com roda boba, o que vocês já têm e o que comprar (gerada pelo `especificacao.py`) |
| [CALCULOS.md](CALCULOS.md) | Contas: tensão no motor, rampa, correntes, regulador, autonomia, divisores, tamanho |
| [eletrica/](eletrica/) | [Esquema de ligações](eletrica/esquema_ligacoes.svg), [alimentação](eletrica/alimentacao.svg), [placa ilhada](eletrica/placa_ilhada.svg) e [tabela de pinos](eletrica/PINOS.md) |
| [3d/](3d/) | STL para imprimir, robô montado e o gerador paramétrico ([3d/LEIA-ME.md](3d/LEIA-ME.md)) |
| [codigo/](codigo/) | O programa (sketch da Arduino IDE, 7 abas) e como gravar e ajustar ([codigo/LEIA-ME.md](codigo/LEIA-ME.md)) |
| [imagens/](imagens/) | Vistas do robô, explodida, peças e passos da montagem |
| [versao-patim/](versao-patim/) | A versão com patim inteira: STL, imagens, programa e o que muda ([versao-patim/LEIA-ME.md](versao-patim/LEIA-ME.md)) |
| [prototipo-protoboard/](prototipo-protoboard/) | O protótipo com protoboard: tutorial, esquema, ligações, as 2 peças a mais e as imagens ([TUTORIAL.md](prototipo-protoboard/TUTORIAL.md)) |

| Frente | Lado | Embaixo |
|---|---|---|
| ![Frente](imagens/robo5_frente.png) | ![Lado](imagens/robo5_lado.png) | ![Embaixo](imagens/robo5_baixo.png) |

## Por onde começar

1. Escolha a versão (tabela acima). Vão para o Nacional ou querem a versão que foi melhor no simulador? Patim. Querem usar a roda boba que já têm, só no Regional? Roda boba.
2. Imprima a fatia de teste R5-00 (5 g) e confira o encaixe de um TCRT5000 seu ([MONTAGEM.md](MONTAGEM.md)).
3. Querem testar antes de soldar? Montem o [protótipo com protoboard](prototipo-protoboard/TUTORIAL.md) primeiro. As peças e os sensores são os mesmos; depois é só passar as ligações para a placa ilhada.
4. Monte e grave o programa. Faça o primeiro teste com as rodas no ar.
5. Meça `MM_S_POR_UNIDADE` e ajuste `KP`, `KD` e as cores na arena de vocês ([codigo/LEIA-ME.md](codigo/LEIA-ME.md)).
6. **Reescreva o código do jeito da equipe.** Ele é uma base de estudo: programa igual ao de outra equipe pode desclassificar (regra p. 8, 56, 63, 71).

## Para chegar ao resgate

- **Pinos:** sobram os GPIO 8 e 9 (dá para os 2 servos da garra). O GPIO 3 e o 38/48 só com cuidado (boot e LED da placa).
- **3º sensor de cor** (para ler a parede do triângulo): multiplexador I2C TCA9548A, sem pino novo.
- **Vítimas:** o ultrassom da frente fica a 45 mm do chão, na altura do topo das bolas (40 a 50 mm): ele pode não ver as menores. Para achar as vítimas, acrescente um sensor de distância baixo na frente.
- **Garra:** precisa levantar a vítima acima da parede de 6 cm da área de resgate. O tampo tem espaço na frente, mas a alça e o centro de massa mudam: refaça as contas da rampa.
