# Manual de montagem do Robô 1 — Garantia

Tempo: ~3 h de montagem + ~9 h de impressão. Em cada imagem, a **peça nova aparece colorida** e o que já foi montado aparece em cinza.

## Antes de começar

**Ferramentas:** chave Phillips pequena, alicate de corte, ferro de solda, multímetro, paquímetro, tesoura, fita dupla-face de espuma e abraçadeiras de nylon de 2,5 mm.

**Peças impressas** (PLA, camada 0,2 mm, 4 paredes, 25 % de preenchimento). Os arquivos estão em [3d/imprimir/](3d/imprimir/):

| Código | Peça | Qtd | Massa | Como deitar na mesa |
|---|---|---|---|---|
| R1-01 | Placa base | 1 | 67 g | de cabeça para baixo (berços para cima), sem suporte |
| R1-02 | Bloco de sensores | 1 | 30 g | fundo (patim) na mesa, sem suporte |
| R1-03 | Tampo | 1 | 44 g | face de baixo na mesa |
| R1-04 | Alça | 1 | 10 g | deitada (o arco na mesa), sem suporte |
| R1-05 | Suporte do ultrassom | 1 | 5 g | face da frente na mesa |
| R1-06 | Coluna | 4 | 2 g | em pé (ou use espaçador M3 x 30 de latão ou nylon) |

![Peças para imprimir](imagens/robo1_pecas_para_imprimir.png)

**Teste de encaixe antes de tudo:** imprima só a placa base e encaixe um motor TT num dos berços. A caixa amarela tem que entrar justa entre a parede e o batente. Se ficar frouxa ou apertada, mude a folga no topo de `3d/gerar_robo1.py` e gere de novo. Isso custa uma impressão, e não quatro.

## Passo 1 — Motores na placa base

![Passo 1](imagens/montagem/robo1_passo_01.png)

1. Vire a placa base com os berços para cima.
2. Encaixe cada motor TT com a caixa amarela encostada na parede de dentro e na ponta do batente. O eixo branco fica para fora; a ponta de dentro do eixo passa pelo furo da parede.
3. Passe **2 abraçadeiras por motor**, as duas em volta da lata do motor: uma entra pelo rasgo ao lado da parede e dá a volta pelo entalhe da borda da placa. Aperte até o motor não girar, mas sem amassar a lata.
4. Solde os fios nos motores antes de apertar tudo: um vermelho e um preto em cada. Passe os fios pelos furos redondos perto do meio da placa.

**Confira:** os dois motores de cada lado precisam girar para o mesmo sentido com a mesma polaridade. Teste cada um com a bateria (encostando os fios) e anote qual fio é qual.

## Passo 2 — Rodas

![Passo 2](imagens/montagem/robo1_passo_02.png)

Empurre as rodas no eixo até sobrar ~2 mm entre a roda e a caixa do motor. Se a roda da escola for de 68 mm e não de 65, mude `R_RODA` no gerador e imprima o bloco de sensores de novo (a altura dos sensores depende da roda).

## Passo 3 — Sensores de chão

![Passo 3](imagens/montagem/robo1_passo_03.png)

1. Encaixe os 4 módulos TCRT5000 no bloco de sensores com o sensor preto passando pelos furos retangulares da frente. Prenda cada um com um parafuso M3 no furo do módulo, ou com fita dupla-face se o furo do seu módulo não bater (módulo genérico varia: CONFERIR).
2. Encaixe os 2 TCS34725 nas janelas de trás, com o LED virado para dentro da janela. A janela é a "saia" que tapa a luz do ginásio.
3. Ligue os fios nos módulos antes de fechar (4 TCRT5000 + 2 TCS34725 = muitos jumpers: agrupe com fita).
4. Prenda o bloco embaixo da placa base com **3 parafusos M3 x 12** vindos de cima da placa (2 na frente, 1 atrás, no meio). Os fios sobem pelo rasgo da frente.

**Confira:** com o robô no chão, a face do TCRT5000 fica a ~5 mm do chão e o fundo do bloco a ~4 mm. Se estiver encostando, a roda é menor do que a do projeto.

