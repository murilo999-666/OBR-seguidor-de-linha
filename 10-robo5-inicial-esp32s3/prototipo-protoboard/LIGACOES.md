# Ligações do protótipo em protoboard

Gerado por `gerar_esquema_protoboard.py` junto com o desenho [esquema_protoboard.svg](esquema_protoboard.svg): mude a lista lá e rode de novo. Os pinos são os mesmos da placa ilhada ([eletrica/PINOS.md](../eletrica/PINOS.md)): o programa não muda.

**Como ler:** `A-j9` = protoboard A (a da frente), linha j, coluna 9. As colunas vão de 1 a 30 da esquerda para a direita, com o robô de frente para longe de você. As linhas a-e ficam na metade da frente de cada protoboard (a = a mais perto da frente) e f-j na de trás. **Vale a posição do desenho**: se a sua protoboard tiver as letras em outra ordem, conte os furos. Trilhas: em cada borda comprida, a de fora é a + (linha vermelha) e a de dentro a − (linha azul); se na sua for ao contrário, vale a cor da linha.

| Trilha | O que tem |
|---|---|
| A, frente | + = 3,3 V, − = GND: TCRT e TCS |
| A, trás | + = 3,3 V, − = GND |
| B, frente | **+ = 5 V**, − = GND: ultrassons e pino 5V do ESP32 |
| B, trás | + = 3,3 V, − = GND: MPU6050, TB6612, botão |

A trilha de 5 V (B, frente) fica ao lado da de 3,3 V (A, trás). **Cole uma fita com "5 V" nela.** Sensor de 3,3 V ligado no 5 V queima a entrada do ESP32.

## Módulos

| Módulo | Onde | Pinos |
|---|---|---|
| ESP32-S3-DevKitC-1 | A, colunas 9 a 30, antena na coluna 9 e USB para a direita | J3 na linha **b** (o pino n na coluna 8 + n), J1 na linha **i**. Sobram a linha a na frente e a j atrás |
| MPU6050 (GY-521) | B, colunas 1 a 8 | barra na linha **f**, a placa deitada para a FRENTE; seta Y para a frente e X para a direita. Pinos: VCC 1, GND 2, SCL 3, SDA 4, XDA 5, XCL 6, AD0 7, INT 8 |
| TB6612FNG | B, colunas 23 a 30 | controle na linha **c** (PWMA 23, AIN2 24, AIN1 25, STBY 26, BIN1 27, BIN2 28, PWMB 29, GND 30); potência na linha **h** (VM 23, VCC 24, GND 25, AO1 26, AO2 27, BO2 28, BO1 29, GND 30) |

**CONFERIR antes de espetar:** a ordem dos pinos impressa no seu ESP32-S3, no MPU6050 e na TB6612. Esta tabela segue a DevKitC-1 da Espressif e as placas mais vendidas (GY-521 e a TB6612 da SparkFun). Se a sua for diferente, mantenha o GPIO e mude o furo.

## Resistores

| | Valor | Entre | Para quê |
|---|---|---|---|
| R1 | 1 kΩ | `B-b10` e `B-b14` | ECHO da frente: em série |
| R2 | 2,2 kΩ | `B-c14` e B: trilha - da frente (perto da coluna 14) | ECHO da frente: para o GND (divisor 5 V -> 3,4 V) |
| R3 | 1 kΩ | `B-b16` e `B-b20` | ECHO do lado: em série |
| R4 | 2,2 kΩ | `B-c20` e B: trilha - da frente (perto da coluna 20) | ECHO do lado: para o GND |
| R5 | 47 kΩ | `B-j23` e `B-j19` | bateria 3S: do VM para o meio (opcional) |
| R6 | 10 kΩ | `B-h19` e B: trilha - de trás (perto da coluna 19) | bateria 3S: do meio para o GND (opcional) |

## Ligações, na ordem de montagem

Monte uma etapa, faça a conferência dela e só depois passe para a próxima. **Fio só se mexe com a chave desligada e o USB fora.**

### Etapa 1: Alimentação e GND (sem nenhum módulo espetado)

