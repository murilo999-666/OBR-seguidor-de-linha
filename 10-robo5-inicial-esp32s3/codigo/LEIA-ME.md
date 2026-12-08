# Código do Robô 5 (base de estudo)

> **Regra da OBR (p. 8, 56, 63, 71):** o código tem que ser da equipe, e dois robôs com programas muito parecidos podem ser desclassificados. Este programa é uma **base para estudar**: rode, entenda cada aba, depois reescreva do jeito de vocês. A banca pode pedir para qualquer integrante explicar qualquer parte.

## Gravar

1. Arduino IDE 2 com o core **esp32 da Espressif, versão 3.x** (Gerenciador de Placas → "esp32").
2. Placa: **ESP32S3 Dev Module**. O resto pode ficar no padrão. Não precisa de PSRAM.
3. **Nenhuma biblioteca externa.** Os sensores são lidos direto pelos registradores (`Wire`).
4. Abra a pasta `robo5/` (versão com roda boba) ou `../versao-patim/codigo/robo5_patim/` (versão com patim): a IDE abre as 7 abas juntas. Ao ligar, a serial mostra `Robo 5` ou `Robo 5 (patim)`.
5. A DevKitC-1 tem 2 conectores USB. Use o marcado **UART** (ou COM): a serial do programa sai por ele. Se usar o outro (USB nativo), ligue **Ferramentas → USB CDC On Boot → Enabled**.
6. Monitor Serial em **115200**.

O rádio nunca é ligado: o código não inclui `WiFi.h` nem Bluetooth. A regra exige o rádio desligado (p. 12), então não acrescente essas bibliotecas.

## As abas

| Aba | O que faz |
|---|---|
| `robo5.ino` | pinos, ajustes, variáveis, `setup`, `loop`, `iniciar_rodada` e o `tick()` que roda a 500 Hz |
| `motores.ino` | TB6612 (PWM de 20 kHz), limitador de aceleração, compensação da bateria e odometria pelo comando |
| `linha.ino` | leitura dos 5 TCRT, calibração girando, posição da linha e o PD |
| `cor.ino` | os 2 TCS34725 (um em cada I2C), balanço de branco e classificação da cor |
| `imu.ino` | MPU6050: rumo (giro em Z), inclinação, arfagem relativa e os avisos de balanço |
| `ultrassom.ino` | os 2 HC-SR04 (o do lado só é lido durante o desvio) |
| `manobras.ino` | a estratégia: vermelho, obstáculo, verde, curva ou gap, seguir; e as manobras |

O porquê de cada manobra está no [DECISOES.md](../DECISOES.md), seção 7.

## O que acontece ao apertar INICIAR

1. Espera 400 ms (tempo de tirar a mão do robô).
2. **Giroscópio:** com o robô parado, mede o viés (não mexa no robô).
3. **Branco dos TCS:** os 2 sensores de cor têm que estar no branco, um de cada lado da linha. Ponha o robô na partida com a linha no meio da fileira.
4. **Linha (só na primeira vez):** gira ~30° para cada lado e guarda o branco e o preto de cada TCRT. Na serial: `Calibracao da linha ok: 300-2900 ...` (branco-preto de cada sensor, na ordem da esquerda para a direita). `RUIM` quer dizer que um sensor não viu diferença: confira altura e fios.
5. Segue a linha. Apertar o botão durante a rodada **para** o robô; apertar de novo recomeça (sem refazer a calibração da linha). Declare esse procedimento ao juiz antes da rodada (p. 45).

## Ajustes que precisam ser medidos no robô de verdade

Todos ficam no começo de `robo5.ino`. Os valores atuais saíram do simulador.

