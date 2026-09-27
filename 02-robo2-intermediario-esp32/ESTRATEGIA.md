# Estratégia do Robô 2 — como pontuar e em que ordem desenvolver

Tudo aqui vem do Manual de Regras da OBR 2026 (v1.1, julho/2026) e do Manual de Construção da Arena (v1.2). Pontuação e medidas estão resumidas em [../00-regras/RESUMO_REGRAS_2026.md](../00-regras/RESUMO_REGRAS_2026.md).

## Onde estão os pontos

A conta final é `(pontos do trajeto + chegada) x multiplicadores do resgate`. O multiplicador só vale alguma coisa se houver pontos para multiplicar: **percurso e chegada vêm primeiro**, a garra depois.

| O quê | Pontos | Dificuldade para este robô |
|---|---|---|
| Cada ladrilho até o checkpoint, na 1ª tentativa | 5 | baixa: é seguir linha |
| Chegada (parar 5 s na faixa vermelha) | até 60 (−5 por falha) | baixa, e vale mais que qualquer desafio |
| Interseção / beco com verde | 10 cada | média |
| Gap, lombada, rampa | 10 por ladrilho | baixa (rampa: ver aderência) |
| Obstáculo, gangorra | 20 cada | média |
| Vítima na área certa (viva no verde, morta no vermelho) | x1,3 cada | alta |
| Vítima na área errada | x1,1 cada | alta |

**Exemplo de conta:** trajeto de 150 pontos + chegada de 60 = 210. Com as 3 vítimas no primeiro triângulo que o robô achar, o multiplicador fica em x1,57 ou x1,86, e o total vai para 330 a 390. Sem a chegada (robô preso na sala), seriam 150 x 1,86 = 279: **sair da sala a tempo vale mais que a terceira vítima**.

## Ordem de desenvolvimento

Cada fase tem um critério para dar como pronta. Só passe para a próxima quando a atual cumprir o critério **com a bateria meio descarregada** (é assim que a rodada termina).

### Fase 0 — um teste por peça (2 aulas)
Motores (cada lado, frente e ré), cada TCRT5000 (branco, preto, prata), cada TCS34725 (branco, preto, verde, vermelho, prata), MPU6050, os 2 HC-SR04, botão, buzzer, os 2 servos (ângulos de pegar, soltar e carregar), microchave e contatos de cobre (bola embrulhada em papel-alumínio e uma bola preta). O roteiro está em [codigo/LEIA-ME.md](codigo/LEIA-ME.md).
**Pronto quando:** cada peça responde como esperado e os valores reais estão anotados.

### Fase 1 — seguir linha
- **Calibração:** passe a barra sobre o branco e o preto e guarde mínimo e máximo de cada sensor. Normalize cada leitura para 0 a 1000.
- **Posição:** média ponderada dos 5 sensores (pesos 0, 1000, 2000, 3000, 4000). Centro = 2000.
- **Controle:** comece só com P, velocidade baixa. Suba o P até o robô oscilar e volte ~40 %. Depois o D para amortecer. I quase nunca ajuda em seguidor de linha.
- **Curva de 90°:** o sensor da ponta vê a linha e o do meio perde: pare, gire pelo giroscópio até o sensor do meio achar a linha.
- **Linha perdida:** guarde de qual lado ela sumiu. Pela ponta = curva; pelo meio = gap.
- **2 rodas e patim:** o robô gira no lugar em torno do eixo das rodas, que fica 10 mm atrás do meio. A frente varre mais que a traseira; nas curvas fechadas, diminua a velocidade base antes.
**Pronto quando:** dá 3 voltas seguidas sem sair numa pista com reta, curva aberta, curva de 90° e zigue-zague.

### Fase 2 — gap e lombada
- Gap: a linha some com os sensores do meio por último. Siga reto por até ~18 cm (no Nível 2 o gap tem até 15 cm e sempre fica em trecho reto). Achou a linha: volta ao controle normal.
- Lombada (até 1 cm): o chanfro do patim sobe. Passe devagar.
**Pronto quando:** passa gap de 15 cm e 3 lombadas seguidas sem perder a linha.