| # | De | Para | Fio | Cor | Observação |
|---|---|---|---|---|---|
| 1 | Bateria 2S (eletrônica) + | Chave DPDT (polo 2, entrada) | fio (fora da protoboard) | marrom | fio do suporte, soldado |
| 2 | Chave DPDT (polo 2, saída) | Regulador 5 V IN+ | fio (fora da protoboard) | marrom | AJUSTE O REGULADOR EM 5,0 V ANTES (tutorial, passo 2) |
| 3 | Bateria 2S (eletrônica) - | Regulador 5 V IN- | fio (fora da protoboard) | preto |  |
| 4 | Regulador 5 V OUT+ | B: trilha + da frente (perto da coluna 3) | fio soldado | laranja | fio soldado no regulador com ponta macho |
| 5 | Regulador 5 V OUT- | B: trilha - da frente (perto da coluna 2) | fio soldado | preto |  |
| 6 | B: trilha - da frente (perto da coluna 8) | A: trilha - de trás (perto da coluna 8) | jumper M-M | preto | liga o GND das 2 protoboards |
| 7 | A: trilha - de trás (perto da coluna 2) | A: trilha - da frente (perto da coluna 2) | jumper M-M | preto | pela ponta esquerda da A (colunas 1 a 8 vazias) |
| 8 | A: trilha - de trás (perto da coluna 10) | B: trilha - de trás (perto da coluna 10) | jumper M-M | preto | fio de 10 cm deitado em cima da B |

**Conferência:** Ligue a chave: entre B-frente+ e B-frente- o multímetro marca 5,0 V (4,9 a 5,1). Desligue antes de seguir.

### Etapa 2: ESP32-S3 e trilhas de 3,3 V

| # | De | Para | Fio | Cor | Observação |
|---|---|---|---|---|---|
| 9 | `A-j9` | A: trilha + de trás (perto da coluna 9) | jumper M-M | vermelho | pino 3V3 do ESP32 (J1-1) |
| 10 | A: trilha + de trás (perto da coluna 4) | A: trilha + da frente (perto da coluna 4) | jumper M-M | vermelho | pela ponta esquerda da A |
| 11 | A: trilha + de trás (perto da coluna 8) | B: trilha + de trás (perto da coluna 9) | jumper M-M | vermelho | fio de 10 cm deitado em cima da B (coluna 9 está livre) |
| 12 | `A-j30` | A: trilha - de trás (perto da coluna 29) | jumper M-M | preto | pino GND do ESP32 (J1-22) |
| 13 | `A-a9` | A: trilha - da frente (perto da coluna 9) | jumper M-M | preto | pino GND do ESP32 (J3-1) |
| 14 | `A-j29` | B: trilha + da frente (perto da coluna 28) | jumper M-M | laranja | pino 5V do ESP32 (J1-21): é por aqui que o regulador alimenta o ESP32 |

**Conferência:** Sem o USB, ligue a chave: o LED vermelho do ESP32 acende; A-tras+, A-frente+ e B-tras+ marcam 3,3 V e B-frente+ marca 5,0 V. Desligue a chave, ligue o USB e grave o programa (codigo/LEIA-ME.md). USB e chave ligados ao mesmo tempo: nunca.

### Etapa 3: MPU6050 e os 2 TCS34725 (I2C)

| # | De | Para | Fio | Cor | Observação |
|---|---|---|---|---|---|
| 15 | `B-j1` | B: trilha + de trás (perto da coluna 1) | jumper M-M | vermelho | VCC do MPU6050 no 3,3 V |
| 16 | `B-j2` | B: trilha - de trás (perto da coluna 2) | jumper M-M | preto | GND do MPU6050 |
| 17 | `A-j17` | `B-h3` | jumper M-M | azul | GPIO16 (SCL do I2C0) -> SCL do MPU |
| 18 | `A-j16` | `B-h4` | jumper M-M | azul | GPIO15 (SDA do I2C0) -> SDA do MPU |
| 19 | TCS esquerdo VIN | A: trilha + da frente (perto da coluna 11) | jumper M-F | vermelho |  |
| 20 | TCS esquerdo GND | A: trilha - da frente (perto da coluna 11) | jumper M-F | preto |  |
| 21 | TCS esquerdo SCL | `B-i3` | jumper M-F | azul | mesma coluna do SCL do MPU (o TCS esq. divide o I2C0 com ele) |
| 22 | TCS esquerdo SDA | `B-i4` | jumper M-F | azul | mesma coluna do SDA do MPU |
| 23 | TCS direito VIN | A: trilha + da frente (perto da coluna 27) | jumper M-F | vermelho |  |
| 24 | TCS direito GND | A: trilha - da frente (perto da coluna 27) | jumper M-F | preto |  |
| 25 | TCS direito SDA | `A-j18` | jumper M-F | azul-claro | GPIO17 (SDA do I2C1) |
| 26 | TCS direito SCL | `A-j19` | jumper M-F | azul-claro | GPIO18 (SCL do I2C1) |

