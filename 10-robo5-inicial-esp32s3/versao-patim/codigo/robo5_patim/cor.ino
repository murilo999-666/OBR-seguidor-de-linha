// ------------------------------------------------------------------ cor (2 TCS34725)
// Os dois têm o mesmo endereço (0x29), por isso cada um fica num barramento I2C
// (Wire e Wire1). Leitura direta dos registradores (datasheet ams TCS3472):
//   comando = 0x80 | registrador (0xA0 = lê vários em sequência);
//   ENABLE 0x00 (PON, AEN), ATIME 0x01, CONTROL 0x0F (ganho), ID 0x12, STATUS 0x13,
//   CDATA..BDATA 0x14..0x1B.
// Ciclo = 2,4 ms de preparação + 6 x 2,4 ms de integração = 16,8 ms (o robô anda ~3 mm).
// A cor sai das proporções R/C, G/C, B/C (não depende tanto da luz) e do brilho em
// relação ao branco medido no INICIAR.

const uint8_t TCS_END = 0x29;
const uint8_t TCS_ATIME = 256 - 6;   // 6 ciclos de 2,4 ms
const uint8_t TCS_GANHO = 0x01;      // 4x

bool tcs_escrever(TwoWire &w, uint8_t reg, uint8_t v) {
  w.beginTransmission(TCS_END);
  w.write(0x80 | reg);
  w.write(v);
  return w.endTransmission() == 0;
}

bool iniciar_tcs(TwoWire &w) {
  w.beginTransmission(TCS_END);
  w.write(0x80 | 0x12);
  if (w.endTransmission() != 0) return false;
  if (w.requestFrom(TCS_END, (uint8_t)1) != 1) return false;
  uint8_t id = w.read();
  if (id != 0x44 && id != 0x4D) return false;     // 0x44 = TCS34721/25, 0x4D = TCS34723/27
  tcs_escrever(w, 0x01, TCS_ATIME);
  tcs_escrever(w, 0x0F, TCS_GANHO);
  tcs_escrever(w, 0x00, 0x01);                    // PON
  delay(3);
  tcs_escrever(w, 0x00, 0x03);                    // PON + AEN
  return true;
}

bool tcs_ler(TwoWire &w, int k) {
  w.beginTransmission(TCS_END);
  w.write(0xA0 | 0x14);
  if (w.endTransmission() != 0) return false;
  if (w.requestFrom(TCS_END, (uint8_t)8) != 8) return false;
  uint8_t b[8];
  for (int i = 0; i < 8; i++) b[i] = w.read();
  tcs_c[k] = b[0] | (b[1] << 8);
  tcs_r[k] = b[2] | (b[3] << 8);
  tcs_g[k] = b[4] | (b[5] << 8);
  tcs_b[k] = b[6] | (b[7] << 8);
  return true;
}

// Balanço de branco: cada canal é dividido pelo mesmo canal medido no branco do INICIAR.
// Assim o branco vira (1, 1, 1), o preto fica perto de (0, 0, 0) e o CINZA (borda da
// linha, metade preto e metade branco) continua com os três canais iguais. Só o verde
// tem o G bem maior que R e B; só o vermelho tem o R bem maior que G e B.
float cor_r[2], cor_g[2], cor_b[2], cor_brilho[2];

Cor classificar(int k) {
  float r = tcs_r[k] / (float)tcs_branco_r[k];
  float g = tcs_g[k] / (float)tcs_branco_g[k];
  float b = tcs_b[k] / (float)tcs_branco_b[k];
  float brilho = tcs_c[k] / (float)tcs_branco_c[k];
  cor_r[k] = r; cor_g[k] = g; cor_b[k] = b; cor_brilho[k] = brilho;
  float m = max(r, max(g, b));
  // as cores vêm antes do preto: o verde da pista é escuro (brilho ~0,2 a 0,35)
  if (g == m && g > 0.12f && g > 1.5f * r && g > 1.3f * b && brilho < 0.80f) return COR_VERDE;
  if (r == m && r > 0.12f && r > 1.8f * g && r > 1.8f * b && brilho < 0.90f) return COR_VERMELHO;
  if (brilho < 0.20f) return COR_PRETO;
  if (brilho > 0.70f) return COR_BRANCO;
  return COR_OUTRA;
}

void atualizar_cores() {
  static unsigned long t = 0;
  if (millis() - t < 17) return;      // um ciclo do sensor
  t = millis();
  for (int k = 0; k < 2; k++) {
    if (!tcs_ok[k]) continue;
    if (!tcs_ler(k == 0 ? Wire : Wire1, k)) continue;
    Cor c = classificar(k);
    if (DEPURAR_COR && c != cor[k] && c != COR_BRANCO)
      Serial.printf("cor %s: %s r%.2f g%.2f b%.2f brilho %.2f\n", k ? "dir" : "esq", NOME_COR[c], cor_r[k], cor_g[k],
                    cor_b[k], cor_brilho[k]);
    cor[k] = c;
    if (cor[k] == COR_VERDE) odo_verde[k] = odo_mm;
    // vermelho em 2 leituras seguidas: guarda onde (odômetro) e quando (relógio) foi
    if (c == COR_VERMELHO) {
      if (++verm_seguidos[k] >= 2) { odo_vermelho[k] = odo_mm; t_vermelho[k] = millis(); }
    } else {
      verm_seguidos[k] = 0;
    }
  }
}

void referencia_branco_cor() {
  esperar_ms(40);                     // 2 ciclos completos
  for (int k = 0; k < 2; k++) {
    if (!tcs_ok[k]) continue;
    tcs_branco_c[k] = max((int)tcs_c[k], 1);
    tcs_branco_r[k] = max((int)tcs_r[k], 1);
    tcs_branco_g[k] = max((int)tcs_g[k], 1);
    tcs_branco_b[k] = max((int)tcs_b[k], 1);
  }
  Serial.printf("Branco dos TCS: C %u (R %u G %u B %u) / C %u (R %u G %u B %u)\n", tcs_c[0], tcs_r[0], tcs_g[0], tcs_b[0],
                tcs_c[1], tcs_r[1], tcs_g[1], tcs_b[1]);
}

bool verde_recente(int k) {
  return odo_mm > ignorar_verde_ate && (odo_mm - odo_verde[k]) < JANELA_VERDE_MM;
}
