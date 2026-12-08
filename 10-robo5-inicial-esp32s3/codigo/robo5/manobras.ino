// ------------------------------------------------------------------ estratégia e manobras
// Ordem de prioridade a cada passo: vermelho > obstáculo > cruzamento com verde >
// linha perdida (curva fechada ou gap) > seguir a linha com PD.
//
// Geometria que as manobras usam (CAD, mm a partir do eixo das rodas):
//   fileira dos TCRT 37,5 à frente; TCS 20,7 à frente (17 atrás dos TCRT), em x = ±22;
//   roda boba girando em volta de y = 90 (encosta no chão em ~81 andando para a frente);
//   face do ultrassom da frente ~97 à frente; ultrassom do lado 46 à frente, olhando
//   para a direita. Tudo gira dentro de 110 mm do eixo (a ponta da base que segura a
//   roda boba). A versão com patim (TCRT a 62, TCS a 45, raio de 99 mm) tem o programa
//   dela em versao-patim/codigo/robo5_patim.

const float D_TCRT_EIXO = 37.5f;
const float D_TCS_EIXO = 20.7f;

float base_atual() {
  if (inclinacao > RAMPA_GRAUS) return VEL_SUBIDA;
  if (inclinacao < -RAMPA_GRAUS) return VEL_DESCIDA;
  return VEL_BASE;
}

void passo_seguir() {
  ler_linha();
  registrar_rumo();

  // 1) vermelho: faixa de chegada (os dois TCS ou um deles por 2 leituras seguidas)
  if (vendo_vermelho()) {
    chegada();
    return;
  }
  // 2) obstáculo na frente (só no plano: na rampa o ultrassom pode ver o chão)
  if (dist_frente > 0 && dist_frente < DIST_OBSTACULO_MM && fabsf(inclinacao) < RAMPA_GRAUS) {
    desviar_obstaculo();
    return;
  }
  // 2b) lombada, começo e fim de rampa: o robô balança, os TCRT mudam de altura e leem
  // "preto" onde não tem linha (na lombada da semente 3 do simulador o erro foi a -0,6 e o
  // robô girou 75° em cima dela). Enquanto o giro em X passar de GIRO_BALANCO (e mais
  // 150 ms), segue reto no rumo de antes de a arfagem mexer (rumo_pre_balanco, gravado em
  // ler_linha): na crista da rampa o robô chega a torcer 10° antes de o balanço disparar.
  static bool travado = false;
  static float rumo_trava = 0;
  if (balancando()) {
    if (!travado) rumo_trava = rumo_pre_balanco;
    travado = true;
    float c = 0.015f * (rumo_trava - rumo);
    float b = base_atual();
    motores(b - c, b + c);
    return;
  } else if (travado) {
    travado = false;
    erro = erro_ant = erro_valido = 0;
  }
  // 3) cruzamento: a ponta e o meio da fileira no preto ao mesmo tempo
  bool cruz = (ir_p[0] && ir_p[2]) || (ir_p[4] && ir_p[2]) || ir_npretos >= 4;
  if (cruz) {
    bool ve = verde_recente(0), vd = verde_recente(1);
    if (ve || vd) {
      cruzamento_verde(ve, vd);
      return;
    }
  }
  // 4) linha perdida (todos no branco por 3 leituras)
  static int brancos = 0;
  brancos = (ir_npretos == 0 && ir_n[0] + ir_n[1] + ir_n[2] + ir_n[3] + ir_n[4] < 0.6f) ? brancos + 1 : 0;
  if (brancos >= 3) {
    if (inclinado()) {                 // em cima da lombada: segue reto, não procura
      static float rumo_incl = 0;
      static unsigned long t_incl = 0;
      // começo de um trecho inclinado: rumo de antes de balançar (simulador, semente 5: na
      // crista da rampa o robô torceu 10°, seguiu reto torto e desceu a rampa 78 mm fora)
      if (millis() - t_incl > 100) rumo_incl = rumo_pre_balanco;
      t_incl = millis();
      float c = 0.015f * (rumo_incl - rumo);
      motores(base_atual() - c, base_atual() + c);
      return;
    }
    brancos = 0;
    if (!linha_limpa) {                // sumiu antes de a linha aparecer limpa depois de balançar
      linha_perdida_incerta(rumo_pre_balanco, erro);
      return;
    }
    linha_perdida();
    return;
  }
  // 5) segue
  seguir_pd(base_atual());
}