**Conferência:** Chave desligada, só o USB. A serial (115200) mostra `Robo 5 | MPU6050 ok | TCS esq ok | TCS dir ok`. Na linha que se repete, `incl` fica positiva quando você levanta a frente do robô e `rumo` muda quando você gira o robô na mão. Se `incl` ficar negativa, o MPU está virado.

### Etapa 4: 5 sensores de linha TCRT5000

| # | De | Para | Fio | Cor | Observação |
|---|---|---|---|---|---|
| 27 | TCRT 1 VCC | A: trilha + da frente (perto da coluna 13) | jumper M-F | vermelho | no 3,3 V, NUNCA no 5 V (a saída passaria de 3,3 V e queima a entrada do ESP32) |
| 28 | TCRT 1 GND | A: trilha - da frente (perto da coluna 13) | jumper M-F | preto |  |
| 29 | TCRT 1 AO | `A-a12` | jumper M-F | verde | GPIO1 (ponta esquerda) |
| 30 | TCRT 2 VCC | A: trilha + da frente (perto da coluna 14) | jumper M-F | vermelho |  |
| 31 | TCRT 2 GND | A: trilha - da frente (perto da coluna 14) | jumper M-F | preto |  |
| 32 | TCRT 2 AO | `A-a13` | jumper M-F | verde | GPIO2 |
| 33 | TCRT 3 VCC | A: trilha + da frente (perto da coluna 15) | jumper M-F | vermelho |  |
| 34 | TCRT 3 GND | A: trilha - da frente (perto da coluna 15) | jumper M-F | preto |  |
| 35 | TCRT 3 AO | `A-j12` | jumper M-F | verde | GPIO4 (centro) |
| 36 | TCRT 4 VCC | A: trilha + da frente (perto da coluna 16) | jumper M-F | vermelho |  |
| 37 | TCRT 4 GND | A: trilha - da frente (perto da coluna 16) | jumper M-F | preto |  |
| 38 | TCRT 4 AO | `A-j13` | jumper M-F | verde | GPIO5 |
| 39 | TCRT 5 VCC | A: trilha + da frente (perto da coluna 17) | jumper M-F | vermelho |  |
| 40 | TCRT 5 GND | A: trilha - da frente (perto da coluna 17) | jumper M-F | preto |  |
| 41 | TCRT 5 AO | `A-j14` | jumper M-F | verde | GPIO6 (ponta direita) |

**Conferência:** Só o USB. Robô em cima de papel branco: `pretos 0`. Passe uma fita isolante preta embaixo de um TCRT por vez: `pretos` vira 1 e o `erro` vai de negativo (esquerda) a positivo (direita). Os limites ainda são os de fábrica; a calibração de verdade é no primeiro teste.

### Etapa 5: 2 ultrassons HC-SR04 e os divisores do ECHO

| # | De | Para | Fio | Cor | Observação |
|---|---|---|---|---|---|
| | resistores R1, R2, R3, R4 | ver tabela acima | | | espete primeiro |
| 42 | HC-SR04 frente VCC | B: trilha + da frente (perto da coluna 11) | jumper M-F | laranja | ultrassom no 5 V |
| 43 | HC-SR04 frente GND | B: trilha - da frente (perto da coluna 11) | jumper M-F | preto |  |
| 44 | HC-SR04 frente ECHO | `B-a10` | jumper M-F | verde-limão | sai com 5 V: passa pelo divisor R1/R2 antes do ESP32 |
| 45 | HC-SR04 frente TRIG | `A-a17` | jumper M-F | verde-limão | GPIO39 |
| 46 | `B-a14` | `A-a16` | jumper M-M | verde-limão | meio do divisor (3,4 V) -> GPIO40 |
| 47 | HC-SR04 lado direito VCC | B: trilha + da frente (perto da coluna 22) | jumper M-F | laranja |  |
| 48 | HC-SR04 lado direito GND | B: trilha - da frente (perto da coluna 22) | jumper M-F | preto |  |
| 49 | HC-SR04 lado direito ECHO | `B-a16` | jumper M-F | verde-limão | divisor R3/R4 |
| 50 | HC-SR04 lado direito TRIG | `A-a15` | jumper M-F | verde-limão | GPIO41 |
| 51 | `B-a20` | `A-a14` | jumper M-M | verde-limão | meio do divisor (3,4 V) -> GPIO42 |

