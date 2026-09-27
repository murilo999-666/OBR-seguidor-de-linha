# Conformidade dos 4 robôs com as regras da OBR 2026

```
MODALIDADE:   Prática — Robótica de Resgate, Nível 2 (etapa regional/estadual)
REGULAMENTO:  Manual de Regras v1.1 (julho/2026) + Manual de Construção da Arena v1.2 (março/2026)
PÁGINAS:      as impressas no rodapé do manual (ver RESUMO_REGRAS_2026.md)
```

Cada decisão de projeto que toca uma regra recebe um rótulo:

- **PERMITIDO**: o texto autoriza (com a página).
- **PROIBIDO**: o texto veda.
- **AMBÍGUO**: o texto é omisso ou comporta duas leituras (as duas estão descritas).
- **PRECISA CONFIRMAR**: só a organização resolve; a pergunta está no e-mail do fim.

## 1. Controle e comunicação

| Item | Robôs | Rótulo | Base | Observação |
|---|---|---|---|---|
| Robô autônomo, iniciado pelo capitão com o botão | 1-4 | PERMITIDO | p. 12 | nenhum controle remoto, nenhuma informação passada durante a rodada |
| Rádio do ESP32 (Wi-Fi e Bluetooth) **desligado** | 2, 3, 4 | PERMITIDO, com prova | p. 12 | "Robôs que possuem hardware que contém possibilidade de comunicações sem fio devem ter estas removidas ou desabilitadas... a equipe deverá provar". O programa não inclui `WiFi.h`, `BluetoothSerial.h` nem `BLEDevice.h`. **Que prova o juiz aceita: PRECISA CONFIRMAR (pergunta 3)** |
| Rádio do Raspberry Pi desligado por `dtoverlay=disable-wifi` e `disable-bt` | 4 | PERMITIDO, com prova | p. 12 | mostrar o `config.txt` e `ip link` / `rfkill list`. Mesma pergunta 3 |
| Cabo USB entre o Pi e o ESP32 (serial) | 4 | PERMITIDO | p. 12, p. 13 | a regra limita a comunicação **sem fio** entre controladores do robô e proíbe transmitir informação **para** o robô; fiação interna não é restrita ("não há limite de sensores, motores, atuadores ou qualquer outro instrumento dentro do robô", p. 13) |
| Uno sem rádio | 1 | PERMITIDO | p. 12 | nada a desligar |
| Rotina de calibração acionada segurando o botão ao ligar, usada **só nos 2 min de calibração** | 1-4 | AMBÍGUO | p. 58, p. 59, p. 60 | Leitura 1: calibração é "posicionar o robô e modificar a programação para acomodar os valores" (p. 58), então pode. Leitura 2: "é proibido fornecer informações ao robô por meio de botões" (p. 60) e não pode haver "seleção de programação" depois do início (p. 59). **Durante a rodada o botão só inicia e reinicia.** Pergunta 5 |
| Pré-mapeamento | 1-4 | PERMITIDO (não há) | p. 12, p. 58 | nenhum trajeto gravado. Anotar posições dos triângulos **durante a rodada, pelos sensores** (Robôs 3 e 4) não é pré-mapeamento: a regra define pré-mapeamento como humanos passando informação antes do jogo |

## 2. Componentes

| Item | Robôs | Rótulo | Base | Observação |
|---|---|---|---|---|
| Arduino Uno, ESP32, ESP32-S3, Raspberry Pi, pontes H, módulos genéricos | 1-4 | PERMITIDO | p. 13 | "qualquer kit de robô ou blocos de construção, disponíveis no mercado... podem ser usados, contanto que o projeto, a construção e a programação sejam fruto do trabalho dos alunos" |
| Kit comercial de seguidor de linha ou de robô de resgate | — | PROIBIDO | p. 13 | nenhum robô usa kit pronto; os chassis são projetos próprios impressos em 3D |
| Módulos TCRT5000 (saída analógica) | 1, 2 | AMBÍGUO | p. 13 | Proíbe "sensores especificamente projetados ou comercializados para completar qualquer tarefa principal". O TCRT5000 é um sensor óptico genérico (também usado como sensor de obstáculo) e só entrega tensão; mas o módulo é vendido como "seguidor de linha". Leitura provável: permitido, porque quem segue a linha é o programa. Pergunta 2 |
| Barra QTR-8A (8 sensores analógicos) | 3, 4 | AMBÍGUO | p. 13 | mesma dúvida, um pouco mais forte, porque a barra é feita pensando em seguidor de linha. No Robô 4 ela é reserva da câmera. Plano B no Robô 3: 5 TCRT5000. Pergunta 2 |
| Sensor de cor TCS34725 | 1-4 | PERMITIDO | p. 13 | sensor RGB de uso geral, não feito para uma tarefa da OBR |
| Ultrassom HC-SR04 | 1-4 | PERMITIDO | p. 13 | genérico |
| Laser VL53L0X | 3, 4 | PERMITIDO | p. 13 | "são permitidos apenas lasers de classe 1 e 2"; o VL53L0X é produto laser **classe 1** (datasheet da ST). **Levar o datasheet impresso** |
| Câmera OV5647 (só entrega imagem) com reconhecimento em OpenCV escrito pela equipe | 4 | PERMITIDO | p. 13 | a regra proíbe "câmeras que já possuem soluções pré-programadas para identificação" (Pixy, HuskyLens e similares) |
| Modelo de reconhecimento treinado por outras pessoas | 4 | AMBÍGUO → **não usar** | p. 8, p. 13, p. 56 | a programação tem que ser trabalho dos alunos; um modelo pronto de terceiros pode ser visto como solução pré-programada ou trabalho de outros |
| Bateria LiPo 2S e 18650 | 1-4 | PERMITIDO | p. 14 | o manual trata de "pilhas ou baterias" sem restringir o tipo e recomenda saco de segurança no transporte |
| Sem limite de tensão, massa ou tamanho | 1-4 | PERMITIDO | p. 13 | "o robô pode ter qualquer tamanho"; o limite prático é a arena (abaixo) |

