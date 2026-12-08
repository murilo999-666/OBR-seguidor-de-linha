# Lista de materiais completa do Robô 5

Tudo o que o Robô 5 pede: o robô final nas duas versões (roda boba e patim), o **protótipo com protoboard**, os opcionais e as ferramentas. Cada item diz se é **obrigatório** ou **opcional**, e por quê.

A [LISTA_DE_MATERIAIS.md](LISTA_DE_MATERIAIS.md) é gerada pelo `especificacao.py` e cobre só o robô final com roda boba. Esta junta tudo (07/12/2026). Se mudar uma peça do robô no `especificacao.py`, confira esta lista também.

**Preço** = estimativa para planejar, sem pesquisa no dia: confira na hora de comprar. **Origem:** "vocês já têm" (está no estoque da equipe), "comprar" ou "conferir" (talvez tenham, talvez não).

## Quanto sai

| O quê | Para comprar | Observação |
|---|---|---|
| Robô final, roda boba | **~R$ 40** | placa ilhada, barras de pinos, bornes, resistores, chave, botão, parafusos e arruelas |
| Robô final, patim | **~R$ 38** | sem a roda boba e as arruelas, 6 parafusos a menos, 2 M3 x 25 e o parafuso-patim a mais |
| Protótipo com protoboard, a mais | **~R$ 42** | 2 protoboards e 2 kits de jumpers. Nada se perde: fica tudo para a bancada |
| Opcional | ~R$ 27 | capacitor e multiplexador I2C (seção 4) |

Se forem montar **só o protótipo agora**, dá para deixar para depois a placa ilhada, as barras de pinos fêmea e os bornes (~R$ 18). Baterias, suportes, rodas e carregador estão como "conferir": se faltar algum, a conta sobe (as 5 baterias sozinhas dão ~R$ 125).

## 1. Peças do robô (as duas versões)

### Controle

| Item | Qtd | Obrigatório? | Origem | Preço unit. | Para quê / observação |
|---|---|---|---|---|---|
| ESP32-S3-DevKitC-1 (N16R8 ou N8R8) | 1 | sim | vocês já têm | - | o cérebro; fileiras a 22,86 mm. Outra placa S3 serve, mas mude os pinos e o berço |
| Placa ilhada 7 x 9 cm | 1 | sim, no robô final | comprar | R$ 6,00 | a regra pede circuito protegido contra toque (p. 14): protoboard aberta não passa |
| Barra de pinos fêmea 1x40 | 2 | sim, no robô final | comprar | R$ 3,00 | ESP32-S3 (2 x 22) e TB6612 (2 x 8) saem da placa sem dessoldar |
| Barra de pinos macho 1x40 | 1 | sim | comprar | R$ 2,00 | conectores dos sensores na placa ilhada; no protótipo, ponta macho nos fios soldados |
| Borne KF301 2 vias | 4 | sim, no robô final | comprar | R$ 1,50 | 5 V, bateria dos motores e os 2 motores |

### Tração

| Item | Qtd | Obrigatório? | Origem | Preço unit. | Para quê / observação |
|---|---|---|---|---|---|
| Micromotor N20 12 V 200 rpm | 2 | sim | vocês já têm | - | dados elétricos do anúncio: CONFERIR (CALCULOS.md) |
| Roda 43 mm para N20 (furo D de 3 mm) | 2 | sim | conferir | R$ 12,00 | o chassi foi feito para 43 x 19 mm; outra roda: mude `R_RODA` no gerador |
| Ponte H TB6612FNG | 1 | sim | vocês já têm | - | 1,2 A por canal, 3,2 A de pico |
| Roda boba: rodízio de 1" dos kits 2WD | 1 | **só na versão roda boba** | vocês já têm | - | MEDIR altura, furos e desvio do garfo antes de imprimir a base |

### Sensores

