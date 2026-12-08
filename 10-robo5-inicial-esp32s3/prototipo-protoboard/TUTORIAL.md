# Robô 5: protótipo com protoboard

É o mesmo Robô 5, só que a eletrônica vai em **2 protoboards de 400 furos** num andar impresso **em cima das baterias**, no lugar da placa ilhada. Serve para testar sensores, motores e o programa antes de soldar qualquer coisa. Os pinos são os mesmos da placa ilhada ([eletrica/PINOS.md](../eletrica/PINOS.md)), então **o programa é o mesmo**: o que funcionar aqui funciona depois na placa ilhada.

> **Só para treino.** A regra pede que os circuitos fiquem protegidos contra toque e contato (p. 14): protoboard aberta em cima do robô não passa na vistoria. Na competição, use a placa ilhada ([MONTAGEM.md](../MONTAGEM.md), passo 5).

> Nada foi impresso nem montado. Os números saíram do CAD. As medidas marcadas **CONFERIR** dependem das peças de vocês.

![Protótipo montado](imagens/robo5_protoboard_iso.png)

| De cima | De lado |
|---|---|
| ![De cima](imagens/robo5_protoboard_cima.png) | ![De lado](imagens/robo5_protoboard_lado.png) |

## O que muda em relação ao robô final

| | Robô final (placa ilhada) | Protótipo |
|---|---|---|
| Eletrônica | placa ilhada entre a base e o tampo, soldada | 2 protoboards de 400 furos num andar em cima das baterias, só com jumpers |
| Peças impressas a mais | — | **R5-11** andar das protoboards (15 g) e **R5-12** pilar, 3 iguais (1,2 g cada) |
| Alça (R5-07) | presa no tampo com 2 M3 x 10 | não vai: os 2 parafusos dela prendem os pilares de trás do andar |
| Regulador 5 V | na placa ilhada | no tampo, atrás das baterias, embaixo do andar (fita dupla-face) |
| Tamanho | 153 x 184 x 98 mm | 153 x 184 x 104,5 mm |
| Massa (CAD, sem os fios) | ~583 g | ~630 g; com os jumpers, uns 650 g |
| Centro de massa | 31 mm à frente do eixo, 49 mm de altura | 33 mm à frente do eixo, 55 mm de altura |
| Rampa de 26° | sobram 7,1 mm para não empinar | sobram 6,7 mm; a frente só levanta com aceleração acima de 1,08 m/s² e o código limita a ~0,5 |
| Raio de giro | 109 mm | 109 mm (o andar foi cortado no círculo de 99 mm: não aumenta) |

**Versão com patim:** as mesmas peças R5-11 e R5-12 servem (conferido no CAD com `--patim --protoboard`: sem interferência, raio de giro de 99 mm, rampa com 5,7 mm de sobra). Só que no patim a frente levanta na rampa com 0,88 m/s², e o código limita a ~0,5: ainda abaixo, mas com menos folga. Suba a rampa devagar.

## 1. O que separar

A lista completa, com o que é obrigatório e o que é opcional, está na [LISTA_DE_MATERIAIS_COMPLETA.md](../LISTA_DE_MATERIAIS_COMPLETA.md) (parte "Protótipo"). Resumo do que o protótipo pede **além** das peças do robô:

- **2 protoboards de 400 furos** (82,5 x 54,5 mm: CONFERIR a de vocês, ver passo 2).
- **26 jumpers macho-macho** (10 cm; os curtos podem ser de 5 cm) e **31 jumpers macho-fêmea de 20 cm** (sensores).
- 6 resistores: 2 de 1 kΩ, 2 de 2,2 kΩ, 1 de 47 kΩ e 1 de 10 kΩ (os 2 últimos são opcionais). São os mesmos da placa ilhada.
- **Multímetro** (obrigatório: o regulador sai de fábrica com qualquer tensão).
- Ferro de solda, barra de pinos macho e termorretrátil, para pôr ponta macho nos fios do regulador, da 3S, da chave, dos motores e do botão (10 fios).
- 3 parafusos M3 x 8 de cabeça panela (andar nos pilares). Os 2 de baixo dos pilares de trás são os M3 x 10 da alça.
- Fita crepe e caneta, para etiquetar as trilhas.