## 3. Construção

| Item | Robôs | Rótulo | Base | Observação |
|---|---|---|---|---|
| Alça | 1-4 | PERMITIDO (obrigatória, atendida) | p. 14 | alça impressa em arco em todos |
| Um botão de iniciar + no máximo uma chave de energia, visíveis | 1-4 | PERMITIDO (atendido) | p. 14 | botão de 16 mm + chave KCD11. No Robô 4 os dois ficam no andar de cima |
| Circuitos protegidos de contato humano, de outros robôs e da arena | 1-4 | **AMBÍGUO** | p. 14 | Pontes H, bateria e sensores ficam entre as placas, mas **a placa de controle (Uno, placa ilhada, Pi) fica em cima do tampo, sem tampa**, protegida só pela alça por cima. Leitura 1: basta não haver fio ou placa solta; leitura 2: precisa de cobertura. Saída barata se o juiz pedir: uma tampa de acrílico ou impressa sobre a placa. Pergunta 4 |
| Cabe na arena | 1-4 | PERMITIDO (atendido) | p. 23, p. 35; arena p. 8 | passagem com vão de ~230 x 240 mm e ponte com 250 mm de altura: maior robô 166 mm de largura e 160 mm de altura |
| Linha a 115 mm da parede (100 na Nacional) | 1-4 | ATENÇÃO | p. 24 | raio de giro: Robô 1 123 mm (**passa de 115**: girar em arco perto de parede), Robô 2 115, Robô 3 112, Robô 4 113. Nenhum cabe nos 100 mm da Nacional girando parado |
| Não danificar a arena | 1-4 | PERMITIDO (atendido) | p. 12, p. 74 | sem pontas metálicas expostas; a garra é de PLA |

## 4. Autoria e semelhança

| Item | Robôs | Rótulo | Base | Observação |
|---|---|---|---|---|
| Cada equipe com o próprio robô | 1-4 | PERMITIDO (atendido) | p. 14 | 4 modelos diferentes para 4 equipes. **Robôs 3 e 4 são alternativas para a mesma dupla** (sem ou com Raspberry Pi), não para duas equipes |
| Duas equipes montando o mesmo modelo | 1, 2 | **PROIBIDO se ≥ 50 % parecido** | p. 8, p. 56, p. 63, p. 71 | "os códigos dos robôs devem ser diferentes, bem como a estrutura e os componentes da montagem" (p. 56). Cada ESTRATEGIA.md lista o que mudar sem estragar o projeto |
| Equipe montar um robô cujo projeto mecânico foi feito por outro estudante do colégio (compartilhado para ajudar iniciantes) | 1, 2 | **PRECISA CONFIRMAR** | p. 13, p. 56, p. 63 | p. 56 incentiva "o compartilhamento de projetos de robôs... auxiliar equipes iniciantes", mas p. 13 pede que "o projeto, a construção e a programação" sejam fruto do trabalho dos alunos, e p. 63 que cada aluno explique o robô. Mitigação: a equipe adapta o projeto, monta, escreve **todo** o código e sabe explicar cada peça. Pergunta 1 |
| Adulto programando ou montando | 1-4 | PROIBIDO | p. 8, p. 56 | por isso esta documentação **não traz código de competição**, só roteiros e testes |

## 5. Durante a rodada