| Item | Qtd | Obrigatório? | Origem | Preço unit. | Para quê / observação |
|---|---|---|---|---|---|
| Módulo TCRT5000 com saída AO | 5 | sim | vocês já têm | - | linha; placa de 32 x 14 mm: MEDIR antes de imprimir o bloco (fatia de teste R5-00) |
| Sensor de cor TCS34725 | 2 | sim | vocês já têm | - | verde e vermelho, um de cada lado da linha, um em cada I2C |
| MPU6050 (GY-521) | 1 | sim | vocês já têm | - | giros de 90° e 180°, reta no gap, aviso de lombada e rampa |
| Ultrassom HC-SR04 | 2 | sim | vocês já têm | - | frente (obstáculo) e lado direito (contorno) |

### Energia

| Item | Qtd | Obrigatório? | Origem | Preço unit. | Para quê / observação |
|---|---|---|---|---|---|
| Bateria 18650 Li-ion | 5 | sim | conferir | R$ 25,00 | 3 para os motores (3S) e 2 para a eletrônica (2S); todas iguais |
| Suporte 3 x 18650 lado a lado | 1 | sim | conferir | R$ 12,00 | 77 x 60 x 21 mm: CONFERIR |
| Suporte 2 x 18650 lado a lado | 1 | sim | conferir | R$ 9,00 | 77 x 41 x 21 mm: CONFERIR |
| Regulador 5 V step-down (LM2596 ou MP1584) | 1 | sim | vocês já têm | - | um 7805 linear NÃO serve com 2S: precisa de 7 V na entrada (CALCULOS.md) |
| Chave de 2 polos (DPDT), ex. KCD1 de 6 terminais | 1 | sim | comprar | R$ 4,00 | a regra deixa uma chave de energia só (p. 14): a de 2 polos corta as duas baterias |
| Carregador de 18650 | 1 | sim | conferir | R$ 35,00 | as células saem do suporte para carregar. Nunca carregue em série dentro do robô |

### Passivos, interface e fiação

| Item | Qtd | Obrigatório? | Origem | Preço unit. | Para quê / observação |
|---|---|---|---|---|---|
| Resistor 1 kΩ | 2 | sim | comprar | R$ 0,10 | divisores dos ECHO (5 V do ultrassom → 3,4 V no ESP32, que aguenta 3,6) |
| Resistor 2,2 kΩ | 2 | sim | comprar | R$ 0,10 | divisores dos ECHO |
| Resistor 47 kΩ | 1 | opcional | comprar | R$ 0,10 | divisor da bateria 3S no GPIO 7: o código compensa a bateria fraca. Sem ele assume 11,1 V |
| Resistor 10 kΩ | 1 | opcional | comprar | R$ 0,10 | divisor da bateria 3S (12,6 V → 2,21 V no pino) |
| Botão de pulso de painel 16 mm | 1 | sim | comprar | R$ 6,00 | a regra pede um botão único de iniciar (p. 14); um táctil grande também serve |
| Fio 26 AWG (sinal) e 22 AWG (potência) | - | sim | conferir | - | 22 AWG nas baterias, chave e motores |

### Fixação e impressão

| Item | Qtd | Obrigatório? | Origem | Preço unit. | Para quê / observação |
|---|---|---|---|---|---|
| Parafuso M3 cabeça panela, **roda boba** | 28 | sim | comprar | R$ 0,30 | 16 de 8 mm, 8 de 10 mm e 4 de 12 mm. Nenhum vai nos sensores |
| Parafuso M3 cabeça panela, **patim** | 22 | sim | comprar | R$ 0,30 | 10 de 8 mm, 8 de 10 mm, 2 de 12 mm e **2 de 25 mm** |
| Parafuso M3 x 8 cabeça chata (escareada) | 2 | sim | comprar | R$ 0,30 | topo das colunas da frente, rente ao tampo |
| Parafuso M3 x 8 cabeça abaulada (ISO 7380) | 1 | **só no patim** | comprar | R$ 0,50 | é o patim: a cabeça desliza no chão |
| Arruela lisa M3 | 4 | **só na roda boba** | comprar | R$ 0,10 | embaixo dos parafusos da roda boba (o furo da chapa dela tem 4 a 5 mm) |
| Fita dupla-face de espuma ou velcro | - | sim | conferir | - | suportes das baterias na bandeja do tampo (e o regulador, no protótipo) |
| Filamento PLA | ~150 g | sim | conferir | R$ 100,00 o kg | ~122 g do robô no modo econômico, ~5 g da fatia de teste e sobra para reimprimir |