**Não precisa** para o protótipo: placa ilhada, barras de pinos fêmea, bornes, os 4 parafusos da placa ilhada e a alça.

## 2. Imprimir

| Peça | Qtd | Massa | Paredes / preenchimento | Como deitar na mesa |
|---|---|---|---|---|
| [R5-11 Andar das protoboards](3d/imprimir/R5-11_andar_das_protoboards.stl) | 1 | 15,0 g | 2 / 15 % | face de baixo na mesa, sem suporte |
| [R5-12 Pilar do andar](3d/imprimir/R5-12_pilar_do_andar_x3.stl) | 3 (o arquivo já tem os 3) | 1,2 g cada | 2 / 15 % | em pé |

Total: ~19 g de PLA. As outras peças são as do robô: [3d/imprimir/](../3d/imprimir/) (roda boba) ou [versao-patim/3d/imprimir/](../versao-patim/3d/imprimir/) (patim). A alça pode ficar para depois.

**Antes de imprimir o andar, meça a protoboard de vocês.** Cada bolso tem 83,7 x 55,7 mm (a protoboard de 82,5 x 54,5 mm mais 0,6 mm de folga de cada lado), com uma borda de 3 mm de altura. Se a de vocês for maior, mude `PB` no começo de [3d/gerar_robo5.py](../3d/gerar_robo5.py) e rode `python 3d/gerar_robo5.py --protoboard` na pasta do Robô 5: ele refaz o andar e grava tudo nesta pasta.

## 3. Montar o robô até o tampo

Siga o [MONTAGEM.md](../MONTAGEM.md) (ou o do patim) com duas diferenças:

1. **Pule o passo 5** (placa ilhada) **e o passo 8** (alça).
2. **Os fios dos sensores ficam compridos e soltos.** Ponha os jumpers macho-fêmea de 20 cm direto nos pinos dos 5 TCRT, dos 2 TCS e dos 2 ultrassons antes de fechar o tampo. Os fios de baixo saem pela lateral, entre a base e o tampo (os lados são abertos entre as colunas), e sobem até o andar. Os da chave, do botão e das baterias passam pelas janelas do tampo, como no robô final.

**Regulador (antes de prender):** solde os fios de entrada e de saída, ligue a bateria 2S na entrada e gire o trimpot até o multímetro marcar **5,0 V** na saída. Um regulador novo pode sair de fábrica com 12 V ou mais e queimar o ESP32 na hora. Depois prenda o regulador com fita dupla-face no tampo, atrás das baterias, no lugar que aparece na imagem de lado (ele fica embaixo do andar, e o trimpot não dá para alcançar com o andar montado).

## 4. Andar das protoboards

![Passo 7](imagens/montagem/robo5_protoboard_passo_07.png)

1. **Pilares de trás:** nos 2 furos da alça, no tampo, presos por baixo com os 2 parafusos M3 x 10 da alça.
2. **Pilar da frente:** fica em pé no tampo, entre os 2 parafusos do ultrassom da frente. Embaixo ele só apoia (não tem furo no tampo ali).
3. **Andar** em cima dos 3 pilares, preso por cima com 3 parafusos M3 x 8. Os furos dos pilares têm 2,5 mm: o parafuso abre a rosca. Encostou e firmou, parou.
4. **Protoboards nos bolsos:** a **A** no da frente e a **B** no de trás, as duas com as colunas numeradas da esquerda para a direita. Não precisa tirar o adesivo de baixo; se ficar folgada, use o adesivo.
5. **Etiquete as trilhas** com fita crepe, como na tabela do [LIGACOES.md](LIGACOES.md). A mais importante: **"5 V" na trilha + da frente da B**, que fica ao lado da trilha de 3,3 V da A. TCRT ligado no 5 V queima a entrada do ESP32.