### Fase 3 — verde (interseção e beco sem saída)
A marcação verde tem 25 x 25 mm e fica **antes** do cruzamento, do lado de dentro da curva. Verde depois do cruzamento é para quem vem do outro lado.
1. Enquanto segue linha, os 2 TCS34725 guardam "vi verde à esquerda" e "vi verde à direita" nos últimos ~60 mm andados.
2. Quando todos os IR veem preto (cruzamento), ande mais ~40 mm reto: os sensores de cor, 39 mm atrás, passam pela região da marcação.
3. Verde só à esquerda = vira 90° à esquerda; só à direita = à direita; nos dois = meia-volta (beco sem saída); nenhum = segue reto.
- Use a proporção verde / soma dos canais, não o valor bruto. Calibre branco, preto e verde no dia.
**Pronto quando:** acerta 10 de 10 cruzamentos de cada tipo.

### Fase 4 — chegada (60 pontos)
A faixa vermelha tem 25 mm e atravessa o ladrilho de chegada. Os 2 sensores de cor veem vermelho: pare e **fique parado 5 s**. Ande devagar quando os sensores de cor virem algo diferente de branco e preto.
**Pronto quando:** para em cima da faixa em 10 de 10 tentativas.

### Fase 5 — obstáculo (20)
A base do obstáculo vai de 3 x 5 cm a 10 x 12 cm e a altura de 15 a 25 cm; pode ser transparente, por isso ultrassom e não laser. Ele fica preso no ladrilho: se o robô tirar do lugar, é falha de progresso.
1. Ultrassom da frente mede menos de ~10 cm: pare.
2. Gire 90° para a **esquerda** (o ultrassom do lado direito passa a olhar para o obstáculo).
3. Ande em frente até o ultrassom do lado parar de ver o obstáculo, mais meio robô.
4. Gire 90° para a direita e ande mantendo o obstáculo a ~8 cm pelo ultrassom do lado (seguir parede), até ele sumir de novo.
5. Gire para a direita e procure a linha. **Volte na mesma linha, logo depois do obstáculo.**
**Pronto quando:** contorna o obstáculo grande e o pequeno sem encostar, 5 de 5.

### Fase 6 — rampa e gangorra
- A rampa tem até 25° (±1°). **Neste robô quem limita é a aderência**, não o motor ([CALCULOS.md](CALCULOS.md), item 3): suba em velocidade constante, sem parar e arrancar no meio, e limpe os pneus com álcool antes da rodada.
- Descendo, reduza a velocidade: o peso vai para o patim da frente e o robô tende a disparar.
- Gangorra: ao sentir a inclinação mudar de sinal, pare 1 s para ela baixar, depois continue.
- A regra não deixa subir ou descer a rampa sem seguir linha: mantenha o controle de linha o tempo todo.
**Pronto quando:** sobe e desce uma rampa de 25° 5 de 5 vezes e passa a gangorra sem sair da linha.

### Fase 7 — sala de resgate: entrar e sair
A entrada tem uma fita prata de 25 mm (mais clara que o branco nos IR); a saída, uma fita preta de 25 mm. A sala tem 90 x 90 ou 120 x 90 cm, paredes brancas de pelo menos 10 cm, e a entrada e a saída podem estar em qualquer parede.
- Depois da fita prata, ande ~15 cm para dentro, gire até a parede ficar do lado direito e siga a parede pelo ultrassom do lado (~8 cm).
- Quando os IR cruzarem uma faixa preta larga numa abertura da parede, é a saída: saia e siga a linha.
- **Relógio na sala:** guarde o tempo de entrada. Passou do limite (comece com 2 min), vá para a saída, com ou sem vítima.
**Pronto quando:** entra, dá a volta pela parede e sai pela fita preta em 5 de 5 salas diferentes.

