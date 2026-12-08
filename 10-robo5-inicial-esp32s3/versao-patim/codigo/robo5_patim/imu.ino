// ------------------------------------------------------------------ IMU (MPU6050, 0x68 no Wire)
// Registradores (InvenSense RM-MPU-6000A): PWR_MGMT_1 0x6B, SMPLRT_DIV 0x19,
// CONFIG 0x1A (filtro), GYRO_CONFIG 0x1B, ACCEL_CONFIG 0x1C, dados a partir de 0x3B.
// O MPU fica deitado na placa com X para a direita e Y para a frente do robô:
//   rumo        = integral do giro em Z (+ = virou para a esquerda);
//   inclinação  = filtro complementar entre o giro em X e o ângulo da gravidade.

const uint8_t MPU_END = 0x68;

void mpu_escrever(uint8_t reg, uint8_t v) {
  Wire.beginTransmission(MPU_END);
  Wire.write(reg);
  Wire.write(v);
  Wire.endTransmission();
}

bool iniciar_imu() {
  Wire.beginTransmission(MPU_END);
  Wire.write(0x75);                   // WHO_AM_I
  if (Wire.endTransmission() != 0) return false;
  if (Wire.requestFrom(MPU_END, (uint8_t)1) != 1) return false;
  uint8_t id = Wire.read();
  if (id != 0x68 && id != 0x70 && id != 0x72) return false;   // clones às vezes respondem 0x70/0x72
  mpu_escrever(0x6B, 0x01);           // acorda, relógio do giroscópio X
  delay(10);
  mpu_escrever(0x19, 0x00);           // 1 kHz
  mpu_escrever(0x1A, 0x03);           // filtro de 44 Hz
  mpu_escrever(0x1B, 0x08);           // ±500 °/s -> 65,5 por °/s
  mpu_escrever(0x1C, 0x00);           // ±2 g -> 16384 por g
  return true;
}

bool mpu_ler(float &ax, float &ay, float &az, float &gx, float &gz) {
  Wire.beginTransmission(MPU_END);
  Wire.write(0x3B);
  if (Wire.endTransmission(false) != 0) return false;
  if (Wire.requestFrom(MPU_END, (uint8_t)14) != 14) return false;
  int16_t v[7];
  for (int i = 0; i < 7; i++) v[i] = (Wire.read() << 8) | Wire.read();
  ax = v[0] / 16384.0f; ay = v[1] / 16384.0f; az = v[2] / 16384.0f;
  gx = v[4] / 65.5f;    gz = v[6] / 65.5f;
  return true;
}

void calibrar_imu() {                 // robô PARADO: média do giro = viés
  if (!imu_ok) return;
  float sx = 0, sz = 0, ax, ay, az, gx, gz;
  int n = 0;
  for (int i = 0; i < 300; i++) {
    if (mpu_ler(ax, ay, az, gx, gz)) { sx += gx; sz += gz; n++; }
    delay(1);
  }
  if (n) { vies_gx = sx / n; vies_gz = sz / n; }
  if (mpu_ler(ax, ay, az, gx, gz)) inclinacao = atan2f(ay, az) * 57.2958f;
}

void atualizar_imu(float dt) {
  if (!imu_ok) return;
  float ax, ay, az, gx, gz;
  if (!mpu_ler(ax, ay, az, gx, gz)) return;
  gz -= vies_gz;
  gx -= vies_gx;
  if (fabsf(gz) > 0.4f) rumo += gz * dt;           // zona morta corta a deriva parado
  imu_ax = ax; imu_ay = ay; imu_az = az; imu_gx = gx;
  float ang_acc = atan2f(ay, az) * 57.2958f;
  inclinacao = 0.98f * (inclinacao + gx * dt) + 0.02f * ang_acc;
  if (fabsf(gx) > GIRO_BALANCO) t_balanco = millis();
  // arfagem relativa: integral do giro em X que "esquece" em ~0,4 s. Mostra o robô
  // inclinado em relação ao chão de agora há pouco (lombada, borda de rampa), sem o erro
  // do acelerômetro quando o robô freia ou acelera.
  arfagem = arfagem * (1.0f - dt / 0.4f) + gx * dt;
}

// O robô está balançando (lombada, borda de rampa, marcador de checkpoint no chão)?
// Nesse instante os TCRT mudam de altura e leem "preto" onde não tem linha.
bool balancando() { return imu_ok && millis() - t_balanco < 150; }

// Inclinado em relação ao chão (no simulador: lombada 4 a 15°, plano abaixo de 2,5°).
// Enquanto inclinado, linha sumida NÃO é curva nem gap: é a lombada mexendo nos TCRT.
bool inclinado() { return imu_ok && fabsf(arfagem) > ARFAGEM_LIM; }

// Qualquer começo de balanço, até o lento (o nariz subindo devagar num degrau): a leitura dos
// TCRT já não diz para que lado a linha está (linha.ino).
bool arfagem_mexeu() { return balancando() || (imu_ok && fabsf(arfagem) > ARFAGEM_LINHA); }

// diferença a - b em graus, entre -180 e 180
float dif_angulo(float a, float b) {
  float d = fmodf(a - b + 540.0f, 360.0f) - 180.0f;
  return d;
}
