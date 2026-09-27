"""Pinos das placas de controle, na ordem física (de cima para baixo), para os
diagramas de ligação.

As placas são desenhadas em pé: antena (ou USB do Uno) em cima.
  - Arduino Uno R3: barra de alimentação/analógicos à esquerda, digitais à direita.
  - ESP32 DevKit V1 (DOIT, 30 pinos): ordem da placa, USB embaixo. Fileiras a
    25,4 mm (1,0"), conferido no footprint corrigido do fórum do KiCad.
  - ESP32-S3-DevKitC-1 v1.1: J1 à esquerda e J3 à direita (guia oficial da
    Espressif). GPIO 35, 36 e 37 são da PSRAM nas placas N16R8/N8R8: não usar.
"""
from __future__ import annotations

PLACAS = {
    "uno": {
        "nome": "Arduino Uno R3",
        "esquerda": ["IOREF", "RESET", "3V3", "5V", "GND", "GND", "VIN", "A0", "A1", "A2", "A3", "A4", "A5"],
        "direita": ["SCL", "SDA", "AREF", "GND", "D13", "D12", "D11", "D10", "D9", "D8", "D7", "D6", "D5",
                    "D4", "D3", "D2", "D1", "D0"],
        "apelidos": {"A4": "A4/SDA", "A5": "A5/SCL", "D11": "D11~", "D10": "D10~", "D9": "D9~", "D6": "D6~",
                     "D5": "D5~", "D3": "D3~", "D1": "D1/TX", "D0": "D0/RX"},
        "alimentacao": {"5V": "5V", "3V3": "3V3", "GND": "GND", "VIN": "VBAT"},
    },
    "esp32": {
        "nome": "ESP32 DevKit V1 (30 pinos)",
        "esquerda": ["EN", "36", "39", "34", "35", "32", "33", "25", "26", "27", "14", "12", "13", "GND", "VIN"],
        "direita": ["23", "22", "1", "3", "21", "19", "18", "5", "17", "16", "4", "2", "15", "GND", "3V3"],
        "apelidos": {"36": "VP/36", "39": "VN/39", "1": "TX0/1", "3": "RX0/3", "17": "TX2/17", "16": "RX2/16"},
        "alimentacao": {"3V3": "3V3", "GND": "GND", "VIN": "5V"},
    },
    "esp32s3": {
        "nome": "ESP32-S3-DevKitC-1",
        "esquerda": ["3V3", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18", "8", "3", "46", "9", "10",
                     "11", "12", "13", "14", "5V", "GND"],
        "direita": ["GND", "43", "44", "1", "2", "42", "41", "40", "39", "38", "37", "36", "35", "0", "45", "48",
                    "47", "21", "20", "19", "GND", "GND"],
        "apelidos": {"43": "TX/43", "44": "RX/44"},
        "alimentacao": {"3V3": "3V3", "GND": "GND", "5V": "5V"},
    },
}


def normalizar(pino):
    """'GPIO25' -> '25'; 'D5' fica 'D5'."""
    p = str(pino).strip().upper()
    if p.startswith("GPIO"):
        return p[4:]
    return p


def posicao(placa, pino):
    """(lado, índice) do pino na placa, ou None."""
    p = normalizar(pino)
    for lado in ("esquerda", "direita"):
        for i, nome in enumerate(PLACAS[placa][lado]):
            if nome.upper() == p:
                return lado, i
    return None


def rotulo(placa, nome):
    return PLACAS[placa]["apelidos"].get(nome, nome)
