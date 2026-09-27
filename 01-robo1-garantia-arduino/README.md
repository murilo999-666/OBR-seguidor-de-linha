# Robô 1 — Garantia (Arduino Uno + kit do governo)

![Robô 1 montado](imagens/robo1_iso.png)

O robô para a equipe que está começando. Usa só o que a escola já tem (Arduino Uno, ponte H L298N, motores amarelos TT, sensores do kit) e uma estrutura impressa em 3D. A meta dele é **pontuar no percurso com segurança**: seguir a linha, obedecer o verde, passar gap, lombada, rampa e gangorra, desviar do obstáculo e parar na faixa vermelha da chegada.

O resgate das vítimas no Nível 2 exige levantar a bolinha por cima de uma parede de 6 cm, e isso fica para a fase 8, opcional, depois que o percurso estiver pronto. Os pinos D9 e D10 estão reservados para essa garra, e o caminho está descrito em [ESTRATEGIA.md](ESTRATEGIA.md).

## Resumo

| | |
|---|---|
| Placa | Arduino Uno R3 |
| Tração | 4 motores TT 1:48 (4x4), rodas de 65 mm, ponte H L298N |
| Sensores de linha | 4 módulos TCRT5000 (saída analógica), passo de 14,5 mm |
| Sensores de cor | 2 TCS34725, 39 mm atrás da linha de sensores IR |
| Outros | MPU6050 (rampa e giros), HC-SR04 (obstáculo) |
| Energia | 2 baterias 18650 em série (7,4 V), chave liga/desliga |
| Estrutura | 6 peças em PLA, ~163 g de filamento, mesa de 25 x 25 cm |
| Tamanho | 166 x 192 x 134 mm (largura x comprimento x altura) |
| Massa estimada | ~607 g |
| Compra | ~R$ 53 (botão, chave, parafusos e carregador); o resto vem do kit |

## O que ele faz na arena

| Desafio (pontos) | Como o robô resolve |
|---|---|
| Seguir linha | 4 TCRT5000 lidos em analógico, posição por média ponderada, controle P+D |
| Curva de 90° | sensor da ponta vê a linha sumir para o lado: gira pelo giroscópio até a linha voltar ao meio |
| Interseção e beco sem saída (10) | os 2 TCS34725 marcam se passaram por verde à esquerda, à direita ou nos dois; quando os 4 IR veem o cruzamento, o robô anda ~40 mm para os sensores de cor passarem a marcação e decide |
| Gap (10 por ladrilho) | linha some no meio (não na ponta): segue reto até ~18 cm (no Nível 2 o gap tem até 15 cm), depois procura |
| Lombada (10) | tração 4x4 e patim chanfrado na frente: passa sem código especial, só mais devagar |
| Rampa (10 por ladrilho) e gangorra (20) | MPU6050 mede a inclinação: sobe com mais força, desce devagar, espera a gangorra baixar |
| Obstáculo (20) | HC-SR04 vê o bloco a ~10 cm: contorna em "U" guiado pelo giroscópio e volta na linha logo depois |
| Sala de resgate | fita prata na entrada: segue a parede até achar a fita preta da saída (fase 7) |
| Chegada (até 60) | os 2 sensores de cor veem vermelho: para em cima da faixa e fica 5 s parado |

A chegada vale mais que qualquer desafio: 60 pontos, menos 5 por falha de progresso. Parar certo na faixa vermelha é prioridade, logo depois de seguir linha.

## Arquivos desta pasta

| Arquivo | O que tem |
|---|---|
| [MONTAGEM.md](MONTAGEM.md) | Manual de montagem passo a passo, com imagens |
| [ESTRATEGIA.md](ESTRATEGIA.md) | Como vencer cada desafio, ordem de desenvolvimento e testes |
| [LISTA_DE_MATERIAIS.md](LISTA_DE_MATERIAIS.md) · [.csv](lista_de_materiais.csv) | Peças, quantidades, de onde vêm e quanto custa o que falta |
| [eletrica/](eletrica/) | [Esquema de ligações](eletrica/esquema_ligacoes.svg), [alimentação](eletrica/alimentacao.svg) e [tabela de pinos](eletrica/PINOS.md) |
| [CALCULOS.md](CALCULOS.md) | Contas: rampa, corrente, bateria, velocidade, tamanho contra a arena |
| [3d/](3d/) | STL para imprimir, robô montado (.glb e .stl) e o gerador paramétrico |
| [imagens/](imagens/) | Vistas do robô, explodida e os passos da montagem |
| [codigo/](codigo/) | Por enquanto, só o roteiro: o código é da equipe (regra da OBR) |
| [especificacao.py](especificacao.py) | Fonte única de peças e pinos (gera a elétrica e as listas) |
| [CLAUDE.md](CLAUDE.md) | Contexto para continuar o projeto com o Claude |