// ---------------------------------------------------------------- movimentos básicos
// anda em linha reta (giroscópio segura o rumo) até percorrer mm ou a condição parar
// devolve true se parou pela condição
bool andar_reto(float mm, float vel, float rumo_alvo, bool (*parar)()) {
  float o0 = odo_mm;
  unsigned long t0 = millis();
  unsigned long limite = 800 + (unsigned long)(fabsf(mm) / (fabsf(vel) * MM_S_POR_UNIDADE) * 2500.0f);
  while (fabsf(odo_mm - o0) < fabsf(mm) && millis() - t0 < limite) {
    tick();
    ler_linha();
    if (parar && parar()) return true;
    float c = imu_ok ? 0.015f * (rumo_alvo - rumo) : 0.0f;   // + = corrigir para a esquerda
    motores(vel - c, vel + c);
    delay(1);
  }
  return false;
}

// pivô até o rumo alvo (graus absolutos); se procurar_linha, para quando o sensor do
// meio achar a linha depois de ter girado pelo menos min_graus.
// O rumo é a integral do giroscópio, contínuo (passa de 360 sem voltar a 0): a conta é
// alvo - rumo direto, e o robô gira PARA O LADO PEDIDO, mesmo que seja o caminho longo.
bool girar_ate(float alvo, bool procurar_linha, float min_graus) {
  float r0 = rumo;
  unsigned long t0 = millis();
  while (millis() - t0 < 4000) {
    tick();
    ler_linha();
    float falta = alvo - rumo;
    if (procurar_linha && fabsf(rumo - r0) >= min_graus && ir_p[2]) { frear(); return true; }
    if (fabsf(falta) < 2.0f) break;
    float v = VEL_GIRO * (fabsf(falta) < 25.0f ? 0.6f : 1.0f);
    float s = falta > 0 ? 1.0f : -1.0f;
    motores(-s * v, s * v);
    delay(1);
  }
  frear();
  esperar_ms(60);
  return false;
}

bool achou_linha() { return ir_npretos >= 1; }
// Faixa de chegada: atravessa o ladrilho inteiro (p. 37), então os DOIS TCS (44 mm um do
// outro) passam por ela quase juntos. O marcador de checkpoint é um disco LARANJA de 30 mm
// (p. 46) que o TCS lê como vermelho (no simulador: r 0,66 g 0,23 b 0,11 do branco, contra
// r 0,42 g 0,12 b 0,08 do vermelho), mas ele só cabe embaixo de UM sensor.
// Vale: os dois viram vermelho nos últimos 40 mm e 400 ms (o tempo conta no pivô, em que o
// odômetro não anda). Com um TCS só funcionando, vale o que funciona.
bool vendo_vermelho() {
  int n = 0;
  for (int k = 0; k < 2; k++) {
    if (!tcs_ok[k]) continue;
    if (odo_mm - odo_vermelho[k] > 40.0f || millis() - t_vermelho[k] > 400) return false;
    n++;
  }
  return n > 0;
}
bool achou_linha_ou_vermelho() { return achou_linha() || vendo_vermelho(); }
bool achou_linha_cheia() { return ir_npretos >= 3 && !balancando() && !inclinado(); }
bool tcs_na_linha() { return (cor[0] == COR_PRETO || cor[1] == COR_PRETO) && !balancando(); }
bool nunca() { return false; }

// ---------------------------------------------------------------- verde
// Decide na ENTRADA do cruzamento: nesse momento os TCS (17 mm atrás dos TCRT) estão em
// cima do quadrado verde (25 mm), que fica antes da linha cruzada. Verde depois do
// cruzamento só passa embaixo dos TCS quando os TCRT já saíram dele: não conta.
void cruzamento_verde(bool ve, bool vd) {
  float r0 = rumo, o0 = odo_mm;
  // confirma os dois lados: os TCS seguem em cima do quadrado (de 16,8 para 8,8 mm antes da
  // linha cruzada), ~4 leituras a mais; o verde DEPOIS do cruzamento continua longe
  andar_reto(CONFIRMA_VERDE_MM, VEL_BASE * 0.8f, r0, nunca);
  ve = ve || verde_recente(0);
  vd = vd || verde_recente(1);
  Serial.printf("CRUZAMENTO: verde %s%s\n", ve ? "ESQ " : "", vd ? "DIR" : "");
  // leva o eixo até o meio do cruzamento (TCRT D_TCRT_EIXO à frente + meia linha 9,5)
  andar_reto(D_TCRT_EIXO + 9.5f - (odo_mm - o0), VEL_BASE * 0.8f, r0, nunca);
  frear();
  esperar_ms(80);
  if (ve && vd) {                      // beco sem saída: meia-volta
    girar_ate(r0 + 180.0f, true, 150.0f);
  } else if (ve) {
    girar_ate(r0 + 120.0f, true, 60.0f);
  } else {
    girar_ate(r0 - 120.0f, true, 60.0f);
  }
  odo_verde[0] = odo_verde[1] = -1e9f;
  ignorar_verde_ate = odo_mm + 60.0f;  // não decide de novo no mesmo cruzamento
  erro = erro_ant = erro_valido = 0;
}

