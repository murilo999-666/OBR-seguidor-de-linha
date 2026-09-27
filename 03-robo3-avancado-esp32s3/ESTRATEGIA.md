# Estratégia do Robô 3 — como pontuar e em que ordem desenvolver

Tudo aqui vem do Manual de Regras da OBR 2026 (v1.1, julho/2026) e do Manual de Construção da Arena (v1.2). Pontuação e medidas estão resumidas em [../00-regras/RESUMO_REGRAS_2026.md](../00-regras/RESUMO_REGRAS_2026.md).

## Onde estão os pontos

`(pontos do trajeto + chegada) x multiplicadores do resgate`. Este robô foi feito para buscar o multiplicador máximo: **3 vítimas nas áreas certas = x1,3 x 1,3 x 1,3 = x2,20**. Mas o multiplicador só multiplica o que o robô pontuou antes e depois da sala: percurso e chegada continuam sendo a base.

| O quê | Pontos |
|---|---|
| Cada ladrilho até o checkpoint (1ª / 2ª / 3ª tentativa) | 5 / 3 / 1 |
| Chegada (parar 5 s na faixa vermelha) | 60 − 5 por falha de progresso |
| Interseção / beco com verde | 10 cada |
| Gap, lombada, rampa | 10 por ladrilho |
| Obstáculo, gangorra | 20 cada |
| Vítima na área certa / errada | x1,3 / x1,1 cada |
| Desafio surpresa (só estadual) | x1,5 |

**Exemplo:** trajeto 180 + chegada 60 = 240. Com as 3 vítimas certas: 240 x 2,20 = 527. Com 2 certas e a chegada perdida por falta de tempo: 180 x 1,69 = 304. **Controle o relógio na sala.**

## Ordem de desenvolvimento

Critério de "pronto" sempre **com a bateria meio descarregada** (medida pelo GPIO 10).

### Fase 0 — um teste por peça
Cada motor (os 4, cada lado para frente e ré), os 8 sensores da barra, os 3 TCS34725 (cada canal do TCA9548A), os 2 VL53L0X, o HC-SR04, o MPU6050, o divisor da bateria (compare com o multímetro), botão, buzzer, os 2 servos, microchave e cobre. Roteiro em [codigo/LEIA-ME.md](codigo/LEIA-ME.md).

### Fase 1 — seguir linha
- Calibração mínimo/máximo por sensor, normalização 0 a 1000.
- **Posição:** média ponderada dos 8 sensores (pesos 0 a 7000). Centro = 3500.
- Controle P+D, começando só com P. Com 8 sensores a 7 mm não há zona morta: o D pode ser mais alto que no Robô 2 sem oscilar.
- **4x4 gira derrapando:** num giro no lugar as rodas escorregam de lado, e o giro real é menor que o calculado pela roda. Gire sempre pelo giroscópio.
**Pronto quando:** 3 voltas seguidas sem sair (reta, curva, 90°, zigue-zague), na velocidade que você quer usar na competição.

### Fase 2 — gap e lombada
Gap: linha some pelo meio da barra → reto até ~18 cm. Lombada: 4x4 e chanfro passam; só não acelere em cima.
**Pronto quando:** gap de 15 cm e 3 lombadas seguidas sem perder a linha.

### Fase 3 — verde sem andar a mais
Os TCS34725 do chão ficam 18 mm atrás da barra. Quando a barra vê o cruzamento (os 8 sensores no preto, ou os de uma ponta junto com os do meio), eles estão **em cima da região da marcação verde** (os 25 mm antes do cruzamento). Leia a cor nesse instante e decida: esquerda, direita, meia-volta (verde nos dois) ou reto.
- Use a proporção verde / soma dos canais; calibre branco, preto e verde no dia.
- Para robustez, guarde também o "vi verde" dos últimos ~40 mm, como no Robô 2.
**Pronto quando:** 10 de 10 cruzamentos de cada tipo.

### Fase 4 — chegada
Vermelho nos 2 sensores do chão: pare e fique 5 s. Ande devagar quando a cor não for branco nem preto.
**Pronto quando:** 10 de 10 paradas em cima da faixa.

### Fase 5 — obstáculo
- HC-SR04 da frente mede menos de ~10 cm: pare. (O laser não serve aqui: obstáculo pode ser transparente.)
- Gire 90° à esquerda (o laser do lado direito passa a ver o obstáculo), ande até ele sumir do laser, gire de volta e contorne mantendo ~8 cm pelo laser do lado, até achar a **mesma linha** depois dele.
**Pronto quando:** 5 de 5 com o obstáculo grande e o pequeno, sem encostar.