Os entalhes nas bordas do andar (2 em cada lado e 2 na frente) são para os fios dos sensores descerem rentes, sem levantar a protoboard.

## 5. Ligações, em 7 etapas

O desenho completo é o [esquema_protoboard.svg](esquema_protoboard.svg), e a lista furo por furo, na ordem, é o [LIGACOES.md](LIGACOES.md). Cada etapa tem o seu desenho em [etapas/](etapas/): o que entra nela aparece colorido e numerado, e o que já foi ligado aparece em cinza. O número na ponta do fio é a linha da tabela.

**Como ler um furo:** `A-j9` = protoboard A (a da frente), linha j, coluna 9. Colunas de 1 a 30 da esquerda para a direita, com o robô de frente para longe de você. Linhas a-e na metade da frente de cada protoboard (a = a mais perto da frente), f-j na de trás. **Vale a posição do desenho:** se a protoboard de vocês tiver as letras em outra ordem, contem os furos.

**Regras que valem em todas as etapas:**

- **Fio só se mexe com a chave desligada e o USB fora.**
- **USB e chave ligados ao mesmo tempo: nunca.** O USB e o regulador ligariam duas fontes de 5 V juntas no pino 5V do ESP32. Para gravar e ver a serial, chave desligada.
- Vermelho = 3,3 V, laranja = 5 V, preto = GND. As outras cores tanto faz, mas essas três não troquem.
- Monte uma etapa, faça a conferência dela e só depois passe para a próxima. Quando algo não funcionar, o erro está na última etapa.

### Etapa 1: alimentação e GND (sem nenhum módulo)

![Etapa 1](etapas/etapa_1.svg)

Bateria 2S → chave (polo 2) → regulador → trilha de 5 V da B. Depois os 3 jumpers de GND, que ligam as trilhas − das duas protoboards.

**Conferência:** ligue a chave. Entre a trilha + e a − da frente da B, o multímetro marca **5,0 V** (4,9 a 5,1). Desligue.

### Etapa 2: ESP32-S3

![Etapa 2](etapas/etapa_2.svg)

A DevKitC-1 é larga: numa protoboard ela só deixa **uma** linha livre de cada lado. Espete com o J3 na linha **b** e o J1 na linha **i** da A, antena na coluna 9 (esquerda) e **USB para a direita**, para fora do robô. Aperte por igual, nas duas pontas. Os jumpers levam o 3V3 e o GND do ESP32 para as trilhas, e o 5V do ESP32 para a trilha de 5 V (é por ali que o regulador alimenta a placa).

**Conferência:** sem o USB, ligue a chave: o LED vermelho do ESP32 acende; as trilhas + da A (frente e trás) e a + de trás da B marcam **3,3 V**, e a + da frente da B marca **5,0 V**. Desligue a chave, ligue o USB no conector **UART** e grave o programa ([codigo/LEIA-ME.md](../codigo/LEIA-ME.md)).

### Etapa 3: MPU6050 e os 2 TCS34725

![Etapa 3](etapas/etapa_3.svg)

- O **MPU6050** costuma vir com a barra de pinos solta: **solde com os pinos para baixo** (os componentes ficam para cima). Na protoboard ele vai na B, colunas 1 a 8, barra na linha f e a placa deitada para a frente. **Confira as setas impressas: Y para a frente do robô e X para a direita.** O código conta com essa posição. (Na imagem do CAD, os pinos do MPU aparecem para cima: é só o desenho.)
- O **TCS esquerdo** divide o I2C com o MPU: o SDA e o SCL dele entram nas mesmas colunas do SDA e do SCL do MPU.
- O **TCS direito** tem o I2C só dele (GPIO 17 e 18). Os 2 TCS ficam no 3,3 V (pino VIN).

