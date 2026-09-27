# Estratégia do Robô 4 — visão computacional sem perder o que já funciona

Tudo aqui vem do Manual de Regras da OBR 2026 (v1.1) e do Manual de Construção da Arena (v1.2). Resumo das regras em [../00-regras/RESUMO_REGRAS_2026.md](../00-regras/RESUMO_REGRAS_2026.md); a pontuação e a ordem das fases do percurso são as mesmas do [Robô 3](../03-robo3-avancado-esp32s3/ESTRATEGIA.md).

## A ideia

A câmera é mais forte onde os sensores do Robô 3 são fracos: **ver à frente** (curva chegando, verde antes do cruzamento, linha depois do gap) e **ver longe** (vítimas e triângulos na sala inteira). Nos trechos em que um sensor simples resolve bem (linha logo embaixo do robô, parede ao lado, rampa), o robô continua usando o sensor. Assim a visão soma pontos sem virar um ponto único de falha.

| Tarefa | Quem resolve | Quem confirma |
|---|---|---|
| Seguir linha | câmera (olha à frente) | QTR-8A (embaixo) |
| Verde | câmera (vê a marcação antes de chegar) | TCS34725 do chão |
| Gap | câmera (vê onde a linha volta) | QTR-8A |
| Obstáculo | HC-SR04 + laser do lado | câmera acha a linha depois |
| Rampa, gangorra | MPU6050 | — |
| Vítimas | câmera (sala inteira) | laser da frente (distância) e cobre (viva/morta) |
| Triângulos | câmera (verde e vermelho de longe) | TCS34725 da frente (encostado) |
| Saída da sala | câmera (faixa preta na abertura) | QTR-8A |
| Chegada | TCS34725 do chão | câmera |

## Ordem de desenvolvimento

### Fase 0 — o robô "burro" primeiro
1. Prepare o Pi (sistema, câmera, OpenCV, porta serial) pelo [codigo/LEIA-ME.md](codigo/LEIA-ME.md).
2. Programe o **ESP32-S3 como executor**: recebe comandos, lê todos os sensores, manda as leituras para o Pi e **para os motores se o Pi calar por 300 ms**.
3. No Pi, um programa de teste que manda andar e mostra as leituras que chegam.
**Pronto quando:** o Pi faz o robô andar, girar e mexer a garra, e puxar o cabo USB para o robô em menos de 300 ms.

### Fase 1 — seguir linha pela QTR (como o Robô 3)
Com a barra e o controle no Pi ou no S3. É o plano B do robô inteiro: se a câmera der problema no dia, ainda dá para fazer o percurso.
**Pronto quando:** cumpre as fases 1 a 6 do Robô 3 (linha, gap, verde, chegada, obstáculo, rampa).

### Fase 2 — linha pela câmera
- Use imagem pequena (320 x 240) e o canal de brilho (V do HSV ou tons de cinza).
- **Máscara:** a parte de baixo da imagem mostra a frente do próprio robô; recorte fora.
- Divida a região útil em 3 faixas horizontais (perto, meio, longe) e ache o centro da linha em cada uma. A faixa de perto dá o erro; a de longe avisa a curva, e o robô reduz antes.
- A câmera está no canto esquerdo: calibre o "meio do robô" na imagem com o robô parado em cima de uma reta.
- **Tempo:** quadro de 33 ms (30 quadros/s) + processamento ~10 ms = o robô anda ~13 mm a 0,3 m/s antes de reagir. Por isso a câmera olha à frente.
**Pronto quando:** segue a pista de testes mais rápido que pela QTR, sem sair.

### Fase 3 — verde, gap e chegada pela câmera
- Verde: máscara HSV do verde; um quadrado de ~25 mm antes do cruzamento, do lado de dentro. A câmera vê a marcação **antes** de o robô chegar: decida com antecedência e confirme com os TCS34725 do chão.
- Gap: quando a linha some na faixa de perto mas aparece na de longe, siga reto até ela.
- Chegada: faixa vermelha atravessando a pista; pare com o TCS34725 do chão em cima dela.
**Pronto quando:** 10 de 10 cruzamentos certos na velocidade de competição.

### Fase 4 — sala de resgate pela câmera
- **Entrada:** fita prata (brilho alto e reflexo). Reflexo engana câmera: confirme com a QTR.
- **Vítimas:**
  - morta (preta): círculo escuro no piso branco, fácil (limiar + formato redondo);
  - viva (prata): esfera que reflete a sala; procure contorno redondo e ponto de brilho forte (reflexo da luz), e confirme a distância com o laser da frente.
- **Triângulos:** áreas grandes verde e vermelha (HSV), nos cantos sem entrada/saída. Anote a direção de cada um pelo giroscópio.
- **Saída:** faixa preta na abertura de uma parede.
- **Plano:** gire parado olhando a sala → vá na vítima mais perto → pegue (fase 8 do Robô 3) → confirme viva/morta pelo cobre → leve ao triângulo da cor certa → solte → repita → saia.
- As áreas podem trocar de canto depois de uma falha de progresso (p. 41): refaça a varredura.
**Pronto quando:** 3 vítimas certas e a saída em menos de 2 min 30 s, 3 de 5 vezes, com a luz do ginásio (teste com luz diferente da sala de aula).

### Fase 5 — robustez
- Teste com luz forte, luz fraca, sombra do próprio robô e reflexos no piso.
- Meça o tempo de cada quadro no Pi; se passar de 40 ms, reduza a imagem.
- Grave vídeos das rodadas de treino (no Pi, com o sistema gravável) e ajuste os limiares com eles.

## No dia da competição

- **Ligue o robô antes da sua vez:** o Pi leva ~20 a 30 s para iniciar. Deixe o programa iniciar sozinho no boot e esperando o botão.
- **Procedimento de falha de progresso:** declare **"aperto o botão"** (o programa volta ao começo sem reiniciar o Pi). Desligar e ligar custaria 30 s de rodada.
- **Wi-Fi e Bluetooth:** leve o `config.txt` com `dtoverlay=disable-wifi` e `dtoverlay=disable-bt` para mostrar, e o resultado de `ip link` sem `wlan0` (manual, p. 12: a equipe precisa provar).
- **Câmera:** a regra proíbe câmera com reconhecimento pronto (p. 13). A OV5647 só entrega a imagem; tenha o código aberto para mostrar que o reconhecimento é de vocês. Não use modelo de reconhecimento treinado por outras pessoas: o trabalho tem que ser da equipe.
- **Calibração (2 min):** limiares de cor da câmera (branco, preto, verde, vermelho, prata) e dos sensores, com a luz da arena.
- **Leve:** LiPo carregada + carregador + saco antichama, cartão SD reserva **com a imagem do sistema já pronta**, cabo USB e cabo flat reserva, lente limpa (pano de óculos).

## Se outra equipe também montar este modelo

Semelhança de 50 % ou mais entre robôs ou códigos pode desclassificar (p. 8 e p. 56). Este modelo herda os parâmetros do Robô 3 e acrescenta os seus no topo de `3d/gerar_robo4.py`: altura do andar do Pi (`ALT_COLUNA_PI`), posição e inclinação da câmera (`CAM_POS`, `CAM_INCL`), posição do botão e da chave no andar. A estratégia de visão (o que a câmera faz e o que fica com os sensores) também é uma escolha da equipe.
