# Manual de montagem do Robô 2 — Intermediário

Tempo: ~5 h de montagem (com a solda da placa ilhada) + ~11 h de impressão. Em cada imagem, a **peça nova aparece colorida** e o que já foi montado aparece em cinza.

## Antes de começar

**Ferramentas:** chave Phillips pequena, alicate de corte, ferro de solda, multímetro, paquímetro, tesoura, fita dupla-face de espuma, cola quente e abraçadeiras de nylon de 2,5 mm.

**Peças impressas** (PLA, camada 0,2 mm, 4 paredes, 25 % de preenchimento). Os arquivos estão em [3d/imprimir/](3d/imprimir/):

| Código | Peça | Qtd | Massa | Como deitar na mesa |
|---|---|---|---|---|
| R2-01 | Placa base | 1 | 60 g | de cabeça para baixo (berços para cima), sem suporte |
| R2-02 | Presilha do N20 | 2 | 2 g | face de baixo na mesa |
| R2-03 | Bloco de sensores | 1 | 28 g | patim na mesa, sem suporte |
| R2-04 | Suporte do ultrassom | 2 | 5 g | face da frente na mesa (o mesmo para a frente e para o lado) |
| R2-06 | Tampo | 1 | 54 g | face de baixo na mesa |
| R2-07 | Suporte do servo de elevação | 1 | 4 g | deitado (placa vertical na mesa) |
| R2-08 | Mancal do braço | 1 | 2 g | deitado |
| R2-09 | Garra: braço em U | 1 | 11 g | plano do U na mesa; **suporte só embaixo da plataforma do servo da pinça** |
| R2-10 | Garra: mordente móvel | 1 | 4 g | em pé, borda de baixo na mesa, sem suporte |
| R2-11 | Coluna | 4 | 2 g | em pé (ou espaçador M3 x 30 de latão ou nylon) |
| R2-12 | Alça | 1 | 10 g | deitada (o arco na mesa), sem suporte |
| R2-13 | Garra: mordente fixo | 1 | 4 g | aba na mesa, placa em pé, sem suporte |

Não existe R2-05: o suporte do ultrassom do lado é a mesma peça R2-04, só girada na montagem.

![Peças para imprimir](imagens/robo2_pecas_para_imprimir.png)

**Teste de encaixe antes de tudo:** imprima a placa base e as 2 presilhas e prenda um N20. O motor tem que ficar justo no berço, sem girar quando você força a roda com a mão. Se ficar frouxo ou apertado, mude a folga (`FOLGA` em `05-comum/cad/pecas_comuns.py`) e gere de novo.

## Passo 1 — Motores na placa base

![Passo 1](imagens/montagem/robo2_passo_01.png)

1. **Solde os fios nos motores antes** (vermelho e preto, ~15 cm). Depois de preso no berço, o terminal do N20 fica difícil de alcançar.
2. Vire a placa base com os berços para cima e deite cada N20 no berço, com o eixo para fora.
3. Feche com a presilha (R2-02) e **2 parafusos M3 x 10** em cada. Aperte até o motor não girar no berço, sem esmagar a caixa de redução.
4. Passe os fios pelos furos redondos perto dos berços.

**Confira:** os dois eixos saem na mesma altura e o robô, visto de cima, fica simétrico.

## Passo 2 — Rodas

![Passo 2](imagens/montagem/robo2_passo_02.png)

Empurre as rodas de 43 mm no eixo em D até sobrar ~1,5 mm entre a roda e o berço. Se a roda tiver parafuso de trava, aperte no lado reto do eixo.

## Passo 3 — Sensores de chão

![Passo 3](imagens/montagem/robo2_passo_03.png)

1. Encaixe os 5 TCRT5000 no bloco de sensores (R2-03), com o sensor passando pelos furos retangulares da frente. Um parafuso M3 no furo de cada módulo (ou fita dupla-face, se o furo do seu módulo não bater: CONFERIR).
2. Encaixe os 2 TCS34725 nas janelas de trás, com o LED virado para baixo. A janela funciona como "saia" contra a luz do ginásio.
3. Ligue os fios nos módulos antes de fechar: 5 TCRT5000 + 2 TCS34725 dão muitos jumpers, então agrupe com fita e marque cada um.
4. Prenda o bloco embaixo da placa base com **3 parafusos M3 x 12** vindos de cima (2 na frente, 1 atrás). Os fios sobem pelo rasgo da frente.

