# Estratégia do Robô 1 — como pontuar e em que ordem desenvolver

Tudo aqui vem do Manual de Regras da OBR 2026 (v1.1, julho/2026) e do Manual de Construção da Arena (v1.2). Pontuação e medidas estão resumidas em [../00-regras/RESUMO_REGRAS_2026.md](../00-regras/RESUMO_REGRAS_2026.md).

## Onde estão os pontos

A conta final é `(pontos do trajeto + chegada) x multiplicadores do resgate`. Para quem está começando, o trajeto é tudo:

| O quê | Pontos | Dificuldade para este robô |
|---|---|---|
| Cada ladrilho até o checkpoint, na 1ª tentativa | 5 | baixa: é seguir linha |
| Chegada (parar 5 s na faixa vermelha) | até 60 (−5 por falha) | baixa, e vale mais que tudo |
| Interseção / beco com verde | 10 cada | média |
| Gap, lombada, rampa | 10 por ladrilho | baixa a média |
| Obstáculo, gangorra | 20 cada | média |
| Resgatar vítima (Nível 2) | x1,3 cada | alta: fica para a fase 8 |

Um robô que só segue linha, obedece o verde e para na chegada já faz uma pontuação respeitável. **Cada falha de progresso custa 5 da chegada e reduz os pontos por ladrilho** (5 → 3 → 1 → 0 conforme a tentativa). Não chutar é melhor que arriscar.

## Ordem de desenvolvimento

Cada fase tem um critério para dar como pronta. Só passe para a próxima quando a atual cumprir o critério **com a bateria meio descarregada** (é assim que a rodada termina).

### Fase 0 — um teste por peça (1 a 2 aulas)
Motores (cada lado, frente e ré), cada TCRT5000 (valor no branco e no preto), cada TCS34725 (cor no branco, preto, verde, vermelho e prata), MPU6050 (ângulo parado e inclinado), HC-SR04 (distância de uma parede), botão e buzzer. O roteiro está em [codigo/LEIA-ME.md](codigo/LEIA-ME.md).
**Pronto quando:** cada peça responde como esperado e o resultado está anotado (valores reais, não os da internet).

### Fase 1 — seguir linha
- **Calibração:** passe a barra sobre o branco e o preto e guarde mínimo e máximo de cada sensor. Normalize cada leitura para 0 a 1000.
- **Posição:** média ponderada dos 4 sensores (pesos 0, 1000, 2000, 3000). Centro = 1500.
- **Controle:** comece só com P (sem D, sem I), velocidade baixa. Suba o P até o robô oscilar e volte ~40 %. Depois o D para amortecer. **I quase nunca ajuda em seguidor de linha** (acumula nas curvas e joga o robô para fora).
- **Curva de 90°:** o sensor da ponta vê a linha e o do meio perde: pare, gire para aquele lado pelo giroscópio até o sensor do meio achar a linha.
- **Linha perdida:** guarde de qual lado ela sumiu. Sumiu pela ponta = curva (gire para lá). Sumiu pelo meio = gap (siga reto).
**Pronto quando:** dá 3 voltas seguidas sem sair numa pista com reta, curva aberta, curva de 90° e zigue-zague.

### Fase 2 — gap e lombada
- Gap: a linha some com os sensores do meio por último. Siga reto por até ~18 cm (no Nível 2 o gap tem até 15 cm e sempre fica em trecho reto, com 5 cm de linha reta antes). Achou a linha: volta ao controle normal.
- Lombada (até 1 cm, branca): a 4x4 e o chanfro do bloco de sensores passam. Só não acelere em cima dela.
**Pronto quando:** passa gap de 15 cm e 3 lombadas seguidas sem perder a linha.

### Fase 3 — verde (interseção e beco sem saída)
A marcação verde tem 25 x 25 mm e fica **antes** do cruzamento, do lado de dentro da curva. Verde depois do cruzamento é para quem vem do outro lado e deve ser ignorado.
1. Enquanto segue linha, os 2 TCS34725 leem cor o tempo todo e guardam "vi verde à esquerda" e "vi verde à direita" nos últimos ~60 mm andados.
2. Quando os 4 IR veem preto ao mesmo tempo (cruzamento), ande mais ~40 mm reto: os sensores de cor, que ficam 39 mm atrás, passam por cima da região da marcação.
3. Decida: verde só à esquerda = vira 90° à esquerda; só à direita = 90° à direita; nos dois = meia-volta (beco sem saída, 180°); nenhum = segue reto.
4. Limpe a memória de verde depois de decidir.
- **Verde com o TCS34725:** use a proporção entre os canais (verde / soma), não o valor bruto, que muda com a altura e a luz. Calibre branco, preto e verde no dia.
**Pronto quando:** acerta 10 de 10 cruzamentos de cada tipo (sem verde, esquerda, direita, beco).