### Fase 6 — rampa e gangorra
4 motores dão folga: sobe a 25° com ~7 % do torque de cada motor. Rampa detectada pelo MPU6050; na descida, reduza. Gangorra: ao mudar o sinal da inclinação, pare 1 s. Sempre seguindo linha (a regra pede).
**Pronto quando:** 5 de 5 na rampa e na gangorra.

### Fase 7 — sala: entrar, mapear, sair
- Fita prata na entrada (mais clara que o branco na barra). Entre ~15 cm e siga a parede pela direita com o laser do lado (~8 cm).
- **Durante a volta pela parede, anote** (pelo giroscópio e pela distância andada): onde ficam os cantos, onde apareceu parede de 6 cm à frente antes do canto (**triângulo**) e onde fica a faixa preta da saída.
- Relógio: guarde o tempo de entrada; passou do limite, saia.
**Pronto quando:** entra, dá a volta, marca os triângulos e sai pela fita preta em 5 de 5 salas diferentes.

### Fase 8 — cor do triângulo
Encoste o para-choque na parede do triângulo (de frente para ela) e leia o TCS34725 da frente: verde ou vermelho. Guarde a cor junto com a posição do triângulo.
- As áreas podem ser trocadas de canto **depois de uma falha de progresso** (manual, p. 41): nesse caso, apague o que foi anotado e leia de novo.
**Pronto quando:** acerta a cor dos dois triângulos 10 de 10 vezes, com as luzes do ginásio.

### Fase 9 — pegar e entregar
1. **Achar a vítima:** gire parado de 5° em 5° lendo o laser da frente (a 18 mm do chão, feixe estreito). Uma leitura bem menor que a parede, na altura baixa, é bola: vá até ~15 cm.
2. **Pegar:** abaixe a garra aberta, ande devagar até a microchave fechar, feche a pinça, suba para "carregar".
3. **Viva ou morta:** cobre fechado = prata (viva, vai para o verde); aberto = preta (morta, vai para o vermelho).
4. **Entregar:** vá até o triângulo da cor certa (posição anotada na fase 7), encoste o para-choque, suba a garra para "soltar", abra, espere 0,5 s, recue e recolha. A vítima só conta se ficar inteira dentro da área, sem contato com o robô, e o robô sair da área sem ela (p. 42).
5. **Ordem:** pegue a vítima mais perto primeiro. Se a garra fechar vazia, marque o ângulo e siga.
**Pronto quando:** 3 vítimas certas e a saída em menos de 2 min 30 s, 3 de 5 vezes.

## No dia da competição

- **Calibração** (máximo 2 min, só lendo sensores): segurar o botão ao ligar = modo calibrar (barra, cor do chão, cor da frente num pedaço verde e num vermelho, se houver).
- **Bateria:** meça pelo GPIO 10 antes de cada rodada e **não largue abaixo de 7,6 V** (a LiPo de 1300 mAh dá ~50 min, mas a tensão cai no fim e a velocidade junto).
- **Falha de progresso:** avise o procedimento ao juiz antes da rodada. Robô parado 10 s ou perdido da linha também é falha. Depois da 3ª tentativa, pode pular para o próximo checkpoint.
- **Lasers:** leve impresso o datasheet do VL53L0X mostrando "Class 1" (a inspeção pede, p. 13).
- **Wi-Fi e Bluetooth:** leve o código aberto para mostrar que o rádio não é ligado.
- **Leve:** LiPo carregada + carregador com balanceador + saco antichama, álcool para os pneus, SG90 e TCS34725 reserva, fita dupla-face, parafusos.

## Se outra equipe também montar este modelo

Semelhança de 50 % ou mais entre robôs ou códigos pode desclassificar (p. 8 e p. 56). Cada equipe escreve o próprio código e muda a mecânica pelo bloco PARÂMETROS de `3d/gerar_robo3.py`: entre-eixos (`ENTRE_EIXOS`), posição da barra e dos sensores de cor (`Y_QTR`, `Y_COR`), altura do laser da frente (`Z_VL_FRENTE`), lado do laser de parede, geometria da garra (`PEGAR`, `SOLTAR`, `Z_PIVO`), posição de botão, chave e alça.
