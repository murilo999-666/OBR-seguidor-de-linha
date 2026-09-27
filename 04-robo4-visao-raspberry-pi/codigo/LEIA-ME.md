# Código do Robô 4 — roteiro (o programa é da equipe)

Esta pasta ainda não tem código, de propósito: o manual da OBR diz que a programação deve ser **fruto do trabalho dos estudantes da equipe** (p. 8 e p. 56), e proíbe câmeras com reconhecimento pronto (p. 13). Aqui está o caminho. São dois programas: um em Python no Raspberry Pi (visão e decisão) e um sketch da Arduino IDE no ESP32-S3 (motores, sensores, garra).

## 1. Preparar o Raspberry Pi

1. **Sistema:** no Raspberry Pi Imager, grave o **Raspberry Pi OS Lite (64 bits)** num cartão de 32 GB. Nas opções do Imager, crie usuário e senha e ligue o SSH.
2. **Acesso para programar:** cabo de rede direto do notebook ao Pi (SSH em `ssh usuario@nome-do-pi.local`) ou monitor e teclado. Wi-Fi só em casa ou na escola, **nunca** no cartão de competição.
3. **Pacotes:**
   ```
   sudo apt update && sudo apt full-upgrade
   sudo apt install python3-picamera2 --no-install-recommends
   sudo apt install python3-opencv python3-numpy python3-serial
   ```
4. **Câmera:** `rpicam-hello --list-cameras` tem que listar a OV5647. No Pi 5 o cabo vai na porta CAM (conector estreito, cabo de 22 vias).
5. **Energia sem fonte oficial** (o Pi é alimentado pelo step-down 2 via cabo USB-C sem negociação): em `/boot/firmware/config.txt` acrescente `usb_max_current_enable=1`, e com `sudo rpi-eeprom-config --edit` acrescente `PSU_MAX_CURRENT=5000`. Depois confira `vcgencmd get_throttled` → `throttled=0x0` com o robô andando.
6. **Rádio desligado (obrigatório na competição):** no mesmo `config.txt`,
   ```
   dtoverlay=disable-wifi
   dtoverlay=disable-bt
   ```
   Reinicie e confira: `ip link` sem `wlan0` e `rfkill list` sem nenhum Wi-Fi ou Bluetooth. É isso que se mostra ao juiz (p. 12).
7. **Iniciar sozinho:** um serviço do systemd que roda o programa no boot e espera o botão.
8. **Modo só leitura:** `sudo raspi-config` → Performance Options → Overlay File System → ligar. Assim, desligar a chave no meio não corrompe o cartão. Para atualizar o programa, desligue o overlay, atualize e ligue de novo.
9. **Cartão reserva:** depois que tudo funcionar, copie a imagem do cartão (Win32 Disk Imager ou `dd`) para outro cartão.

## 2. Preparar o ESP32-S3

Igual ao [Robô 3](../../03-robo3-avancado-esp32s3/codigo/LEIA-ME.md) (placa "ESP32S3 Dev Module", 16 MB, OPI PSRAM, USB CDC On Boot desligado). Grave pelo notebook com a **Arduino IDE**, com o cabo no conector "UART" do S3. Com o robô montado, dá para gravar pelo próprio Pi: exporte o binário (Sketch → Exportar binário compilado) e use `esptool` no Pi.

## 3. O protocolo entre o Pi e o ESP32

Pelo cabo USB, como porta serial (no Pi, `/dev/ttyUSB0` ou `/dev/ttyACM0`, conforme o chip USB da placa; use o nome fixo de `/dev/serial/by-id/`). Linhas de texto são fáceis de depurar; comece assim e só otimize se precisar.

| Direção | Exemplo | Significado |
|---|---|---|
| Pi → S3 | `M 350 -120` | velocidade esquerda e direita (−1000 a 1000) |
| Pi → S3 | `G P` | garra: P pegar, S soltar, C carregar, A abrir, F fechar |
| Pi → S3 | `B 2` | apitar 2 vezes |
| Pi → S3 | `Z` | zerar o ângulo do giroscópio |
| S3 → Pi | `S ...` (a cada 20 ms) | barra (8 valores), cores (chão e frente), lasers, ultrassom, ângulos, bateria, botão, microchave, cobre |

**Regra de segurança no S3:** se passar **300 ms** sem nenhum comando do Pi, pare os motores. O Pi manda pelo menos um `M` a cada 100 ms, mesmo parado (`M 0 0`). Teste puxando o cabo com o robô no apoio.

## 4. Visão: como começar

- `Picamera2` com um stream pequeno (320 x 240, formato YUV420 ou RGB888) a 30 quadros/s ou mais. Converta para HSV só a região que interessa.
- **Linha:** limiar no brilho (V do HSV), máscara da parte de baixo da imagem (frente do robô), centro da linha em 3 faixas horizontais.
- **Cores (verde, vermelho, prata):** limiares em HSV **calibrados na arena**. Guarde os limiares num arquivo e tenha uma rotina de calibração pelo botão.
- **Vítimas:** preta = contorno escuro redondo (`cv2.findContours` + circularidade); prata = contorno redondo com brilho forte. `cv2.HoughCircles` ajuda, mas é mais lento: meça.
- **Lente de 160°:** a imagem é curva nas bordas. Para seguir linha dá para usar como está. Para medir posição na sala, calibre a lente uma vez (`cv2.fisheye.calibrate` com um tabuleiro de xadrez impresso) e guarde os parâmetros.
- **Meça o tempo** de cada etapa (`time.perf_counter()`). O quadro inteiro tem que ficar abaixo de ~40 ms.
- **Reconhecimento é de vocês:** OpenCV com regras que vocês escreveram. Não use modelo treinado por outras pessoas (regra de autoria, p. 8, e de câmera sem reconhecimento pronto, p. 13).

## 5. Testes por peça (fase 0)

| Teste | Onde | O que conferir |
|---|---|---|
| `teste_camera.py` | Pi | imagem ao vivo por SSH (salve quadros em arquivo), 30 quadros/s |
| `teste_serial.py` | Pi | recebe as linhas `S` do S3 e manda `M` |
| `teste_parada` | S3 + Pi | puxar o USB para o robô em até 300 ms |
| `teste_cores.py` | Pi | limiares de verde, vermelho, preto e prata na luz da sala |
| `teste_vitimas.py` | Pi | acha bola preta e prata a 20, 50 e 80 cm |
| os testes do Robô 3 | S3 | motores, barra, cores, lasers, garra |