**Confira:** com o robô no chão, o fundo do bloco (patim) encosta no chão e a face dos TCRT5000 fica a ~5 mm dele.

## Passo 4 — Ultrassons

![Passo 4](imagens/montagem/robo2_passo_04.png)

1. **Frente:** HC-SR04 encaixado por trás do suporte (R2-04), com o cristal passando pela janela do meio. Suporte na frente da placa base com 2 parafusos M3 x 8.
2. **Lado direito:** o segundo HC-SR04 no outro suporte (R2-04), parafusado de lado na placa base, apontando para a direita. É ele que segue a parede na sala de resgate e no contorno do obstáculo.

## Passo 5 — Bateria, step-down e giroscópio

![Passo 5](imagens/montagem/robo2_passo_05.png)

1. **Bateria:** suporte 2x 18650 no meio da placa, bem para a frente, preso com 2 abraçadeiras pelos rasgos. O peso dela na frente é o que mantém o patim no chão e ajuda na rampa.
2. **Step-down:** do lado esquerdo, com fita dupla-face. **Antes de ligar qualquer coisa nele, ajuste a saída para 5,0 V** com o multímetro (o trimpot vem numa tensão qualquer e pode queimar o ESP32).
3. **MPU6050:** do lado direito, com fita dupla-face de espuma (amortece a vibração dos motores). A seta Y da placa aponta para a frente do robô.

## Passo 6 — Colunas e tampo

![Passo 6](imagens/montagem/robo2_passo_06.png)

4 colunas de 32 mm, presas por baixo da placa base com parafuso M3 x 8. O tampo vai por cima com mais 4 parafusos M3 x 8, depois de passar os fios pelos rasgos. Os dois rasgos da frente do tampo são por onde os braços da garra descem.

## Passo 7 — Placa ilhada, botão e chave

![Passo 7](imagens/montagem/robo2_passo_07.png)

1. **Solde a placa ilhada 7 x 9 cm antes** de parafusar, seguindo o [desenho da placa](eletrica/placa_ilhada.svg): barras fêmea do ESP32 e da TB6612, bornes, os 4 resistores dos divisores do ECHO, o transistor BC337 e o resistor de 1 kΩ do buzzer, o buzzer e a barra de conectores dos sensores.
2. Placa nos 4 ressaltos do tampo com parafusos M3 x 8. O USB do ESP32 fica para trás, fácil de alcançar.
3. Botão INICIAR no furo de 16 mm (esquerda, atrás) e chave liga/desliga no furo retangular (direita). Os dois ficam visíveis de cima, como a regra pede.

## Passo 8 — Garra

![Passo 8](imagens/montagem/robo2_passo_08.png)

**Primeiro, centralize os servos.** Com o ESP32 ligado, mande os dois servos para 90° e só então encaixe os horns. Se o horn entrar torto, a garra perde curso.

1. **Servo de elevação (MG90S):** no suporte R2-07 com 2 parafusos M2 x 6 nas orelhas; suporte no tampo (esquerda) com 2 parafusos M3 x 8. O eixo do servo aponta para fora do robô.
2. **Mancal (R2-08):** no tampo, do lado direito, com 2 parafusos M3 x 8.
3. **Braço em U (R2-09):** do lado direito, gira num parafuso M3 que entra pelo furo da ponta do braço e rosqueia no mancal (não aperte até travar: o braço tem que girar solto). Do lado esquerdo, parafuse o horn do servo no braço com os 2 parafusinhos que vêm com o servo.
   - Com o servo em 90°, o braço deve ficar apontando para a frente, **uns 25° acima da horizontal**. Assim as 3 posições cabem nos 180° do servo: pegar ≈ 90° − 76° = 14°, soltar ≈ 90° − 10° = 80° e carregar ≈ 90° + 76° = 166° (ou o contrário, dependendo do lado em que o servo ficou; descubra no teste).