// ---------------------------------------------------------------- linha perdida
// Histórico do rumo a cada 10 mm andados (últimos 160 mm): separa curva de gap. O gap da
// regra fica numa reta; se o rumo mudou nos últimos 100 mm, a linha sumiu numa curva
// (canto agudo do zigue-zague: a fileira, D_TCRT_EIXO à frente do eixo, passa da quina com a
// linha ainda no meio e o erro não diz para que lado ela foi).
const int N_HIST = 16;
float hist_rumo[N_HIST];
int hist_n = 0;
float hist_odo = -1e9f;

void registrar_rumo() {
  if (fabsf(odo_mm - hist_odo) < 10.0f) return;
  hist_odo = odo_mm;
  for (int i = N_HIST - 1; i > 0; i--) hist_rumo[i] = hist_rumo[i - 1];
  hist_rumo[0] = rumo;
  if (hist_n < N_HIST) hist_n++;
}

// quanto o rumo mudou nos últimos mm (com sinal da maior mudança: + = virou à esquerda)
float giro_recente(float mm) {
  int n = min(hist_n, (int)(mm / 10.0f));
  float maior = 0;
  for (int i = 0; i < n; i++) {
    float d = rumo - hist_rumo[i];
    if (fabsf(d) > fabsf(maior)) maior = d;
  }
  return maior;
}

void linha_perdida() {
  float r0 = rumo;
  float giro = giro_recente(100.0f);
  if (fabsf(erro_valido) > 0.40f || fabsf(giro) > GIRO_CURVA_GRAUS) {
    // curva fechada: gira até 135° para o lado da linha (o canto do zigue-zague de teste
    // vira 116°; na quina a linha nova fica ATRÁS da fileira e o pivô traz a fileira até
    // ela). Se não achar, volta e procura até 120° para o outro lado. Sem lado pelo erro,
    // começa pelo lado contrário ao da última curva (zigue-zague alterna).
    float s;
    if (fabsf(erro_valido) > 0.40f) s = erro_valido < 0 ? 1.0f : -1.0f;   // erro < 0 = linha à esquerda
    else s = giro > 0 ? -1.0f : 1.0f;
    Serial.printf("CURVA: linha sumiu (erro %+.2f, girou %+.0f graus), procurando %s\n", erro_valido, giro,
                  s > 0 ? "a esquerda" : "a direita");
    erro_valido = 0;
    if (girar_ate(r0 + s * 135.0f, true, 10.0f)) return;
    if (girar_ate(r0 - s * 120.0f, true, 10.0f)) return;
    girar_ate(r0, false, 0);                       // não achou nada: trata como gap
    linha_perdida_gap(r0);
    return;
  }
  linha_perdida_gap(r0);
}

// A linha sumiu logo depois de balançar (lombada, rampa, gangorra), antes de reaparecer limpa:
// a última leitura pode ser a lombada branca perto demais dos TCRT, então ela não decide se
// foi curva. Procura reto até 150 mm (o maior gap do Nível 2, mais que uma lombada estreita),
// volta ao ponto e gira para os dois lados como na curva, começando pelo lado da última
// leitura. No simulador: depois da lombada a linha volta no trecho reto; depois da gangorra
// a curva vem logo em seguida e quem acha é o giro (reto 300 mm saía da arena).
void linha_perdida_incerta(float r0, float dica) {
  Serial.printf("Linha sumiu logo depois de balancar: reto 150 mm, depois procura girando (dica %+.2f)\n", dica);
  float o0 = odo_mm;
  if (andar_reto(150.0f, VEL_BASE * 0.8f, r0, achou_linha_ou_vermelho)) {
    if (vendo_vermelho()) chegada();
    return;
  }
  andar_reto(odo_mm - o0, -VEL_BASE * 0.8f, r0, nunca);
  float s = dica < 0 ? 1.0f : -1.0f;              // erro < 0 = linha à esquerda
  if (girar_ate(r0 + s * 135.0f, true, 10.0f)) return;
  if (girar_ate(r0 - s * 120.0f, true, 10.0f)) return;
  girar_ate(r0, false, 0);
  linha_perdida_gap(r0);
}

