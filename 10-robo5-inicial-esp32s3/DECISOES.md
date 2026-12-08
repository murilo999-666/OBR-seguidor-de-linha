# Por que o Robô 5 é assim

Cada decisão do projeto, com o número que a justifica. Os números vêm do CAD (`3d/gerar_robo5.py`), do [CALCULOS.md](CALCULOS.md) e do simulador (`07-simulador`). **Nada foi medido num robô de verdade ainda.** Onde a conta depende de uma peça que vocês têm, está escrito CONFERIR.

## 1. Os componentes: só o que vocês já têm

O pedido foi usar só o que já existe: ESP32-S3, TB6612FNG, 2 N20 de 200 rpm 12 V, TCRT5000 analógicos, TCS34725, HC-SR04 e MPU6050. Por isso a compra fica em ~R$ 40: placa ilhada, barras de pinos, bornes, resistores, chave, botão, parafusos e arruelas. A roda boba (rodízio de 1" dos kits 2WD) também é de vocês. Ver [LISTA_DE_MATERIAIS.md](LISTA_DE_MATERIAIS.md).

| Peça | Quantas | Obrigatória? | Por quê |
|---|---|---|---|
| TCRT5000 | 5 | sim | com 15,6 mm entre eles, a linha de 19 mm sempre cobre 1 ou 2 sensores: a posição da linha nunca some no meio da fileira. Com 3 sensores sobraria um vão de 12 mm sem leitura |
| TCS34725 | 2 | sim | um de cada lado da linha, para saber **de que lado** está o verde. Com um só, o robô veria o verde mas não saberia para onde virar |
| HC-SR04 | 2 | o da frente sim; o do lado é opcional | o da frente acha o obstáculo. O do lado deixa o contorno sair justo (sem ele, o robô contorna por tempo e distância, o que erra mais) |
| MPU6050 | 1 | sim | giro de 90° e de 180° certo sem encoder, reta no gap e aviso de lombada e rampa. Sem ele, cada giro depende da bateria e do atrito |
| Roda boba (rodízio giratório de 1") | 1 | um apoio na frente é obrigatório: a roda boba ou o patim | é o 3º ponto de apoio (seção 3). O patim (cabeça de parafuso, versão `--patim`) faz o mesmo papel e deixa o robô mais curto |
| Divisor da bateria (47k/10k) | 1 | não | só para o código compensar a bateria caindo. Sem ele, o código assume 11,1 V |

**Por que 2 baterias:** foi o pedido (3 em série para os motores, 2 com regulador para o ESP32). E faz sentido: quando o motor arranca, a tensão da bateria dele cai, e se o ESP32 estivesse na mesma bateria poderia reiniciar. Separadas, uma não derruba a outra. Uma chave de 2 polos (DPDT) desliga as duas com uma alavanca, porque a regra deixa uma chave só (p. 14).

**Por que 3S para N20 de 12 V:** a 3S vai de 12,6 V (cheia) a 9,0 V (vazia). O código limita o PWM a 95 % (12 / 12,6) com ela cheia e compensa quando ela cai: o motor nunca passa dos 12 V dele.

**Regulador:** com 2S (8,4 a 6,0 V), tem que ser step-down (LM2596 ou MP1584). Um 7805 linear precisa de ~7 V na entrada e a 2S passa disso antes da metade da carga. Recarregue a 2S a ~6,8 V (conta no CALCULOS, seção 5).

## 2. Onde fica o peso (centro de massa)

O centro de massa calculado pelo CAD fica **31 mm à frente do eixo das rodas e 49 mm acima do chão** (robô de ~583 g, com os ~40 g da roda boba).

- **Rampa de 25° (a regra dá ±1°, a conta usa 26°):** o robô só não empina de ré se o centro de massa estiver à frente do eixo mais que `49 × tan 26° = 24,0 mm`. Está a 31,2 mm: **sobra 7,1 mm**. É por isso que as baterias, que são o maior peso (só as 5 células dão ~230 g), ficam em cima e na frente (`Y_BAT = 40 mm`; com o patim, 45).
- **Descendo a rampa de frente:** a rodinha encosta 81 mm à frente do eixo, e o centro de massa precisa ficar mais de 24 mm atrás dela para o robô não tombar para a frente. Sobram 25,8 mm.
- **Por que não mais para a frente:** a roda boba carrega o que as rodas não carregam (38 % do peso no plano). Com mais peso nela, as rodas patinam na rampa. Na conta do CALCULOS, as 2 rodas ficam com 82 % do peso na rampa e a aderência dá 1,4 vez a força pedida.
- **Por que não mais para trás:** com a roda boba, o bloco de sensores fica em cima do centro de massa. Se a lombada ou a crista da rampa encostar no bloco perto do centro de massa, o bloco segura quase todo o peso e as rodas ficam sem tração (seção 4). Com as baterias a 45 mm, o canto de trás da parte baixa do bloco ficava só 1 mm à frente do centro de massa, e no simulador o robô parou no alto da rampa apoiado nele. Com 40 mm a margem passou para 3 mm e a pista inteira foi de 6 para 9 sementes limpas em 12.
- **Arrancada:** no plano, a frente só levanta com aceleração acima de 6,2 m/s². Na rampa, acima de 1,27 m/s². O código limita a aceleração na rampa a ~0,5 m/s² (0,0015 por ms × 330 mm/s), menos da metade.
- **Raio de giro:** tudo cabe num círculo de 109 mm em volta do eixo. Quem fica mais longe é a ponta da base que segura a roda boba; dando ré, a rodinha vira para a frente e chega a 111,5 mm. O robô gira parado sem raspar numa parede a 115 mm (Regional, p. 24), mas **não a 100 mm (Nacional)**. Para a Nacional, a versão com patim (`--patim`) fecha em 99 mm.

## 3. As rodas e a roda boba

- **2 rodas + 1 roda boba = 3 pontos de apoio.** Três pontos sempre encostam no chão. Com 4, um fica no ar quando o chão não é plano, e o robô manca.
- **A roda boba é o rodízio giratório de 1" dos kits de chassi 2WD**, que vocês já têm. As medidas vêm de anúncios (Makerfabs, Yahboom, Electrokit), porque nenhum fabricante publica desenho: rodinha de 25 x 12,7 mm, 33,5 mm do chão ao topo da chapa (os anúncios vão de 32 a 35), chapa de 38 x 32 mm com furos a 30 x 24, ~40 g. Andando para a frente, a rodinha encosta 9 mm atrás do eixo de giro, a 81 mm à frente do eixo das rodas. O desvio de 9 mm é estimado: **meça** (MONTAGEM, antes do passo 1).
- **Por que ela vai em cima da base:** do chão ao topo da chapa são ~33,5 mm, e o fundo da base fica a 26,8 mm (o eixo das rodas de 43 mm está a 21,5). Por baixo não cabe. Em cima da ponta da base, com um calço de 2,4 mm (R5-10) e o garfo descendo por um furo de 31 mm, cabe. Se a de vocês tiver outra altura, só o calço muda.
- **Por que o bloco de sensores recuou:** girando, a rodinha varre um círculo de 45 mm em volta do eixo de giro, e nenhuma parte do bloco pode entrar nele. Dos lados não dá para desviar (os TCS precisam ficar a 22 mm da linha) e mais para a frente o robô passaria de 115 mm de raio. Então o bloco foi para trás do círculo, com 1,5 mm de folga: os TCRT foram de 62 para **37,5 mm** à frente do eixo, e os TCS de 45 para 20,7.
- **O que se ganha:** a rodinha rola (resistência de ~0,05 da carga, contra ~0,3 de um patim que arrasta) e sobe degrau melhor. Para empurrar uma rodinha de 25 mm contra um degrau de 6 mm, a força é `√(h(2r − h)) / (r − h)` = 1,6 vez a carga nela; o cone do patim (45°, μ = 0,3) pedia 1,9. E não precisa do parafuso de cabeça abaulada.
- **O que se perde:**
  - o robô ficou 11 mm mais comprido e não gira mais a 100 mm da parede (Nacional);
  - a altura dos sensores agora sai da roda boba e das rodas, e não de um ponto encostado ao lado deles: 1 mm a mais na roda boba sobe ~0,5 mm os TCRT;
  - quando o robô dá ré, o garfo vira 180° e dá um tranco de lado (o ponto de apoio pula 18 mm). O programa só dá ré quando não acha a linha depois de um gap ou de um balanço (lombada, gangorra).
- **A versão com patim está pronta em [versao-patim/](versao-patim/)** (STL, imagens e programa; o gerador refaz com `python 3d/gerar_robo5.py --patim`): o apoio é a cabeça de um parafuso M3 x 8 de cabeça abaulada (ISO 7380) embaixo do bloco, a 82 mm do eixo. A altura dos sensores fica presa ao ponto que encosta no chão, os TCRT ficam a 62 mm e o raio de giro fecha em 99 mm. O programa dela (`versao-patim/codigo/robo5_patim`) já tem `D_TCRT_EIXO = 62` e `D_TCS_EIXO = 45`. Ela também passou no simulador (RELATORIO, seção 2).

## 4. O bloco de sensores

### Encaixe sem parafuso

Como foi pedido, os 5 TCRT5000 e os 2 TCS34725 entram num bloco inteiriço de plástico e ficam presos por **trava e lingueta**: de um lado uma trava fixa avança 0,9 mm sobre a placa, do outro uma lingueta de 12 mm com um dente de 0,7 mm estala por cima. Nenhum parafuso atravessa as placas dos sensores. Para trocar um sensor, empurre a lingueta com a chave de fenda.

As linguetas têm 1,2 mm (3 linhas de 0,4 mm): por isso o bloco precisa de 3 paredes na impressão. Antes de imprimir o bloco inteiro, a fatia de teste R5-00 (5 g) confere o encaixe com os módulos de vocês.

### Altura dos sensores

| Sensor | Altura do chão | Por quê |
|---|---|---|
| TCRT5000 | 6 mm | o pico de sinal do TCRT5000 é a 2,5 mm, mas a 6 mm ele ainda dá ~60 % do pico (resposta `x·e^(1−x)`, com x = altura / 2,5), e o contraste entre o branco e a fita preta continua sobrando. A 4 mm, o fundo do bloco ficava a 1,65 mm do chão: o marcador de checkpoint prendia o bloco e a lombada de borda reta batia na face da frente |
| TCS34725 | 11,3 mm (8 mm na versão com patim) | o LED do próprio módulo ilumina o chão, e a cor sai das proporções em relação ao branco medido no INICIAR: a altura exata importa menos que no TCRT. Com a roda boba ele fica acima da lombada de 10 mm (próximo parágrafo) |

Na região dos TCRT, o **fundo do bloco fica a 3,65 mm do chão** (na versão com patim, 1,65 mm da cabeça do parafuso + 2 mm da arruela cônica). O marcador de checkpoint (disco laranja de 2 a 5 mm de espessura e Ø30 mm, p. 46) passa por baixo se tiver até 3 mm. O de 5 mm encosta no chanfro, que levanta o bloco (próximo item).

**Com a roda boba, a região dos TCS fica a 10,5 mm do chão.** O bloco fica entre as rodas e a roda boba, e a parte de trás dele passa por cima do centro de massa (y = 33). Quando uma lombada fica embaixo de um fundo reto atrás do centro de massa, o robô tomba para a frente em cima da roda boba e as rodas ficam no ar, sem tração. No simulador, com o fundo todo a 3,65 mm, o robô ficou parado em cima de lombadas de 5 e de 8 mm, e a pista inteira teve falha em 10 de 11 sementes. Por isso:

- atrás da janela dos TCRT (y = 34,3), o fundo sobe a 45° até 10,5 mm. Numa face inclinada o robô não fica parado: ele escorrega para a frente, porque o atrito do PLA é ~0,3;
- os TCS subiram para 11,3 mm. Mais alto que isso, a placa deles bate na presilha do N20, que desce até 14 mm do chão (o canto de trás do bloco tem um recorte para ela). Embaixo da placa do TCS fica só a borda de apoio de 1,4 mm;
- só a região dos TCRT, que fica à frente do centro de massa, continua baixa. Lombada embaixo dela levanta a roda boba, e as rodas continuam no chão empurrando.

O brilho do branco no TCS cai de ~3500 para ~2200 contagens no simulador, e a cor continua saindo das proporções em relação ao branco.

### Chanfros

A regra diz que a lombada pode ter **"qualquer formato"**, até 1 cm de altura (p. 29). Uma lombada de borda reta é um degrau. Quem chega nela primeiro é a rodinha da roda boba, que sobe rolando. Depois a lombada passa embaixo do bloco, entre a roda boba e as rodas, e o bloco tem que escorregar por cima dela:

- **Chanfro de 45° na frente do bloco**: a face da frente só começa a 12,5 mm do chão (lombada de 10 mm + 2,5 de folga).
- **Chanfros atrás (5 mm) e nos lados:** nenhuma quina viva embaixo do bloco engancha na lombada quando o robô entra torto, gira em cima dela ou desce de ré.

**Na versão com patim**, o apoio fica embaixo do bloco e quem chega na lombada é a cabeça do parafuso. Ali um **nariz cônico de 45°** em volta dela sobe até 9,45 mm e passa 3 mm à frente da face do bloco: a borda reta encosta primeiro no cone, que levanta a frente 1 mm a cada 1 mm andado. Ele é cortado em 2 peças para imprimir sem suporte (a parte de cima no bloco, os 2 mm de baixo na arruela R5-09). No simulador, os 3 primeiros jeitos falharam:

1. Um cone baixo, só até o fundo do bloco, deixava uma borda a 4 mm que travava de frente.
2. O cone rente à face do bloco tinha o topo a 6,45 mm, e o degrau de 6 mm travava em 2 de 4 sementes.
3. A calota do parafuso estava modelada de cabeça para baixo, e o ponto mais baixo nem era o centro da cabeça.

### Posição dos sensores

- **TCRT a 37,5 mm à frente do eixo**, logo atrás do círculo da rodinha da roda boba (seção 3). Mais perto do eixo, o robô percebe a curva mais tarde, mas um giro pequeno do robô mexe menos o sensor, e o seguidor oscila menos. No simulador, o mesmo `KP` e `KD` da versão com 62 mm funcionaram. Na versão com patim, a fileira fica a 62 mm, entre as rodas e o patim (a 82).
- **TCS 17 mm atrás dos TCRT e a 22 mm da linha, um de cada lado.** A marcação verde (25 mm) fica **antes** do cruzamento e encostada na linha. Quando os TCRT chegam no cruzamento, os TCS estão em cima do meio do quadrado verde: 9,5 mm da meia linha + 12,5 mm do meio quadrado = 22 mm. O robô decide sem andar mais. Um verde **depois** do cruzamento só passa embaixo dos TCS quando os TCRT já saíram do cruzamento, e o código ignora.
- **Os 2 TCS a 44 mm um do outro:** a faixa vermelha de chegada atravessa o ladrilho inteiro (p. 37), então os dois a veem juntos. O disco de checkpoint tem 30 mm e só cabe embaixo de um.
- **TCS com a barra de pinos para a frente** (`RZ_TCS = 0`): os conectores sobem pelo rasgo da placa base sem passar na frente dos TCRT.

## 5. A estrutura

- **Dois andares:** placa base (motores, bloco, placa ilhada) e tampo (baterias, chave, botão, alça), separados por colunas de 25 mm. A eletrônica fica entre os dois, longe da mão.
- **O tampo fica 2 mm acima do que a eletrônica pediria.** Na versão com patim, quando os TCRT subiram de 4 para 6 mm do chão, os conectores deles subiram junto e passaram a dobrar por baixo do ultrassom da frente, que subiu 2 mm, e o tampo, onde ele fica pendurado, subiu junto. Com a roda boba, os conectores ficam atrás, mas a altura ficou: a chapa da roda boba passa embaixo do suporte do ultrassom da frente, que começa a 35,3 mm do chão. Com a roda boba mais alta dos anúncios (35 mm), sobram 0,3 mm.
- **A parte de trás da base acaba 52 mm atrás do eixo, a 26,8 mm do chão:** ângulo de saída de 27°, então a traseira não raspa no fim da rampa de 25° + 1°.
- **Roda boba em cima da ponta da base:** uma língua de 44 mm de largura vai até 108 mm à frente do eixo, com o furo de 31 mm do garfo e 4 furos com rosca. O CAD confere, além das peças, o volume que a rodinha varre girando o garfo: nada encosta nele.
- **Parafusos:** o CAD modela a cabeça e a haste de cada parafuso, e o teste de interferência confere todos. Na versão com patim, isso achou 3 conflitos que o teste só com as peças não via:
  - o parafuso da frente do bloco ficava embaixo do pé da coluna da frente;
  - o de trás, no lado direito, ficava embaixo da aba do suporte do ultrassom;
  - o do topo das colunas da frente ficava embaixo dos suportes das baterias.

  As soluções:
  - um M3 x 25 de baixo prende o bloco e a coluna juntos;
  - um furo na aba deixa a cabeça passar;
  - um parafuso de cabeça chata fica rente ao tampo.

  Com a roda boba, o bloco recuou e as colunas da frente ficaram longe dele: os 4 parafusos do bloco são M3 x 12 de cima, e as colunas da frente vão presas por baixo como as de trás. O parafuso de trás do bloco fica 22 mm atrás dos TCRT: a 12 mm, ele caía a 1,8 mm do parafuso do suporte do ultrassom do lado. O furo da aba agora fica no parafuso da frente do bloco.
- **Modo econômico de filamento:** 2 paredes e 10 % de preenchimento nas peças sem carga, 3 paredes e 15 % nas que carregam (base, presilhas, bloco, alça). Janelas de alívio embaixo das baterias e da placa ilhada. Total: ~122 g de PLA.

## 6. Ligações

O detalhe está em [eletrica/PINOS.md](eletrica/PINOS.md). As decisões:

- **TCRT no ADC1 (GPIO 1, 2, 4, 5, 6):** o ADC2 do ESP32 não funciona junto com o rádio. O rádio está desligado, mas assim o código serve para qualquer ESP32.
- **Os 2 TCS têm o mesmo endereço I2C (0x29):** cada um fica num barramento (Wire nos GPIO 15/16, Wire1 nos 17/18). O MPU6050 (0x68) divide o barramento do TCS esquerdo.
- **TCRT, TCS, MPU6050 e lógica da TB6612 no 3,3 V:** com 5 V, a saída analógica do TCRT passaria de 3,3 V e poderia danificar o ADC.
- **ECHO dos HC-SR04 com divisor 1k/2,2k:** o ECHO sai com 5 V e o pino do ESP32 aguenta 3,6 V; o divisor dá 3,44 V.
- **GND comum** das duas baterias, senão a TB6612 não entende os sinais do ESP32.
- **Pinos livres para o resgate:** só os GPIO 8 e 9 de verdade (dá para os 2 servos da garra). O 3º TCS (cor da parede do triângulo) entra sem pino novo, com um multiplexador I2C TCA9548A. O ESP32-S3 com PSRAM octal (N16R8/N8R8) usa os GPIO 35, 36 e 37 por dentro: eles parecem livres, mas não são.

## 7. O programa

O código ([codigo/robo5/](codigo/robo5/)) é uma **base de estudo**: a equipe tem que entender e reescrever (regra de semelhança, seção 8). Prioridade a cada passo: **vermelho > obstáculo > cruzamento com verde > linha perdida (curva ou gap) > seguir a linha**.

### Seguir a linha

- PD sobre a posição da linha (de −1 a +1, média ponderada dos 5 TCRT normalizados pela calibração), com `KP = 0,60` e `KD = 0,030`. A velocidade cai quando o erro é grande.
- **Calibração automática:** ao apertar INICIAR, o robô gira ~30° para cada lado em cima da linha e guarda o menor e o maior valor de cada TCRT. Se algum não viu diferença de 300 entre o preto e o branco, a serial avisa `RUIM`.
- **Limitador de aceleração só na média das rodas, não na direção.** O que empina o robô na rampa é a aceleração para a frente, que é a média das duas rodas. Quando o limite valia também para a diferença entre elas, o robô demorava a corrigir e serpenteava na subida: no simulador, o erro ia de +0,5 a −1,0 e o rumo de +19° a −18° na rampa de 25°.

### Verde

- Decide **na entrada do cruzamento**, quando os TCS estão em cima do quadrado (seção 4). Vale o verde visto nos últimos 45 mm (`JANELA_VERDE_MM`).
- Verde de um lado: leva o eixo até o meio do cruzamento (37,5 mm dos TCRT + 9,5 mm de meia linha) e gira para o lado do verde pelo giroscópio. Para quando o sensor do meio acha a linha, depois de pelo menos 60° (no máximo 120°). Verde dos dois lados: meia-volta (para depois de 150°, no máximo 180°).
- Depois de virar, o verde fica ignorado por 60 mm, para o robô não decidir de novo no mesmo cruzamento.

### Curva fechada ou gap?

Quando os 5 TCRT veem branco, o robô olha o **histórico do rumo** (giroscópio), gravado a cada 10 mm nos últimos 160 mm. O gap da regra fica numa reta. Se o rumo mudou nos últimos 100 mm, a linha sumiu numa curva (no canto do zigue-zague, a fileira passa da quina com a linha ainda no meio, e o erro não diz para onde ela foi): o robô gira procurando. Se não mudou, é gap: segue reto pelo giroscópio até 300 mm, olhando também a cor (a linha da chegada acaba no meio da faixa vermelha).

Os 100 mm foram ajustados com os TCRT a 62 mm do eixo (versão com patim). Com a roda boba eles ficam a 37,5 mm e a quina passa embaixo da fileira em outro momento: no simulador, numa semente, o programa decidiu "gap" no zigue-zague e saiu reto. **É o primeiro ajuste a fazer no robô de verdade** (janela do histórico e limite de mudança do rumo).

### Lombada, rampa e gangorra: o robô balança

Quando a frente sobe ou desce, os TCRT mudam de altura e leem "preto" onde não tem linha. No simulador, numa lombada, o erro foi a −0,6 e o robô girou 75° em cima dela. Por isso o MPU6050 dá 3 avisos:

| Aviso | Quando | O que faz |
|---|---|---|
| `balancando()` | giro em X (arfagem) acima de 25 °/s, e mais 150 ms | segue reto no rumo de antes do balanço |
| `inclinado()` | arfagem relativa acima de 2,5° | linha sumida não vira curva nem gap |
| `arfagem_mexeu()` | balançando ou arfagem acima de 1,2° | congela o "último erro bom" da linha |

A **arfagem relativa** é o quanto o robô está inclinado em relação ao chão de 0,4 s atrás: uma integral do giro em X que "esquece" devagar. Na rampa ela volta a zero (a rampa é o chão novo), mas no começo e no fim da rampa e na lombada ela sobe. No plano, ela só passa de 1° em picos de 0,02 a 0,06 s.

Depois de balançar, a linha só volta a valer quando aparecer **limpa**: 1 sensor no preto, ou 2 vizinhos, e nenhum na ponta. Se ela sumir antes disso, o robô não confia no último erro: segue reto até 150 mm (o maior gap do Nível 2) e, se não achar a linha, volta e gira para os dois lados. No simulador, depois da gangorra a curva vem logo em seguida. Um reto de 300 mm ali saía da arena; quem acha a linha é o giro.

O **rumo de antes do balanço** (`rumo_pre_balanco`) é gravado quando a arfagem começa a mexer, não quando o balanço dispara: na crista da rampa o robô chega a torcer 10° antes de o giro em X passar de 25 °/s.

### Obstáculo

- O ultrassom da frente vê o obstáculo a 60 mm da face dele. Só no plano: na rampa, ele pode ver o chão.
- O robô contorna **pela esquerda**, com o obstáculo do lado direito, onde está o 2º ultrassom. O eixo passa a 150 mm da linha: 60 (meio do maior obstáculo da regra, 120 mm) + 77 (meio robô) + 13 de folga.
- Depois que o ultrassom do lado deixa de ver o obstáculo, o robô anda mais 120 mm antes de voltar. O ultrassom (46 mm à frente do eixo, feixe de ±15°) perde o obstáculo ~27 mm depois da quina, e o robô precisa de meia largura + 15 mm além dela: 77 + 15 + 46 − 27 = 111 → 120 mm.
- **A volta para a linha é confirmada pelos TCS (preto de verdade), não pelos TCRT.** No simulador, o marcador laranja de checkpoint fazia os TCRT acharem "linha": o bloco sobe no disco, a fileira fica longe do chão e escurece. Um TCS levantado continua lendo claro.

### Vermelho (chegada)

O TCS lê o **disco laranja de checkpoint como vermelho**. No simulador, em relação ao branco, o laranja dá r 0,66, g 0,23, b 0,11 e o vermelho dá r 0,42, g 0,12, b 0,08. Por isso a chegada só vale quando **os dois TCS** veem vermelho nos últimos 40 mm e 400 ms, porque o disco só cabe embaixo de um. Com um TCS só funcionando, vale o que funciona. Depois de ver o vermelho, o robô anda 18 mm (o eixo fica perto do meio da faixa) e para.

## 8. As regras da OBR que tocam este robô

Manual de Regras v1.1 (julho/2026), Resgate Nível 2, etapa regional/estadual. Páginas impressas no rodapé. O levantamento dos Robôs 1 a 4 está em [00-regras/CONFORMIDADE.md](../00-regras/CONFORMIDADE.md); as perguntas para a organização que estão lá valem também para este.

| Item | Rótulo | Base | Observação |
|---|---|---|---|
| Robô autônomo, iniciado pelo botão | PERMITIDO | p. 12 | nenhum controle remoto; o botão só inicia e para |
| Rádio do ESP32-S3 desligado | PERMITIDO, com prova | p. 12 | o código não inclui `WiFi.h`, `BluetoothSerial.h` nem `BLEDevice.h`. **Que prova o juiz aceita, o manual não diz: PRECISA CONFIRMAR** (pergunta 3 do CONFORMIDADE.md) |
| Um botão de iniciar + uma chave de energia de 2 polos (DPDT) que corta as duas baterias | PERMITIDO | p. 14 | "no máximo uma chave": é uma chave só, com uma alavanca |
| Alça | PERMITIDO (obrigatória, atendida) | p. 14 | alça em arco no tampo |
| Circuitos protegidos de contato | **AMBÍGUO** | p. 14 | a placa ilhada fica entre a base e o tampo, mas os lados ficam abertos, e os suportes das baterias, com os contatos de metal, ficam em cima. Se o juiz pedir, a saída barata é uma tampa impressa sobre as baterias e laterais finas |
| TCRT5000 (saída analógica) | **AMBÍGUO** | p. 13 | a regra proíbe sensor "especificamente projetado ou comercializado" para uma tarefa. O TCRT5000 é óptico genérico, mas o módulo é vendido como "seguidor de linha". Pergunta 2 do CONFORMIDADE.md |
| TCS34725, HC-SR04, MPU6050 | PERMITIDO | p. 13 | sensores de uso geral |
| Calibração automática no começo da rodada (o robô gira ~30° para cada lado em cima da linha) | PERMITIDO | p. 12, p. 59, p. 60 | o botão não passa nenhuma informação: o mesmo aperto que inicia faz o programa se calibrar sozinho. Avise o juiz que o giro no começo faz parte do programa |
| Procedimento de falha: apertar o botão (para) e apertar de novo (recomeça) | PERMITIDO, se declarado antes | p. 45, p. 59 | o recomeço mantém a calibração da linha da primeira vez |
| Lombada de "qualquer formato", até 1 cm | **ATENÇÃO** | p. 29 | no simulador passa 10 mm com flanco de até 45° e degrau reto de até 6 mm; **degrau reto de 10 mm não passa** (a rodinha da roda boba para; seção 9) |
| Marcador de checkpoint laranja de 2 a 5 mm | **ATENÇÃO** | p. 46 | o robô passa por cima e não confunde com a chegada no simulador. No robô de verdade, confira que o TCS separa laranja de vermelho com a luz do local |
| Tamanho | PERMITIDO (atendido) | p. 23, p. 35 | 153 x 184 x 98 mm, contra a passagem de ~230 x 240 mm |
| Linha a 115 mm da parede (100 mm na Nacional) | **ATENÇÃO** | p. 24 | com a roda boba, raio de giro de 109 mm: **atende o Regional (115), não o Nacional (100)**. Para o Nacional, a versão com patim ([versao-patim/](versao-patim/)) tem raio de 99 mm |
| Código igual ao de outra equipe | **PROIBIDO se ≥ 50 % parecido** | p. 8, p. 56, p. 63, p. 71 | este código é uma base para estudar. A equipe precisa entender cada parte, reescrever e conseguir explicar para a banca. Duas equipes com este mesmo robô e este mesmo código correm risco de desclassificação |

## 9. Limites conhecidos

- **Degrau reto de 10 mm (lombada de borda vertical):** a roda de 43 mm sobe um degrau vertical de altura até `h = r × (1 − 1/√(1 + μ²))`. Com μ = 1 (borracha em MDF, otimista), isso dá 21,5 × 0,293 = **6,3 mm**. Para 10 mm, precisaria de μ ≥ 1,58, que borracha comum em MDF não dá. No simulador: o degrau de 10 mm a 73° não passa, os de 5 e 6 mm passam. Com a roda boba, quem para primeiro é a rodinha de 25 mm: empurrada contra o degrau, ela precisaria de uma força 4,9 vezes o peso em cima dela. Se a arena de vocês tiver lombada assim, a saída é **roda de 60 a 70 mm** (a de 70 mm sobe ~10 mm com μ = 1). É opcional: mude `R_RODA` no gerador e refaça a conta da rampa. A velocidade sobe junto (0,42 → 0,68 m/s na máxima) e o torque cai na mesma proporção.
- **Roda boba com medidas estimadas:** altura, furos e desvio (offset) vêm de anúncios, e o desvio nenhum anúncio dá (foram usados 9 mm). Se o desvio for maior, a rodinha girando ocupa mais espaço e o bloco precisa recuar mais; se a altura for outra, o calço muda. Meça antes de imprimir a base (MONTAGEM, "Roda boba: meça antes de imprimir a base").
- **Roda boba dando ré:** quando o robô inverte o sentido, o garfo vira 180° e, nesse meio giro, a rodinha empurra a frente para o lado (o "carrinho de supermercado"). O robô pode sair alguns graus torto. O programa só dá ré quando não acha a linha depois de um gap ou de um balanço, e depois procura a linha girando. No robô de verdade, vale olhar esse momento.
- **Raio de giro de 109 mm:** não atende a linha a 100 mm da parede do Nacional (seção 8). Versão com patim para o Nacional.
- **Sem encoder:** a distância vem do comando dos motores (`MM_S_POR_UNIDADE`). Serve para distâncias curtas (gap, desvio, verde). Meça e ajuste no robô de verdade.
- **Sem resgate:** não tem garra nem lê a parede do triângulo. Os pinos que sobram e o caminho para crescer estão na seção 6.