4. **Mordente fixo (R2-13):** 2 parafusos M3 atravessando a barra do U, do lado direito.
5. **Servo da pinça (SG90):** de cabeça para baixo na torre do braço, com 2 parafusos M2 x 6. **Mordente móvel (R2-10)** em cima do horn, preso pelo parafuso do centro e um ponto de cola (só com o parafuso ele gira em volta dele). Com o servo em 90°, o mordente fica paralelo ao fixo (garra aberta).
6. **Contatos de cobre:** uma tira de fita de cobre de 10 mm na face de dentro de **cada** mordente, centrada na altura do meio da bola (~22 mm de comprimento). Solde um fio fino e flexível em cada tira: a do fixo vai no GPIO 12, a do móvel no GND. Teste com o multímetro: encostando uma bola embrulhada em papel-alumínio nos dois mordentes, tem que apitar.
7. **Microchave:** colada com cola quente na barra, entre os mordentes, com a alavanca para a frente. A bola empurra a alavanca quando entra toda na garra.
8. Passe os fios dos 2 servos, da microchave e do cobre pelo braço até a placa, com folga para o braço girar de "pegar" até "carregar" sem esticar nada.

**Confira:** gire o braço com a mão pelas 3 posições. Nada pode raspar no tampo, nos ultrassons ou na alça.

## Passo 9 — Alça

![Passo 9](imagens/montagem/robo2_passo_09.png)

A alça é obrigatória pela regra (o juiz pega o robô por ela). Prenda com 2 parafusos M3 x 8 vindos de baixo do tampo.

![Robô montado, vista explodida](imagens/robo2_explodida.png)

## Fiação

Siga o [esquema de ligações](eletrica/esquema_ligacoes.svg), a [alimentação](eletrica/alimentacao.svg) e a [tabela de pinos](eletrica/PINOS.md). Ordem que evita queimar coisa:

1. **Tudo sem bateria e sem o ESP32 encaixado.**
2. Bateria → chave → borne BAT da placa (VM da TB6612) e → entrada do step-down. GND da bateria no GND comum.
3. Saída do step-down (já ajustada em 5,0 V) → borne 5 V da placa (VIN do ESP32, ultrassons, servos, buzzer). Use fio 22 AWG: os servos puxam até ~1 A juntos.
4. Motores nos bornes AO1/AO2 (esquerdo) e BO1/BO2 (direito).
5. Sensores pelos conectores da borda de baixo da placa: TCRT5000, TCS34725 e MPU6050 **no 3,3 V**; HC-SR04 e servos no 5 V. O ECHO dos ultrassons passa pelo divisor 1 kΩ / 2,2 kΩ da placa.
6. Botão no GPIO 15 e GND; microchave no GPIO 33 e GND; tira de cobre do mordente fixo no GPIO 12 e a do móvel no GND.

## Primeira vez que liga (checklist)

- [ ] Bateria carregada: **7,4 a 8,4 V** entre + e − do suporte.
- [ ] Com a chave desligada, continuidade entre + e − da bateria: **não pode apitar** (curto).
- [ ] **Sem o ESP32 encaixado**, liga a chave: meça **5,0 V** no borne de 5 V. Se passar de 5,3 V, desligue e ajuste o step-down.
- [ ] Desliga, encaixa o ESP32, liga de novo: o LED vermelho da placa acende e nada esquenta em 30 s. Meça **3,3 V** no pino 3V3.
- [ ] Robô **em cima de um apoio, rodas no ar**.
- [ ] Grave o teste de motores (roteiro em [codigo/LEIA-ME.md](codigo/LEIA-ME.md)): cada lado para frente e para trás. Se um lado girar ao contrário, inverta os fios daquele motor no borne.
- [ ] Teste os servos **com o braço solto do horn** antes de prender: confirme que 90° é o meio e que nenhum ângulo usado faz o braço bater.
- [ ] Só depois disso: robô no chão.