**Conferência:** chave desligada, só o USB. Abra o Monitor Serial em 115200 e aperte o botão RST do ESP32. Tem que aparecer:

```
Robo 5 | MPU6050 ok | TCS esq ok | TCS dir ok | bateria ... V
```

Onde aparecer `FALTA`, confira os fios daquele sensor (SDA e SCL trocados é o erro mais comum). Na linha que se repete a cada 0,2 s, `incl` tem que ficar **positiva** quando você levanta a frente do robô, e `rumo` muda quando você gira o robô na mão. Se `incl` ficar negativa, o MPU está virado.

### Etapa 4: os 5 TCRT5000

![Etapa 4](etapas/etapa_4.svg)

VCC e GND dos 5 nas trilhas da frente da A (3,3 V, **nunca no 5 V**). As saídas AO 1 e 2 entram na linha a (frente do ESP32) e as AO 3, 4 e 5 na linha j (atrás dele). O TCRT 1 é o da ponta esquerda.

**Conferência:** só o USB. Com o robô em cima de papel branco, a serial mostra `pretos 0`. Passe uma fita isolante preta embaixo de um TCRT por vez: `pretos` vira 1 e o `erro` vai de negativo (esquerda) a positivo (direita). Os limites ainda são os de fábrica; a calibração de verdade é no primeiro teste.

### Etapa 5: os 2 ultrassons e os divisores

![Etapa 5](etapas/etapa_5.svg)

O ECHO do HC-SR04 sai com 5 V, e o ESP32 aguenta 3,6 V. Por isso cada ECHO passa por um divisor (1 kΩ em série e 2,2 kΩ para o GND, que dá 3,4 V) antes de chegar no ESP32. Espete os 4 resistores primeiro, depois os fios. Os 2 ultrassons ficam no 5 V (trilha da frente da B).

**Conferência:** antes de ligar, com o multímetro em ohms: de `B-a10` e de `B-a16` até a trilha − da frente da B, ~3,2 kΩ; de `B-a14` e de `B-a20`, ~2,2 kΩ. Depois, só o USB: `frente` e `lado` mudam na serial quando você põe a mão na frente de cada ultrassom.

### Etapa 6: botão INICIAR

![Etapa 6](etapas/etapa_6.svg)

Um terminal no GPIO 10, o outro no GND. O código liga o resistor interno.

**Conferência:** só o USB. Aperte o botão: a linha da serial muda de `[espera]` para `[segue]` (sem motores, a calibração dá RUIM: normal). Aperte de novo: `PARADO pelo botao`.

### Etapa 7: ponte H, motores e bateria 3S

![Etapa 7](etapas/etapa_7.svg)

- **TB6612** na B, colunas 23 a 30: a fileira de controle (PWMA ... GND) na linha c, virada para a frente, e a de potência (VM ... GND) na linha h, virada para trás. **CONFERIR os nomes impressos na sua placa** antes de espetar.
- **VCC e STBY no 3,3 V.** Com 5 V no VCC, a TB6612 não entende o 3,3 V do ESP32.
- **Bateria 3S:** o + passa pelo polo 1 da chave e entra no VM (`B-i23`). Nessa coluna não pode entrar mais nada além do VM e do resistor de 47 kΩ. O − vai direto na coluna do GND da TB6612 (`B-j30`), para a corrente dos motores não passar pela trilha.
- **Motores:** esquerdo nos furos do AO1 e do AO2, direito nos do BO2 e do BO1.
- **Divisor da bateria (opcional):** 47 kΩ e 10 kΩ, com o meio no GPIO 7. Sem ele o código assume 11,1 V.

**Conferência:** tire o USB e deixe o robô de rodas para cima. Ligue a chave e aperte INICIAR: as 2 rodas giram **para a frente**. A que girar ao contrário: inverta os 2 fios daquele motor (ou troque `INVERTE_ESQ` / `INVERTE_DIR` no código). **Não deixe um motor travado mais de 2 s:** a corrente passa pelos contatos da protoboard, que são feitos para ~1 A.