void linha_perdida_gap(float r0) {
  // gap: segue reto com o giroscópio até 300 mm (gap da regra é bem menor). A linha da
  // chegada acaba no meio da faixa vermelha: os TCRT perdem a linha 17 mm antes de os TCS
  // chegarem no vermelho, por isso aqui também se olha a cor.
  Serial.println("GAP? reto pelo giroscopio");
  if (andar_reto(300.0f, VEL_BASE * 0.8f, r0, achou_linha_ou_vermelho)) {
    if (vendo_vermelho()) chegada();
    return;
  }
  // não achou: volta e procura girando
  Serial.println("Nao achou depois do gap: voltando");
  andar_reto(300.0f, -VEL_BASE * 0.8f, r0, achou_linha);
  if (!girar_ate(r0 + 60.0f, true, 5.0f)) girar_ate(r0 - 60.0f, true, 5.0f);
}

// ---------------------------------------------------------------- obstáculo
// Contorna pela esquerda, com o obstáculo do lado DIREITO (onde está o 2º ultrassom).
bool lado_viu() { return dist_lado > 0 && dist_lado < 150; }
bool lado_livre() { return !(dist_lado > 0 && dist_lado < 200); }

void desviar_obstaculo() {
  float r0 = rumo;
  Serial.printf("OBSTACULO a %d mm: desviando pela esquerda\n", dist_frente);
  frear();
  esperar_ms(100);
  usar_lado = true;
  dist_lado = -1;
  girar_ate(r0 + 90.0f, false, 0);                           // 1) esquerda
  andar_reto(DESVIO_LADO_MM, VEL_BASE, r0 + 90.0f, nunca);   // 2) sai de lado
  girar_ate(r0, false, 0);                                   // 3) paralelo à linha
  // 4) anda até o ultrassom do lado ver o obstáculo e depois deixar de ver
  float o0 = odo_mm;
  bool viu = andar_reto(250.0f, VEL_BASE, r0, lado_viu);
  if (viu) andar_reto(300.0f, VEL_BASE, r0, lado_livre);
  float andou = odo_mm - o0;
  // o eixo passa o obstáculo: o ultrassom (46 mm à frente do eixo, feixe de ±15°) deixa de
  // ver ~27 mm depois da quina, e o robô precisa de meia largura (77) + 15 de folga além
  // dela para girar e voltar sem raspar: 77 + 15 + 46 - 27 = 111 -> 120 mm
  andar_reto(viu ? 120.0f : max(0.0f, 330.0f - andou), VEL_BASE, r0, nunca);
  usar_lado = false;
  girar_ate(r0 - 90.0f, false, 0);                           // 5) volta para a linha
  // A linha é confirmada pelos TCS (PRETO de verdade): pelos TCRT, o marcador laranja de
  // checkpoint também dava "linha" (o bloco sobe no disco, a fileira fica longe do chão e
  // escurece). O disco é laranja e um TCS levantado continua lendo claro.
  bool por_tcs = tcs_ok[0] || tcs_ok[1];
  for (int tentativa = 0; tentativa < 2; tentativa++) {
    andar_reto(DESVIO_LADO_MM + 150.0f, VEL_BASE * 0.8f, r0 - 90.0f, por_tcs ? tcs_na_linha : achou_linha_cheia);
    andar_reto(por_tcs ? D_TCS_EIXO : D_TCRT_EIXO, VEL_BASE * 0.8f, r0 - 90.0f, nunca);   // eixo em cima da linha
    if (girar_ate(r0 + 20.0f, true, 45.0f)) break;           // 6) alinha com a linha
    // girou e não achou: o "preto" era falso (no simulador, o marcador laranja de checkpoint
    // no canto do ladrilho: o robô passa por cima e a frente levanta). Aponta de novo para a
    // linha e continua procurando.
    Serial.println("Desvio: nao achou a linha ao alinhar, procurando de novo");
    girar_ate(r0 - 90.0f, false, 0);
  }
  dist_frente = -1;
  erro = erro_ant = erro_valido = 0;
  ignorar_verde_ate = odo_mm + 60.0f;
}

// ---------------------------------------------------------------- chegada
void chegada() {
  Serial.println("VERMELHO: chegada");
  andar_reto(CHEGADA_AVANCO_MM, VEL_BASE * 0.6f, rumo, nunca);
  frear();
  estado = FIM;
}