**Conferência:** Antes de ligar, com o multímetro em ohms: de B-a10 e de B-a16 até a trilha - da frente de B, ~3,2 kΩ (1k + 2k2); de B-a14 e de B-a20, ~2,2 kΩ. Depois, só o USB: `frente` e `lado` mudam quando você põe a mão na frente de cada ultrassom.

### Etapa 6: Botão INICIAR

| # | De | Para | Fio | Cor | Observação |
|---|---|---|---|---|---|
| 52 | Botão INICIAR terminal 1 | `A-j24` | fio soldado | verde-água | GPIO10 |
| 53 | Botão INICIAR terminal 2 | B: trilha - de trás (perto da coluna 14) | fio soldado | preto |  |

**Conferência:** Só o USB: aperte o botão e a linha da serial muda de `[espera]` para `[segue]` (sem motores, a calibração dá RUIM: normal). Aperte de novo: `PARADO pelo botao`.

### Etapa 7: Ponte H, motores, bateria 3S e divisor da bateria

| # | De | Para | Fio | Cor | Observação |
|---|---|---|---|---|---|
| | resistores R5, R6 | ver tabela acima | | | espete primeiro |
| 54 | `A-j25` | `B-a23` | jumper M-M | amarelo | GPIO11 -> PWMA (velocidade do motor esquerdo) |
| 55 | `A-j27` | `B-a24` | jumper M-M | amarelo | GPIO13 -> AIN2 |
| 56 | `A-j26` | `B-a25` | jumper M-M | amarelo | GPIO12 -> AIN1 |
| 57 | `B-a26` | A: trilha + de trás (perto da coluna 26) | jumper M-M | vermelho | STBY no 3,3 V (ponte sempre ligada) |
| 58 | `A-a26` | `B-a27` | jumper M-M | amarelo | GPIO21 -> BIN1 |
| 59 | `A-a25` | `B-a28` | jumper M-M | amarelo | GPIO47 -> BIN2 |
| 60 | `A-j28` | `B-a29` | jumper M-M | amarelo | GPIO14 -> PWMB (velocidade do motor direito) |
| 61 | `B-a30` | B: trilha - da frente (perto da coluna 29) | jumper M-M | preto | GND da fileira de controle |
| 62 | `B-j24` | B: trilha + de trás (perto da coluna 23) | jumper M-M | vermelho | VCC da TB6612 no 3,3 V (com 5 V ela não entende o 3,3 V do ESP32) |
| 63 | `B-j25` | B: trilha - de trás (perto da coluna 25) | jumper M-M | preto | GND da TB6612 no GND comum |
| 64 | Bateria 3S (motores) + | Chave DPDT (polo 1, entrada) | fio (fora da protoboard) | roxo | fio do suporte, soldado |
| 65 | Chave DPDT (polo 1, saída) | `B-i23` | fio soldado | roxo | VM da TB6612 (9 a 12,6 V): NADA além do VM e do R5 nesta coluna |
| 66 | Bateria 3S (motores) - | `B-j30` | fio soldado | preto | direto na coluna do GND da TB6612: a corrente dos motores não passa pela trilha |
| 67 | Motor esquerdo fio 1 | `B-i26` | fio soldado | cinza | AO1 |
| 68 | Motor esquerdo fio 2 | `B-i27` | fio soldado | cinza | AO2 |
| 69 | Motor direito fio 1 | `B-i28` | fio soldado | cinza | BO2 |
| 70 | Motor direito fio 2 | `B-i29` | fio soldado | cinza | BO1 |
| 71 | `B-g19` | `A-j15` | jumper M-M | rosa | OPCIONAL: meio do divisor R5/R6 -> GPIO7 (o código lê a bateria; sem ele assume 11,1 V) |

**Conferência:** Tire o USB e deixe as rodas no ar. Ligue a chave e aperte INICIAR: as 2 rodas giram para a frente. Roda ao contrário: inverta os 2 fios daquele motor. Não deixe motor travado mais de 2 s (a corrente passa pelos contatos da protoboard).

## Quantos fios

- **26 jumpers macho-macho** (a maioria de 10 cm; os da mesma protoboard podem ser de 5 cm).
- **31 jumpers macho-fêmea de 20 cm** (sensores: 15 dos TCRT, 8 dos TCS e 8 dos ultrassons). Se não chegar, emende com um M-M.
- **10 fios com ponta macho** soldada (regulador, bateria 3S, chave, motores e botão), mais os fios entre bateria, chave e regulador.
- 6 resistores: 2 de 1 kΩ, 2 de 2,2 kΩ, 1 de 47 kΩ e 1 de 10 kΩ (os 2 últimos são opcionais).