## 2. A mais para o protótipo com protoboard

Para testar tudo antes de soldar ([prototipo-protoboard/TUTORIAL.md](prototipo-protoboard/TUTORIAL.md)). Não serve para competição (regra p. 14).

| Item | Qtd | Obrigatório? | Origem | Preço unit. | Para quê / observação |
|---|---|---|---|---|---|
| Protoboard de 400 furos | 2 | sim | conferir | R$ 12,00 | ~82,5 x 54,5 mm: CONFERIR (o bolso do andar tem 83,7 x 55,7 mm) |
| Jumper macho-macho 10 cm, kit de 40 | 1 | sim | conferir | R$ 8,00 | o esquema usa 26 |
| Jumper macho-fêmea 20 cm, kit de 40 | 1 | sim | conferir | R$ 10,00 | o esquema usa 31: 15 dos TCRT, 8 dos TCS e 8 dos ultrassons |
| Parafuso M3 x 8 cabeça panela | 3 | sim | - | - | prendem o andar nos pilares: use 3 dos 4 da placa ilhada, que no protótipo sobram |
| Filamento PLA | ~19 g | sim | - | - | andar R5-11 (15 g) e 3 pilares R5-12 (1,2 g cada) |
| Fita crepe | - | sim | conferir | - | etiquetar as trilhas: a de 5 V fica ao lado de uma de 3,3 V |
| Jumper macho-macho 20 cm, kit de 40 | 1 | opcional | conferir | R$ 10,00 | se algum de 10 cm não chegar (os da A para a B atravessam ~6 cm) |
| Termorretrátil de 2 a 3 mm | 1 m | opcional | conferir | R$ 3,00 | nas pontas macho soldadas nos fios |

**No protótipo não entram:** placa ilhada, barras de pinos fêmea, bornes e a alça. **Do protótipo para o robô final:** os resistores, o regulador, a chave e o botão passam para a placa ilhada; as protoboards e os jumpers ficam para a bancada.

## 3. Ferramentas

| Ferramenta | Obrigatório? | Por quê |
|---|---|---|
| Multímetro | **sim** | ajustar o regulador em 5,0 V antes de ligar o ESP32 (um regulador novo pode sair com 12 V) e as conferências de cada etapa |
| Ferro de solda e estanho | sim | fios das baterias, chave, motores, botão e a placa ilhada |
| Paquímetro | sim | as medidas marcadas CONFERIR (roda boba, TCRT, suportes das baterias, protoboard) |
| Chave Phillips pequena | sim | os parafusos M3 |
| Alicate de corte | sim | fios e abraçadeiras |
| Chave de fenda pequena | sim | soltar as linguetas que seguram os sensores no bloco |
| Abraçadeiras de nylon de 2,5 mm | sim | prender os fios longe das rodas |
| Alicate de crimpar Dupont | opcional | fazer pontas de jumper no tamanho certo, em vez de soldar |

## 4. Opcional (depois)

| Item | Qtd | Origem | Preço unit. | Quando vale a pena |
|---|---|---|---|---|
| Capacitor eletrolítico 470 µF 25 V | 1 | comprar | R$ 1,50 | no VM da TB6612, se o ESP32 reiniciar quando os motores arrancam (com baterias separadas é difícil) |
| Multiplexador I2C TCA9548A | 1 | comprar | R$ 25,00 | para um 3º TCS34725 (cor do triângulo no resgate) sem trocar pinos |
| Par de rodas de 60 a 70 mm para eixo D de 3 mm | 1 | conferir | - | só se a arena tiver lombada de borda reta acima de 6 mm: a de 43 mm sobe degrau reto até ~6 mm, a de 70 mm até ~10. Mude `R_RODA` no gerador e refaça a conta da rampa |