| Item | Robôs | Rótulo | Base | Observação |
|---|---|---|---|---|
| Procedimento de falha de progresso = "apertar o botão" (programa volta ao começo) | 1-4 | PERMITIDO | p. 14, p. 45, p. 59 | declarar ao árbitro **antes** da rodada. No Robô 4, **não** usar "desligar e ligar": o Pi leva ~30 s para iniciar. Pergunta 6 |
| Subir e descer a rampa seguindo a linha | 1-4 | PERMITIDO (obrigatório) | p. 44 | rampa sem seguir linha é falha de progresso |
| Não mexer no obstáculo | 1-4 | PERMITIDO (atendido) | p. 27 | todos param a ~10 cm e contornam |
| Garra levantada/abaixada à mão durante a rodada | 2, 3, 4 | PROIBIDO | p. 60 | a garra só se move pelo programa |
| Mudar ou escolher programa depois do início | 1-4 | PROIBIDO | p. 59, p. 60 | um programa só, que decide tudo pelos sensores |

## Pendências para a organização

1. **Projeto compartilhado:** uma equipe iniciante pode montar um robô cujo projeto mecânico foi feito por outro estudante do mesmo colégio e compartilhado (p. 56), desde que a equipe adapte a estrutura, monte e escreva todo o código? Qual diferença mínima é esperada entre dois robôs do mesmo colégio (regra dos 50 %)?
2. **Sensores de refletância:** módulos TCRT5000 e a barra QTR-8A, que só entregam tensões analógicas (a interpretação é do programa), estão fora da proibição de "sensores especificamente projetados ou comercializados" (p. 13)?
3. **Prova de rádio desligado:** para ESP32 (programa sem bibliotecas de rádio) e Raspberry Pi (`dtoverlay=disable-wifi` e `disable-bt`), que prova a inspeção aceita (código-fonte, arquivo de configuração, varredura com celular)?
4. **Circuitos protegidos (p. 14):** placa de controle montada em cima do robô, embaixo da alça, sem tampa, é aceita, ou é preciso cobrir?
5. **Botão na calibração:** o botão de iniciar pode acionar uma rotina de calibração nos 2 minutos de calibração (segurando ao ligar), desde que na rodada só inicie e reinicie o programa?
6. **Reinício sem desligar:** o procedimento de falha "apertar o botão, e o programa volta ao início" atende "o robô e a sua programação serão reiniciadas" (p. 45), sem desligar a energia?

## Rascunho de e-mail

Para: **obr.pratica@robocup.org.br** (endereço do manual, p. 76) · Antes de enviar, veja se o [FAQ da OBR](https://obr.robocup.org.br/perguntas-frequentes) já responde.

```
Assunto: Dúvidas de regra — Resgate Presencial Nível 2 (etapa estadual 2026)

Prezada Coordenação da OBR,

Somos estudantes do [NOME DA ESCOLA], de [CIDADE]/PR, e vamos inscrever
equipes no Nível 2 da Modalidade Prática – Resgate Presencial. Lemos o
Manual de Regras v1.1 (julho/2026) e ficamos com as dúvidas abaixo:

1. Projeto compartilhado (p. 13 e p. 56): uma equipe iniciante pode montar
   um robô cujo projeto mecânico foi feito por outro estudante do mesmo
   colégio e compartilhado para ajudar, desde que a equipe adapte a
   estrutura, monte o robô e escreva todo o código? Qual diferença mínima
   é esperada entre robôs de equipes do mesmo colégio?

2. Sensores (p. 13): módulos TCRT5000 e a barra QTR-8A, que apenas
   fornecem tensões analógicas interpretadas pelo nosso programa, podem
   ser usados?

3. Comunicação sem fio (p. 12): usamos ESP32 com o rádio nunca iniciado
   pelo programa e um Raspberry Pi com Wi-Fi e Bluetooth desativados por
   "dtoverlay=disable-wifi" e "dtoverlay=disable-bt". Que forma de prova
   a inspeção aceita?

4. Proteção dos circuitos (p. 14): uma placa de controle montada em cima
   do robô, sob a alça, sem tampa, é aceita?

5. Calibração (p. 58 a 60): o botão de iniciar pode acionar uma rotina de
   calibração durante os 2 minutos de calibração (segurando o botão ao
   ligar), se durante a rodada ele apenas iniciar e reiniciar o programa?

6. Falha de progresso (p. 45 e p. 59): podemos declarar como procedimento
   apenas apertar o botão, fazendo o programa recomeçar do início, sem
   desligar a energia (o Raspberry Pi leva cerca de 30 s para ligar)?

Agradecemos a atenção.

[NOME DO ESTUDANTE], pela equipe [NOME DA EQUIPE]
```

## Risco de reprovação na inspeção

| Robô | Risco | Por quê |
|---|---|---|
| 1 | baixo | sem rádio, sem laser, sensores genéricos; pontos abertos: TCRT5000 (pergunta 2), placa sem tampa (4), projeto compartilhado (1) |
| 2 | baixo a médio | provar o rádio desligado (3), mais as perguntas 1, 2 e 4 |
| 3 | médio | QTR-8A (2) e rádio (3); lasers ok com datasheet |
| 4 | médio | rádio do Pi e do ESP32 (3), QTR-8A (2), procedimento de reinício (6); câmera ok se o reconhecimento for da equipe |
