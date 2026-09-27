# Manual de montagem do Robô 4 — Visão

O Robô 4 é o Robô 3 com um andar para o Raspberry Pi e uma câmera. **Os passos 1 a 9 são os do [manual do Robô 3](../03-robo3-avancado-esp32s3/MONTAGEM.md)**, com as diferenças abaixo; os passos 10 e 11 são novos. As peças têm o prefixo R4 (R4-01 = R3-01, e assim por diante), e o tampo R4-05 já vem com os furos das colunas do Pi e da cunha da câmera.

Tempo: ~8 h de montagem (com a preparação do Pi) + ~13 h de impressão.

## Peças impressas a mais

| Código | Peça | Qtd | Massa | Como deitar na mesa |
|---|---|---|---|---|
| R4-15 | Andar do Raspberry Pi | 1 | 19 g | face de baixo na mesa |
| R4-16 | Coluna do Pi (35 mm) | 4 | 2 g | em pé (ou espaçador M3 x 35) |
| R4-17 | Suporte da câmera (cunha) | 1 | 9 g | deitada de lado (o perfil da cunha na mesa), sem suporte |

As outras 14 (R4-01 a R4-14) são iguais às do Robô 3. Total ~228 g de PLA.

![Peças para imprimir](imagens/robo4_pecas_para_imprimir.png)

## Passos 1 a 9 — iguais ao Robô 3, com 3 diferenças

| Passo | O que muda no Robô 4 |
|---|---|
| 5 | A **LiPo é de 2200 mAh** (mais comprida), então o **MPU6050 vai para a esquerda**, na frente do step-down. Entra também o **step-down 2 (5 A, XL4005)**, à direita, atrás do multiplexador: é só do Pi. **Ajuste a saída dele para 5,1 V** antes de ligar o Pi. |
| 7 | A placa ilhada é a mesma, mas **o borne de 5 V fica vazio**: no Robô 4 o ESP32-S3 recebe 5 V pelo cabo USB do Pi (duas fontes no mesmo pino brigam). O **botão e a chave não vão no tampo**: vão no andar do Pi (passo 10). |
| 8 | Igual. A cunha da câmera (passo 11) fica por fora do braço esquerdo da garra, então monte a garra antes e confira que o braço gira livre. |

| Passo 5 no Robô 4 | Passo 7 no Robô 4 |
|---|---|
| ![Passo 5](imagens/montagem/robo4_passo_05.png) | ![Passo 7](imagens/montagem/robo4_passo_07.png) |

## Passo 10 — Andar do Raspberry Pi

![Passo 10](imagens/montagem/robo4_passo_10.png)

1. **4 colunas de 35 mm** (R4-16) nos furos do tampo, presas por baixo com M3 x 8.
2. **Raspberry Pi 5 com o cooler ativo** encaixado (o cooler oficial prende nos furos da própria placa e liga no conector FAN). Sem cooler, o Pi 5 esquenta e reduz a velocidade no meio da rodada.
3. Pi no andar (R4-15) com **4 espaçadores M2,5 x 6 mm**, girado de modo que as portas USB e Ethernet fiquem para trás (fáceis de alcançar). A grelha embaixo do cooler deixa o ar passar.
4. **Botão INICIAR** (esquerda) e **chave liga/desliga** (direita) nos furos de trás do andar: no alto, bem visíveis para o juiz.
5. Andar nas colunas com 4 parafusos M3 x 8. Os cabos (USB para o ESP32, alimentação do Pi, cabo da câmera) passam pelas aberturas do andar.

## Passo 11 — Câmera

![Passo 11](imagens/montagem/robo4_passo_11.png)

1. **Câmera OV5647 160°** na face inclinada da cunha (R4-17), com 4 parafusos M2. Os furos seguem o desenho da Seeed para o módulo de 160° (21 x 13,5 mm): **CONFERIR no seu módulo**. Se não baterem, 2 furos bastam, ou fita dupla-face de espuma + um ponto de cola.
2. **Cabo flat** de 22 para 15 vias (o Pi 5 usa o conector estreito): lado largo na câmera, lado estreito na porta CAM do Pi. Contatos virados do jeito certo nos dois lados, senão a câmera não aparece.
3. Cunha no canto dianteiro esquerdo do tampo, com **1 parafuso M3 vindo de baixo** + um ponto de cola. Ela fica por fora do braço esquerdo da garra: o gerador 3D confere que a garra passa livre nas 3 posições.

**Confira:** gire a garra à mão de "pegar" a "carregar" com a câmera montada. Nada pode encostar na lente.

![Robô montado, vista explodida](imagens/robo4_explodida.png)

## Fiação (o que muda em relação ao Robô 3)

Siga a [arquitetura](eletrica/arquitetura.svg), a [alimentação](eletrica/alimentacao.svg), o [esquema do ESP32-S3](eletrica/esquema_ligacoes.svg) e a [tabela de pinos](eletrica/PINOS.md).

1. LiPo → chave → TB6612 (VM), step-down 1 (servos, HC-SR04, buzzer), step-down 2 (Pi) e o divisor da bateria.
2. **Step-down 2 (5,1 V) → cabo USB-C "pigtail" → entrada USB-C do Pi.** Fio curto e grosso (20 AWG ou mais grosso): o Pi 5 puxa picos de 2 a 3 A e reinicia se a tensão cair.
3. **Cabo USB curto: Pi → conector "UART" do ESP32-S3.** Leva energia, comandos e grava o ESP32 pelo Pi.
4. **Não ligue** o step-down no pino 5V do ESP32-S3.
5. GND comum entre os dois step-downs, as pontes H e a placa ilhada.

## Preparar o Raspberry Pi (antes de montar)

Roteiro completo em [codigo/LEIA-ME.md](codigo/LEIA-ME.md): gravar o Raspberry Pi OS Lite (64 bits) no cartão, testar a câmera, desligar Wi-Fi e Bluetooth, e deixar o sistema em modo só leitura para aguentar a chave ser desligada.

## Primeira vez que liga (checklist)

- [ ] LiPo 2200 cheia no balanceador: **8,2 a 8,4 V**, células iguais.
- [ ] **Sem o Pi e sem o S3**, liga a chave: **5,0 V** no step-down 1 e **5,1 V** no step-down 2.
- [ ] Desliga, liga o Pi: o LED verde pisca (lendo o cartão) e não aparece aviso de subtensão (`vcgencmd get_throttled` deve dar `throttled=0x0`).
- [ ] Liga o cabo USB no S3: ele acende sem precisar do step-down.
- [ ] Teste da câmera no Pi (`rpicam-hello --list-cameras` mostra a OV5647).
- [ ] Robô **em cima de um apoio**: o Pi manda andar, o S3 obedece. Desconecte o USB: **o robô para em até 300 ms** (segurança do protocolo).
- [ ] Só depois: robô no chão.