## Por onde começar

1. **Separar as peças** da [lista de materiais](LISTA_DE_MATERIAIS.md) e conferir com paquímetro as medidas marcadas "CONFERIR" (lista no [3d/LEIA-ME.md](3d/LEIA-ME.md)).
2. **Imprimir** as 6 peças de [3d/imprimir/](3d/imprimir/) (PLA, 0,2 mm, 4 paredes, 25 %). Comece pela placa base: é nela que os motores entram, e se o berço não encaixar você descobre cedo.
3. **Montar** seguindo o [MONTAGEM.md](MONTAGEM.md).
4. **Ligar** pelo [esquema](eletrica/esquema_ligacoes.svg) e pela [tabela de pinos](eletrica/PINOS.md). Antes de ligar a bateria pela primeira vez, faça o checklist do fim do manual.
5. **Programar** na ordem do [codigo/LEIA-ME.md](codigo/LEIA-ME.md): um teste por peça, depois seguir linha, depois o resto.

## Decisões de projeto (e o porquê)

- **4 motores, não 2.** Numa rampa de 25° (com a tolerância de ±1°, conta-se 26°) cada motor TT usa ~31 % do torque travado (ver [CALCULOS.md](CALCULOS.md)). Com 2 motores seria o dobro, ~60 %: sobe a menos da metade da velocidade e esquenta. A 4x4 também dispensa a roda boba, que enrosca em lombada de 1 cm.
- **4 sensores IR, não 5.** O Uno tem só 6 entradas analógicas, e A4/A5 são o I2C do giroscópio e de um sensor de cor. Sobram 4 analógicas (A0 a A3). Com passo de 14,5 mm elas cobrem 58 mm, o bastante para a linha de 10 a 20 mm e para ver a curva de 90° chegando.
- **Velocidade pelos pinos IN da L298N (jumpers ENA/ENB no lugar).** Economiza 2 pinos e deixa D9/D10 livres para os servos da garra.
- **Sensores de cor atrás dos IR.** Os módulos TCRT5000 têm 32 mm de comprimento e ocupam a frente do bloco. Os TCS34725 ficam 39 mm atrás, e o robô anda esse tanto depois de achar o cruzamento para ler a marcação.
- **Placa base com o topo liso**, para imprimir de cabeça para baixo sem suporte. O que vai em cima dela (colunas, suporte do ultrassom) é peça separada.
- **Tudo na mesa de 25 x 25 cm.** A maior peça (placa base) tem 112 x 185 mm.

## Limitações conhecidas

- **Raio de giro de 123 mm.** Girando parado, o canto da roda descreve um círculo de 123 mm de raio, e a regra permite linha a 115 mm de uma parede. Perto de parede, gire andando (arco) em vez de girar parado. O [CALCULOS.md](CALCULOS.md) explica.
- **Uno sem folga de pinos.** Estão todos em uso, e a garra (fase 8) já tem D9/D10 reservados. Um sensor novo exige tirar outro ou trocar a placa.
- **Motor TT tem folga na caixa de redução.** Curvas de 90° pelo giroscópio saem melhores que por tempo.
- **Medidas de módulos genéricos variam.** L298N, suporte de 18650 e TCRT5000 estão marcados "CONFERIR"; o gerador 3D tem essas cotas no topo, para mudar e imprimir de novo.

## Regras da OBR que o projeto atende

Alça ✓ · um botão de iniciar visível + uma chave de energia ✓ · sem comunicação sem fio ✓ · ponte H e bateria protegidas entre as placas ✓ · cabe na passagem (230 x 240 mm livres) ✓. O Uno fica em cima do tampo, embaixo da alça e sem tampa: a regra pede circuitos protegidos de toque (p. 14) e não diz se isso basta (**AMBÍGUO**; se o juiz pedir, uma tampa de acrílico ou impressa resolve). A análise completa, regra por regra, está em [../00-regras/CONFORMIDADE.md](../00-regras/CONFORMIDADE.md).

**Se duas equipes forem montar este modelo:** o manual diz que robôs ou códigos com 50 % ou mais de semelhança podem ser desclassificados. Cada equipe escreve o próprio código e muda pelo menos a estrutura (formato do chassi, posição dos sensores, tipo de apoio). O gerador 3D deixa isso fácil, e a lista do que dá para mudar está no [ESTRATEGIA.md](ESTRATEGIA.md).