### Fase 8 — garra: pegar uma vítima parada
1. Grave os ângulos que você mediu na fase 0 (pegar, soltar, carregar e pinça aberta/fechada).
2. Com a vítima no chão, 15 cm à frente: abaixe a garra aberta, ande devagar em frente até a **microchave** fechar (ou até ~20 cm, se não fechar), feche a pinça, espere 0,3 s e suba para "carregar".
3. Leia o **cobre** com a garra fechada: contato fechado = viva (prata), aberto = morta (preta).
**Pronto quando:** pega 10 de 10 vítimas (de 40 e de 50 mm, vivas e mortas) e identifica certo o tipo de cada uma.

### Fase 9 — resgate completo
1. **Achar a vítima:** com a garra recolhida, gire parado de 10° em 10° medindo com o ultrassom da frente. Uma leitura bem menor que a das leituras vizinhas é um objeto; vá até ~15 cm dele e faça a fase 8. Se a garra fechar vazia, marque o ângulo e procure de novo.
2. **Achar um triângulo:** seguindo a parede, uma "parede" aparece à frente antes do canto: é a parede de 6 cm de uma área de resgate (ela fica a 30 cm do canto). Gire para ficar de frente para ela, encoste a frente, suba a garra para "soltar", abra, espere 0,5 s, recue e recolha a garra.
3. **Qual triângulo?** Este robô não vê a cor do triângulo (os sensores de cor olham para o chão). A estratégia mais simples é levar **todas as vítimas para o primeiro triângulo que achar**: multiplicador esperado x1,72 (x1,86 se for o verde, x1,57 se for o vermelho) e uma viagem curta por vítima. Com o upgrade opcional do terceiro sensor de cor (lista de materiais), dá para ler a parede e ir sempre para o certo: x2,20.
4. **A vítima só conta** se ficar inteira dentro da área, sem contato com o robô, e o robô sair da área sem ela (manual, p. 42).
**Pronto quando:** leva 2 vítimas para o triângulo e sai da sala em menos de 2 min, 3 de 5 vezes.

## No dia da competição

- **Calibração:** no máximo 2 minutos, só lendo sensores na arena (não pode rodar o percurso). Deixe pronta uma rotina: segurar o botão ao ligar = modo calibrar (passa sobre branco, preto, verde, vermelho, prata; bipa a cada cor).
- **Falha de progresso:** diga ao juiz, antes da rodada, qual é o procedimento ("desligo a chave, ligo, aperto o botão"). O programa tem que recomeçar sozinho. Robô parado por 10 s ou que perde a linha também conta como falha.
- **Depois da 3ª tentativa** num checkpoint, a equipe pode pular para o próximo. Se a sala não sair, pule e garanta o trajeto final e a chegada.
- **Desafio surpresa (x1,5, só na fase estadual):** 30 minutos para mudar o programa e cumprir uma tarefa pequena (piscar, apitar, parar em algo). Código organizado em funções é o que deixa fazer isso a tempo.
- **Leve:** bateria carregada extra, cabo USB, álcool e pano para os pneus, abraçadeiras, fita dupla-face, parafusos, um TCRT5000, um TCS34725 e um SG90 de reserva.

## Se outra equipe também for montar este modelo

O manual diz que robôs com 50 % ou mais de semelhança, ou códigos parecidos, podem ser desclassificados (p. 8 e p. 56). Cada equipe **escreve o próprio código** e muda a mecânica. O que dá para mudar sem estragar o projeto (bloco PARÂMETROS de `3d/gerar_robo2.py`):

- posição do eixo (`Y_EIXO`), largura das placas (`LARG_PLACA`), altura das colunas (`ALT_COLUNA`);
- sensores de linha e de cor (`Y_IR`, `PASSO_IR`, `Y_COR`);
- ultrassom do lado esquerdo em vez do direito (`X_SUP_LADO` negativo e o suporte espelhado);
- geometria da garra: pontos de pegar e soltar e altura do eixo (`PEGAR`, `SOLTAR`, `Z_PIVO`); o eixo e o comprimento do braço são recalculados sozinhos;
- posição do botão, da chave e da alça; formato do tampo;
- estratégia da sala: seguir a parede pela esquerda, varrer em faixas em vez de girar parado.