### Fase 4 — chegada (60 pontos)
A faixa vermelha tem 25 mm e atravessa o ladrilho de chegada. Os 2 sensores de cor veem vermelho: pare imediatamente e **fique parado 5 s**. Se passar da faixa, é falha de progresso. Ande devagar quando os sensores de cor virem algo diferente de branco e preto.
**Pronto quando:** para em cima da faixa em 10 de 10 tentativas, vindo em velocidade normal.

### Fase 5 — obstáculo (20)
A base do obstáculo vai de 3 x 5 cm a 10 x 12 cm, e a altura de 15 a 25 cm (manual da arena, p. 15 e 16). Pode ser transparente: por isso ultrassom, e não laser. Fica preso no ladrilho, num trecho reto com 10 cm de linha antes e depois; se o robô tirar ele do lugar, é falha de progresso.
1. HC-SR04 mede menos de ~10 cm: pare.
2. Contorno em "U" pelo giroscópio: gire 90° para um lado, ande o bastante para passar a largura do maior obstáculo (~15 cm), gire 90° de volta, ande até passar o comprimento, gire 90°, volte até achar a linha, gire para seguir.
3. **Volte na mesma linha, logo depois do obstáculo.** Se pegar outra linha, é falha de progresso.
**Pronto quando:** contorna o obstáculo grande (10 x 12 cm) e o pequeno (3 x 5 cm) sem encostar, 5 de 5.

### Fase 6 — rampa e gangorra
- MPU6050: inclinação para cima > ~10° = rampa subindo: aumente a velocidade base. Para baixo = desça devagar (o robô tende a disparar).
- Gangorra (inclinação de ~20° que vira no meio): ao sentir a inclinação mudar de sinal, pare 1 s para ela baixar, depois continue.
- A regra não deixa subir ou descer a rampa sem seguir linha: continue o controle de linha o tempo todo.
**Pronto quando:** sobe e desce uma rampa de 25° e passa a gangorra sem sair da linha.

### Fase 7 — sala de resgate: entrar e sair
A entrada tem uma fita prata de 25 mm (brilha mais que o branco, nos IR e no sensor de cor); a saída, uma fita preta de 25 mm. A sala tem 90 x 90 ou 120 x 90 cm com paredes de 10 cm.
- Com só um ultrassom na frente, a saída mais simples é contornar a sala: ande até a parede ficar a ~8 cm, gire 90°, repita, sempre olhando o chão. Quando os IR cruzarem uma faixa preta larga, é a saída: siga a linha dali.
- **Plano B garantido pela regra:** depois da 3ª tentativa num checkpoint, a equipe pode avançar para o próximo. Se a sala não sair, desista dela e garanta o trajeto final e a chegada.

### Fase 8 (opcional) — garra para o Nível 2
A área de resgate do Nível 2 tem **parede de 6 cm**: a vítima precisa ser levantada. O caminho mais curto é adaptar a garra do Robô 2 (braço em U + pinça, 2 servos) na frente do tampo, nos pinos D9 e D10 já reservados, com um step-down de 5 V só para os servos (o 5 V do Uno não aguenta servo). As contas de geometria da garra estão no gerador do Robô 2 (`resolver_pivo`).

## No dia da competição

- **Calibração:** a equipe tem **no máximo 2 minutos**, e só pode colocar o robô na arena para ler sensores; não pode rodar o percurso. Deixe uma rotina de calibração pronta: segurar o botão ao ligar = modo calibrar (passa o robô sobre branco, preto, verde, vermelho, prata; bipa a cada cor).
- **Falha de progresso:** avise o juiz antes da rodada qual é o procedimento, e só ele pode ser usado. Sugestão: "desligo a chave, ligo, aperto o botão". O programa tem que recomeçar do zero sozinho.
- **Desafio surpresa (x1,5, só na fase estadual):** 30 minutos para mudar o programa e cumprir uma tarefa pequena (piscar, apitar, parar em algo). Código organizado em funções (andar, girar, ler cor, apitar) é o que deixa fazer isso em 30 minutos.
- **Leve:** bateria carregada extra, cabo USB, abraçadeiras, fita dupla-face, parafusos, um TCRT5000 e um TCS34725 de reserva.

## Se outra equipe também for montar este modelo

O manual diz que robôs com 50 % ou mais de semelhança, ou códigos parecidos, podem ser desclassificados (p. 8 e p. 56). Então cada equipe **escreve o próprio código** e muda a mecânica. O que dá para mudar sem estragar o projeto (tudo no bloco PARÂMETROS de `3d/gerar_robo1.py`):

- entre-eixos (`ENTRE_EIXOS`), largura das placas e altura das colunas;
- posição e passo dos sensores de linha (`Y_IR`, `PASSO_IR`), distância até os sensores de cor (`Y_COR`);
- posição da alça, do botão e da chave; formato do tampo;
- tração 2x4 com patim, no lugar da 4x4 (menos motores, outra estratégia de rampa);
- trocar o contorno do obstáculo por outro caminho (outro lado, outra sequência).