## 6. Primeiro teste no chão

Igual aos itens 3 e 4 do "Primeiro teste" do [MONTAGEM.md](../MONTAGEM.md): em cima de uma linha, aperte INICIAR. O robô gira ~30° para cada lado (é a calibração dos TCRT) e começa a seguir. No chão ele anda com a chave ligada e sem o USB, então a serial não aparece: vale o que você vê. Se ele não seguir, volte para a bancada e confira a etapa 4. Depois meça a velocidade e ajuste `MM_S_POR_UNIDADE`.

Antes de cada volta:

- Prenda os fios que sobram com fita ou abraçadeira. **Nenhum fio pode passar perto das rodas** nem arrastar no chão.
- Aperte os jumpers com o dedo: jumper meio solto é a causa número 1 de "funcionava ontem". Sensor com `FALTA` ou leitura maluca: primeiro os fios dele.
- O robô ficou 6,5 mm mais alto e ~50 g mais pesado. Na rampa, ele empina mais fácil que o final (tabela lá em cima). Comece devagar.

## 7. Cuidados

- **Carregar as baterias:** as 18650 saem do suporte para carregar, no carregador próprio. Para tirar, solte os 3 parafusos de cima do andar e levante o andar com as protoboards, sem desligar nada se os fios deixarem. Se precisar soltar fios, **tire uma foto antes**.
- **Recarregue a 2S quando ela chegar a ~6,8 V.** Abaixo disso o regulador não segura os 5 V e o ultrassom começa a medir errado.
- **Não é para competição** (regra p. 14). Nem para levar ao evento "só para mostrar" sem a placa ilhada pronta.
- Pegue o robô pelo tampo ou pelo andar, nunca pelos fios.

## 8. Do protótipo para a placa ilhada

Os pinos são os mesmos, então o programa não muda. Use o protótipo como referência: cada ligação que funcionou aqui está no [eletrica/PINOS.md](../eletrica/PINOS.md) e no desenho da [placa ilhada](../eletrica/placa_ilhada.svg). Para voltar ao robô final: tire o andar e os pilares, solde a placa ilhada (o regulador vai nela), prenda a placa entre a base e o tampo (MONTAGEM, passo 5) e ponha a alça de volta com os 2 parafusos M3 x 10.

## Arquivos desta pasta

| Arquivo | O que tem |
|---|---|
| [esquema_protoboard.svg](esquema_protoboard.svg) | O esquema completo: as 2 protoboards, os módulos, os resistores e os 71 fios |
| [etapas/](etapas/) | Um desenho por etapa de montagem |
| [LIGACOES.md](LIGACOES.md) | A lista furo por furo, na ordem, com as conferências e quantos fios de cada tipo |
| [gerar_esquema_protoboard.py](gerar_esquema_protoboard.py) | Gera o esquema, as etapas e o LIGACOES.md a partir de uma lista só. Confere sozinho se 2 fios caem no mesmo furo ou embaixo de um módulo (hoje: 0 erros). Mudou um furo? Mude a lista e rode `python gerar_esquema_protoboard.py` |
| [3d/imprimir/](3d/imprimir/) | Só as 2 peças novas (R5-11 e R5-12). As outras são as do robô |
| [3d/montagem/](3d/montagem/) | O protótipo montado (GLB e STL) e a lista de peças |
| [3d/simulacao/](3d/simulacao/) | Modelo do protótipo para o simulador (por enquanto o simulador só carrega o da roda boba) |
| [imagens/](imagens/) | Vistas, explodida e os 8 passos da montagem do protótipo |

Tudo do CAD sai do gerador do robô: `python 3d/gerar_robo5.py --protoboard`, rodado na pasta do Robô 5.