| Constante | Valor | Como medir |
|---|---|---|
| `INVERTE_ESQ`, `INVERTE_DIR` | `false` | rodas no ar, aperte INICIAR: as duas têm que girar para a frente. A que girar ao contrário vira `true` (ou inverta os 2 fios do motor) |
| `MM_S_POR_UNIDADE` | 330 | faça o robô andar reto 2 s com comando 0,4 e meça a distância: `MM_S_POR_UNIDADE = distância_mm / 2 / 0,4`. Errado, o gap, o desvio e o verde erram as distâncias |
| `V_REF` | 11,1 V | tensão em que vocês ajustaram as velocidades. Se não montar o divisor da bateria, deixe 11,1 |
| `VEL_BASE`, `KP`, `KD` | 0,40 · 0,60 · 0,030 | comece devagar (`VEL_BASE` 0,30). Oscila na reta: baixe `KP` ou suba `KD`. Sai na curva: suba `KP` |
| `VEL_GIRO` | 0,38 | o giro parado tem que ser firme, sem patinar e sem passar do ângulo |
| `GIRO_BALANCO` | 25 °/s | ligue `DEPURAR_IMU`, passe o robô na mão por uma lombada e veja quanto o `gx` chega: o limite tem que ficar acima do que aparece no plano e abaixo do que aparece na lombada |
| `ARFAGEM_LIM` | 2,5° | arfagem que conta como "inclinado" (linha sumida não vira curva nem gap) |
| `ARFAGEM_LINHA` | 1,2° | arfagem que congela o último erro bom da linha. No simulador, no plano ela só passa de 1° em picos curtos. Se o robô de vocês trepidar mais (roda torta, chão irregular), suba um pouco |
| `RAMPA_GRAUS` | 9° | inclinação que liga o modo rampa (subida mais forte, descida mais lenta) |
| `DIST_OBSTACULO_MM` | 60 | distância da face do ultrassom em que o robô começa a desviar |
| `DESVIO_LADO_MM` | 150 | quanto o eixo se afasta da linha no desvio (60 do meio obstáculo + 77 do meio robô + 13) |
| `JANELA_VERDE_MM` | 45 | verde visto nos últimos 45 mm conta para o próximo cruzamento |
| `CHEGADA_AVANCO_MM` | 18 | quanto o robô anda depois de ver o vermelho |
| `D_TCRT_EIXO`, `D_TCS_EIXO` (em `manobras.ino`) | 37,5 · 20,7 | distância dos sensores ao eixo, do CAD (a primeira linha do gerador mostra). O programa da versão com patim é outro sketch, já com 62 · 45: `versao-patim/codigo/robo5_patim` (só essas 2 linhas mudam; uma mudança num programa precisa ser copiada para o outro). Se mudar o chassi ou as medidas da roda boba, mude aqui |

**Cores:** os limites ficam em `classificar()`, na aba `cor.ino`. Ligue `DEPURAR_COR` e passe o sensor em cima do verde, do vermelho, do preto e do branco da arena de vocês: a serial mostra cada mudança de cor com os números. **Confira com o marcador de checkpoint laranja:** no simulador ele vira "vermelho" no TCS, e é por isso que a chegada exige os dois sensores juntos.

## Mensagens da serial

| Mensagem | Quer dizer |
|---|---|
| `Robo 5 \| MPU6050 ok \| TCS esq ok \| TCS dir ok \| bateria 11.80 V` | o que respondeu ao ligar. `FALTA` = confira os fios daquele sensor |
| `SEGUINDO` | começou a rodada |
| `CRUZAMENTO: verde ESQ` / `DIR` / `ESQ DIR` | decidiu no verde |
| `CURVA...` | linha sumiu numa curva (o rumo tinha mudado) |
| `GAP? reto pelo giroscopio` | linha sumiu numa reta |
| `Linha sumiu logo depois de balancar...` | linha sumiu logo depois de lombada, rampa ou gangorra |
| `OBSTACULO...` | começou o desvio |
| `VERMELHO: chegada` | parou na chegada |
| `PARADO pelo botao` | o capitão apertou o botão |

## Testar no simulador

O simulador (`07-simulador`) compila esta pasta como ela está, roda o programa de verdade e mostra a serial:

```
python testes/testar_robo5.py                         (verdes, meia-volta e a pista do Nível 2)
python testes/testar_robo5.py r5_n2_sem_sala 300 --semente 5
python testes/testar_robo5.py --lombadas              (os 7 formatos de lombada)
python testes/testar_robo5.py r5_verdes 90 --serial   (serial inteira)
```

A semente muda o ruído dos sensores e as diferenças entre os motores. Uma mudança só está boa quando passa em várias sementes. Resultados no [RELATORIO.md](../RELATORIO.md).