## Passo 4 — Ultrassom

![Passo 4](imagens/montagem/robo1_passo_04.png)

Encaixe o HC-SR04 por trás do suporte (os dois "olhos" passam pelos furos; o cristal passa pela janela do meio) e prenda o suporte na aba da frente da placa base com 2 parafusos M3 x 8. Se o sensor ficar frouxo nos furos, um ponto de cola quente segura.

## Passo 5 — Ponte H, bateria e giroscópio

![Passo 5](imagens/montagem/robo1_passo_05.png)

1. **L298N:** 4 parafusos M3 x 12 com 2 porcas em cada como espaçador (a cabeça do parafuso do bloco de sensores fica embaixo dela). Furos a 37 mm: CONFERIR no seu módulo; se não baterem, fure a placa de novo ou use fita dupla-face.
2. **Bateria:** suporte 2x 18650 atrás, preso com 2 abraçadeiras pelos rasgos. Os fios saem pelo rasgo lateral e sobem até a chave.
3. **MPU6050:** no meio, entre a bateria e a L298N, com fita dupla-face de espuma (ela também amortece a vibração dos motores). A seta Y da plaquinha aponta para a frente do robô.

## Passo 6 — Colunas

![Passo 6](imagens/montagem/robo1_passo_06.png)

4 colunas de 32 mm, presas por baixo da placa base com parafuso M3 x 8.

## Passo 7 — Tampo

![Passo 7](imagens/montagem/robo1_passo_07.png)

1. Arduino Uno nos 4 ressaltos, com parafusos M3 x 8 (o USB fica virado para trás, fácil de alcançar).
2. Mini protoboard na frente (fita adesiva do fundo dela): vira o barramento de 5 V e GND.
3. Botão INICIAR no furo de 16 mm (esquerda) e chave liga/desliga no furo retangular (direita). Os dois ficam visíveis de cima, como a regra pede.
4. Buzzer colado na frente.
5. Tampo nas colunas com 4 parafusos M3 x 8. Os fios passam pelos rasgos.

## Passo 8 — Alça

![Passo 8](imagens/montagem/robo1_passo_08.png)

A alça é obrigatória pela regra (o juiz pega o robô por ela). Prenda com 2 parafusos M3 x 8 vindos de baixo do tampo. Ela passa por cima do Uno e também protege a placa.

![Robô montado, vista explodida](imagens/robo1_explodida.png)

## Fiação

Siga o [esquema de ligações](eletrica/esquema_ligacoes.svg) e a [tabela de pinos](eletrica/PINOS.md). Ordem que evita queimar coisa:

1. **Tudo sem bateria.**
2. Motores na L298N: os 2 esquerdos juntos em OUT1/OUT2, os 2 direitos em OUT3/OUT4.
3. Bateria -> chave -> borne 12V da L298N e -> VIN do Uno. GND da bateria no GND da L298N e no GND do Uno. **Jumpers ENA, ENB e 5V da L298N no lugar.**
4. Pinos IN da L298N no Uno (D5, D6, D3, D11).
5. 5 V e GND do Uno nas trilhas da mini protoboard; dali para todos os sensores.
6. Sinais dos sensores um por um, conferindo com a tabela.

## Primeira vez que liga (checklist)

- [ ] Bateria carregada: meça, **7,4 a 8,4 V** entre + e − do suporte.
- [ ] Com a chave desligada, meça continuidade entre + e − da bateria: **não pode apitar** (curto).
- [ ] Robô **em cima de um apoio, rodas no ar**.
- [ ] Liga a chave: o LED do Uno acende, a L298N acende o LED vermelho, nada esquenta em 30 s.
- [ ] Meça 5 V na protoboard (entre 4,8 e 5,2 V).
- [ ] Grave o teste de motores (roteiro em [codigo/LEIA-ME.md](codigo/LEIA-ME.md)): cada lado para frente e para trás. Se um lado girar ao contrário, troque os fios daquele lado na L298N (não no código).
- [ ] Só depois disso: robô no chão.
