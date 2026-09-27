"""Gera, para cada robô, a parte elétrica e os documentos derivados.

    python gerar_documentos.py            os 4 robôs
    python gerar_documentos.py 2          só o robô 2

Lê  <robô>/especificacao.py  e  <robô>/3d/conferencia.json (rode o gerador 3D antes)
Escreve
    <robô>/eletrica/esquema_ligacoes.svg   placa + periféricos, pino a pino
    <robô>/eletrica/alimentacao.svg        bateria -> chave -> reguladores -> cargas
    <robô>/eletrica/placa_ilhada.svg       (robôs 2, 3 e 4)
    <robô>/eletrica/arquitetura.svg        (robô 4: Pi + ESP32-S3 + câmera)
    <robô>/eletrica/PINOS.md               tabela de pinos
    <robô>/LISTA_DE_MATERIAIS.md e lista_de_materiais.csv
    <robô>/CALCULOS.md                     memória de cálculo (fórmula, números, fonte)
"""
from __future__ import annotations

import csv
import importlib.util
import json
import math
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)

from eletrica import desenhos as D        # noqa: E402
from eletrica.placas import PLACAS, posicao, rotulo  # noqa: E402

ROBOS = {1: "01-robo1-garantia-arduino", 2: "02-robo2-intermediario-esp32",
         3: "03-robo3-avancado-esp32s3", 4: "04-robo4-visao-raspberry-pi"}
G = 9.81
ORIGEM = {"kit": "kit do governo / escola", "lista": "lista de compras da escola", "comprar": "comprar",
          "tem": "vocês já têm", "tem 1": "vocês têm 1, falta 1", "opcional": "opcional"}


def carregar(pasta):
    caminho = os.path.join(RAIZ, pasta, "especificacao.py")
    sp = importlib.util.spec_from_file_location(f"esp_{pasta[:2]}", caminho)
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    conf = {}
    cj = os.path.join(RAIZ, pasta, "3d", "conferencia.json")
    if os.path.exists(cj):
        with open(cj, encoding="utf-8") as f:
            conf = json.load(f)
    return mod, conf


def br(x, casas=1):
    """Número no formato brasileiro."""
    if x is None:
        return "-"
    s = f"{x:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def dinheiro(x):
    return "-" if x is None else "R$ " + br(x, 2)


# ------------------------------------------------------------------ pinos
def pinos_md(esp):
    placa = PLACAS[esp.PLACA]
    linhas = [f"# Pinos do {esp.NOME}", "",
              f"Placa: **{placa['nome']}**. Arquivo gerado a partir de `especificacao.py` "
              "(mude lá e rode `05-comum/gerar_documentos.py`).", "",
              "Desenho: [esquema_ligacoes.svg](esquema_ligacoes.svg) · alimentação: "
              "[alimentacao.svg](alimentacao.svg)", "",
              "## Por pino da placa", "", "| Pino da placa | Componente | Pino do componente | Observação |",
              "|---|---|---|---|"]
    usos = []
    for p in esp.PERIFERICOS:
        for pin in p["pinos"]:
            pos = posicao(esp.PLACA, pin[1]) if pin[1] not in D.REDES and not str(pin[1]).startswith("@") else None
            if pos:
                lado, i = pos
                nota = pin[2] if len(pin) > 2 else ""
                if len(pin) > 3 and pin[3]:
                    # "1k/2k2" é divisor de tensão; um valor só é resistor em série
                    tipo = "divisor" if "/" in str(pin[3]) else "resistor em série de"
                    if not (tipo.startswith("resistor") and "série" in nota):
                        nota = (nota + " · " if nota else "") + f"{tipo} {pin[3]}"
                usos.append((lado, i, placa[lado][i], p["nome"], pin[0], nota))
    usos.sort(key=lambda u: (0 if u[0] == "esquerda" else 1, u[1]))
    for lado, i, nome, comp, pino, nota in usos:
        prefixo = "" if esp.PLACA == "uno" else "GPIO "
        linhas.append(f"| {prefixo}{rotulo(esp.PLACA, nome)} | {comp} | {pino} | {nota} |")
    usados = {(u[0], u[1]) for u in usos}
    livres = [rotulo(esp.PLACA, n) for lado in ("esquerda", "direita") for i, n in enumerate(placa[lado])
              if (lado, i) not in usados and n not in placa["alimentacao"] and n not in ("EN", "RST", "RESET",
                                                                                     "IOREF", "AREF")]
    linhas += ["", f"Pinos livres: {', '.join(livres) if livres else 'nenhum'}.", "",
               "## Alimentação de cada componente", "", "| Componente | Pino | Liga em |", "|---|---|---|"]
    for p in esp.PERIFERICOS:
        for pin in p["pinos"]:
            if pin[1] in D.REDES:
                desc = esp.DESCRICAO_REDES.get(pin[1], "terra comum" if pin[1] == "GND" else "")
                linhas.append(f"| {p['nome']} | {pin[0]} | {D.REDES[pin[1]][1]}" + (f" ({desc})" if desc else "") + " |")
            elif str(pin[1]).startswith("@"):
                linhas.append(f"| {p['nome']} | {pin[0]} | {pin[1][1:]} |")
    linhas += ["", "## Cuidados", ""] + [f"- {n}" for n in esp.NOTAS_ESQUEMA] + [""]
    return "\n".join(linhas)


# ------------------------------------------------------- lista de materiais
def materiais(esp):
    linhas = [f"# Lista de materiais do {esp.NOME}", "",
              "Gerada a partir de `especificacao.py`. Preço é estimativa de set/2026 para planejar: confira no "
              "dia da compra. \"Origem\" diz de onde a peça vem.", ""]
    grupos = {}
    for g, item, qtd, origem, preco, obs in esp.MATERIAIS:
        grupos.setdefault(g, []).append((item, qtd, origem, preco, obs))
    total_comprar, total_opcional = 0.0, 0.0
    for g, itens in grupos.items():
        linhas += [f"## {g}", "", "| Item | Qtd | Origem | Preço unit. (estim.) | Observação |", "|---|---|---|---|---|"]
        for item, qtd, origem, preco, obs in itens:
            q = br(qtd, 2).rstrip("0").rstrip(",") if isinstance(qtd, float) and qtd < 1 else str(qtd)
            if isinstance(qtd, float) and qtd < 1:
                q = f"{int(round(qtd * 1000))} g"
            linhas.append(f"| {item} | {q} | {ORIGEM.get(origem, origem)} | {dinheiro(preco)} | {obs} |")
            if preco is not None:
                custo = preco * (1 if origem == "tem 1" else qtd)
                if origem in ("comprar", "tem 1"):
                    total_comprar += custo
                elif origem == "opcional":
                    total_opcional += custo
        linhas.append("")
    linhas += ["## Quanto sai", "",
               f"- **Para comprar agora:** {dinheiro(total_comprar)} (itens marcados \"comprar\"; o que vier da escola "
               "ou do kit não entra na conta)."]
    if total_opcional:
        linhas.append(f"- **Opcional:** {dinheiro(total_opcional)}.")
    lim = getattr(esp, "ORCAMENTO_LIMITE", None)
    if lim:
        emprestar = [(i, p * (1 if o == "tem 1" else q)) for g, i, q, o, p, obs in esp.MATERIAIS
                     if p is not None and o in ("comprar", "tem 1") and "ou pegar" in obs.lower()]
        nomes = ", ".join(i.split(" (")[0] for i, _ in emprestar)
        abat = sum(v for _, v in emprestar)
        situacao = "passa do teto" if total_comprar > lim else "cabe no teto"
        linhas.append(f"- **Teto de vocês:** {dinheiro(lim)}: comprando tudo, {situacao}. Pegando da escola o que "
                      f"está marcado \"ou pegar\" ({nomes}), a compra cai para {dinheiro(total_comprar - abat)}.")
    base = getattr(esp, "R3", None)
    if base is not None:
        total_base = sum(p * (1 if o == "tem 1" else q) for g, i, q, o, p, obs in base.MATERIAIS
                         if p is not None and o in ("comprar", "tem 1"))
        linhas.append(f"- **A mais em relação ao Robô 3:** {dinheiro(total_comprar - total_base)} (quem já montou o "
                      "Robô 3 compra só o Pi, a câmera, o step-down de 5 A, a LiPo maior e os cabos). Com um Pi 4 "
                      "emprestado da escola, tire o preço do Pi 5 dessa conta.")
    linhas.append("")
    return "\n".join(linhas), total_comprar


def materiais_csv(esp, caminho):
    with open(caminho, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["grupo", "item", "quantidade", "origem", "preco_unitario_estimado_RS", "observacao"])
        for g, item, qtd, origem, preco, obs in esp.MATERIAIS:
            w.writerow([g, item, qtd, ORIGEM.get(origem, origem), "" if preco is None else br(preco, 2), obs])


# --------------------------------------------------------------- cálculos
def calculos_md(esp, conf):
    c = esp.CALC
    m_g = conf.get("massa_estimada_g", 500.0)
    m = m_g / 1000.0
    mot, drv, bat = c["motor"], c["driver"], c["bateria"]
    r = c["roda_mm"] / 2000.0
    n = mot["n"]
    L = [f"# Memória de cálculo do {esp.NOME}", "",
         "Contas que decidem o projeto, com fórmula, números e fonte. Refaça com as medidas do robô montado "
         "(massa na balança, tensão da bateria no multímetro). Gerado por `05-comum/gerar_documentos.py`.", ""]

    # 1. dados
    L += ["## 1. Dados de entrada", "", "| Grandeza | Valor | Fonte |", "|---|---|---|",
          f"| Massa do robô | {br(m_g, 0)} g | estimada pelo CAD (impressas pelo volume, compradas pelo catálogo) |",
          f"| Motor | {mot['nome']}: {br(mot['rpm_vazio'], 0)} rpm e {br(mot['torque_trav_kgfcm'], 1)} kgf.cm travado a "
          f"{br(mot['v_nom'], 0)} V | {mot['fonte']} |",
          f"| Motores | {n} | projeto |",
          f"| Roda | Ø {br(c['roda_mm'], 0)} mm | anúncio / kit |",
          f"| Driver | {drv['nome']} | {drv['fonte']} |",
          f"| Bateria | {bat['nome']}: {br(bat['v_cheia'])} V cheia, {br(bat['v_nom'])} V nominal, "
          f"{br(bat['v_vazia'])} V vazia | química Li-ion/LiPo |", ""]

    # 2. tensão no motor
    if drv["tipo"] == "bipolar":
        v_mot = bat["v_nom"] - drv["queda_v"]
        v_mot_vazia = bat["v_vazia"] - drv["queda_v"]
        L += ["## 2. Tensão que chega no motor", "",
              f"A {drv['nome']} é bipolar: come uma tensão quase fixa (~{br(drv['queda_v'])} V), não uma fração.", "",
              f"- Bateria nominal: {br(bat['v_nom'])} − {br(drv['queda_v'])} = **{br(v_mot)} V** no motor (PWM 100 %).",
              f"- Bateria no fim: {br(bat['v_vazia'])} − {br(drv['queda_v'])} = **{br(v_mot_vazia)} V**.",
              f"- O motor é de {br(mot['v_nom'], 0)} V: a queda da ponte deixa ele abaixo do nominal, então aqui o "
              "PWM pode ir a 100 %.",
              "- Compensação de bateria certa para este driver: `duty = duty_ref × (V_ref − V_queda) / (V_bat − V_queda)` "
              "(a forma `V_ref / V_bat` erra justamente quando a bateria cai).", ""]
        duty_max = 1.0
    else:
        duty_max = mot["v_nom"] / bat["v_cheia"]
        v_mot = min(bat["v_nom"], mot["v_nom"])
        v_mot_vazia = bat["v_vazia"]
        L += ["## 2. Tensão que chega no motor", "",
              f"A {drv['nome']} usa MOSFET: perde pouco ({br(drv['r_on'], 2)} Ω). A bateria passa quase inteira.", "",
              f"- Motor de {br(mot['v_nom'], 0)} V com bateria cheia ({br(bat['v_cheia'])} V): **PWM máximo "
              f"{br(duty_max * 100, 0)} %** (= {br(mot['v_nom'], 0)} / {br(bat['v_cheia'])}). Na nominal "
              f"({br(bat['v_nom'])} V), {br(mot['v_nom'] / bat['v_nom'] * 100, 0)} %.",
              "- Acima disso o motor gira mais rápido, mas esquenta e gasta a caixa de redução mais cedo. "
              "É um teto no código, não uma peça.",
              f"- No fim da bateria ({br(bat['v_vazia'])} V) o teto sobe sozinho: a compensação é "
              "`duty = duty_ref × V_ref / V_bat` (proporcional, porque a queda do MOSFET é pequena).", ""]

    # 3. rampa
    th = math.radians(26.0)
    crr = 0.03
    F = m * G * (math.sin(th) + crr * math.cos(th))
    mu = 0.8
    linhas_rampa = [f"F = m·g·(sen θ + Crr·cos θ) = {br(m, 3)} × 9,81 × (sen 26° + {br(crr, 2)} × cos 26°) = {br(F, 2)} N"]
    pat = c.get("patim")
    if pat and conf.get("centro_de_massa_mm"):
        # 2 rodas + patim: na subida o peso vai para trás. Momentos em torno do
        # contato da roda (em m·g·mm): positivo levanta a frente.
        _, y_cg, z_cg = conf["centro_de_massa_mm"]
        d_cg = y_cg - pat["y_eixo"]
        mom = math.sin(th) * z_cg - math.cos(th) * d_cg
        if mom > 0:
            braco, qual = pat["y_eixo"] - pat["y_tras"], "de trás"
        else:
            braco, qual = pat["y_frente"] - pat["y_eixo"], "da frente"
        n_pat = abs(mom) / braco
        n_rodas = math.cos(th) - n_pat
        F_total = F + pat["mu_patim"] * n_pat * m * G
        trac = mu * m * G * n_rodas
        linhas_rampa += [
            f"centro de massa (CAD): {br(d_cg, 1)} mm à frente do eixo e {br(z_cg, 0)} mm acima do chão",
            f"sen 26° × {br(z_cg, 0)} − cos 26° × {br(d_cg, 1)} = {br(mom, 1)} (× m·g·mm): "
            + ("a frente alivia e o patim de trás encosta" if mom > 0 else "o patim da frente continua apoiado"),
            f"patim {qual} ({br(braco, 0)} mm do eixo) leva {br(n_pat / 1, 2)} × m·g = {br(n_pat * 100, 0)} % do peso; "
            f"as 2 rodas ficam com cos 26° − {br(n_pat, 2)} = {br(n_rodas * 100, 0)} %",
            f"atrito do patim (μ ≈ {br(pat['mu_patim'], 1)}) soma {br(F_total - F, 2)} N: força pedida = {br(F_total, 2)} N"]
        txt_ader = (f"aderência nas 2 rodas (μ ≈ {br(mu, 1)}) = {br(mu, 1)} × {br(n_rodas, 2)} × {br(m, 3)} × 9,81 = "
                    f"{br(trac, 2)} N  contra {br(F_total, 2)} N pedidos")
    else:
        F_total = F
        trac = mu * m * G * math.cos(th)
        txt_ader = (f"aderência disponível (μ ≈ {br(mu, 1)}, as {n} rodas tracionando) = {br(trac, 2)} N  "
                    f"contra {br(F, 2)} N pedidos")
    T_mot = F_total * r / n
    T_trav = mot["torque_trav_kgfcm"] * 0.0980665 * (v_mot / mot["v_nom"])
    frac = T_mot / T_trav
    rpm = mot["rpm_vazio"] * (v_mot / mot["v_nom"]) * max(0.0, 1 - frac)
    v_rampa = rpm / 60 * 2 * math.pi * r
    i_mot = mot["i_vazio"] + (mot["i_trav"] * v_mot / mot["v_nom"] - mot["i_vazio"]) * frac
    L += ["## 3. Subir a rampa de 25° (a regra dá ±1°: conta com 26°)", "",
          "```"] + linhas_rampa + [
          f"torque por motor = F × r / n = {br(F_total, 2)} × {br(r * 1000, 1)} mm / {n} = {br(T_mot * 1000, 1)} mN.m "
          f"({br(T_mot / 0.0980665, 2)} kgf.cm)",
          f"torque travado a {br(v_mot)} V = {br(mot['torque_trav_kgfcm'], 1)} × {br(v_mot)}/{br(mot['v_nom'], 0)} = "
          f"{br(T_trav / 0.0980665, 2)} kgf.cm",
          f"uso = {br(frac * 100, 0)} % do torque travado",
          f"velocidade na rampa ≈ {br(rpm, 0)} rpm × π × {br(c['roda_mm'], 0)} mm = {br(v_rampa, 2)} m/s",
          f"corrente por motor na rampa ≈ {br(i_mot, 2)} A",
          txt_ader,
          "```", ""]
    ok = frac < 0.5
    folga_ader = trac / F_total
    L.append(f"**Resultado:** {'sobe com folga' if frac < 0.4 else ('sobe' if ok else 'sobe devagar e esquenta')} "
             f"({br(frac * 100, 0)} % do torque travado; bom é ficar abaixo de ~50 %). " +
             (f"A aderência sobra ({br(folga_ader, 1)} vezes a força pedida)." if folga_ader > 1.3 else
              f"**A aderência é o limite** (só {br(folga_ader, 2)} vezes a força pedida): o motor tem força, mas a "
              f"roda patina se μ cair abaixo de {br(mu / folga_ader, 2)}. Pneu limpo (álcool antes da rodada), subir "
              "com velocidade constante (arrancar na rampa patina) e bateria mais para a frente ajudam."))
    L += ["", "Crr = 0,03 é a resistência ao rolamento de borracha em MDF (estimativa); μ = 0,8 é borracha em MDF "
          "limpo (estimativa: meça inclinando o ladrilho até o robô escorregar, μ = tan do ângulo).", ""]

    # 4. velocidade
    v_max = mot["rpm_vazio"] * min(v_mot, mot["v_nom"]) / mot["v_nom"] / 60 * math.pi * c["roda_mm"] / 1000
    L += ["## 4. Velocidade no plano", "",
          f"- Máxima teórica (sem carga, PWM no teto): {br(mot['rpm_vazio'] * min(v_mot, mot['v_nom']) / mot['v_nom'], 0)} "
          f"rpm × π × {br(c['roda_mm'], 0)} mm = **{br(v_max, 2)} m/s**.",
          "- Seguindo linha, o normal é 30 a 60 % disso. O percurso tem uns 3 a 5 m de linha: com 0,25 m/s são "
          "12 a 20 s andando, e o resto dos 5 minutos vai em verde, obstáculo, rampa e resgate.", ""]

    # 5. correntes e reguladores
    L += ["## 5. Correntes e reguladores", ""]
    if c.get("carga_5v_ma"):
        tot5 = sum(x for _, x in c["carga_5v_ma"])
        L += ["| Carga no 5 V | mA |", "|---|---|"] + [f"| {nome} | {x} |" for nome, x in c["carga_5v_ma"]] + \
             [f"| **Total contínuo** | **{tot5}** |", ""]
        reg = c.get("regulador_5v", {})
        if reg.get("tipo") == "linear":
            p = (bat["v_cheia"] - 5.0) * tot5 / 1000
            L += [f"- {reg['nome']}: dissipa (V_bat − 5) × I = ({br(bat['v_cheia'])} − 5) × {br(tot5 / 1000, 3)} = "
                  f"**{br(p, 2)} W** com a bateria cheia. Esquenta (fica quente ao toque), mas está dentro do que o "
                  "Uno aguenta. Não ligue servo nesse 5 V: o pico de ~0,7 A de um SG90 derruba o Uno.", ""]
        else:
            ef = reg.get("eficiencia", 0.85)
            pico = sum(x for _, x in c.get("pico_5v_ma", []))
            i_in = (tot5 + pico) / 1000 * 5.0 / ef / bat["v_nom"]
            L += [f"- {reg['nome']}: pico de {br((tot5 + pico) / 1000, 2)} A no 5 V (servos movendo). Um step-down de "
                  f"3 A aguenta. Na bateria isso vira ~{br(i_in, 2)} A (eficiência ~{br(ef * 100, 0)} %).", ""]
    if c.get("carga_3v3_ma"):
        tot3 = sum(x for _, x in c["carga_3v3_ma"])
        L += ["| Carga no 3,3 V | mA |", "|---|---|"] + [f"| {nome} | {x} |" for nome, x in c["carga_3v3_ma"]] + \
             [f"| **Total** | **{tot3}** |", "",
              f"- O regulador de 3,3 V da placa dá ~600 mA a 1 A: {tot3} mA cabem.", ""]
    T_plano = m * G * crr * r / n
    i_mot_plano = mot["i_vazio"] + (mot["i_trav"] * v_mot / mot["v_nom"] - mot["i_vazio"]) * (T_plano / T_trav)
    L += [f"- Motores: ~{br(i_mot_plano, 2)} A cada andando reto no plano (resistência ao rolamento), "
          f"~{br(i_mot, 2)} A cada na rampa, {br(mot['i_trav'] * v_mot / mot['v_nom'], 2)} A travado. Arrancada e "
          "curva no lugar puxam mais que o plano, por isso a autonomia abaixo usa a corrente da rampa (conta pessimista).",
          f"- Por canal do driver ({c['motores_por_canal']} motor(es)): travado = "
          f"{br(mot['i_trav'] * v_mot / mot['v_nom'] * c['motores_por_canal'], 2)} A contra {br(drv['i_canal_a'], 1)} A "
          "contínuos. Travar é exceção (empurrando parede); o código deve cortar o motor se a roda parar por mais de 1 s.",
          ""]

    # 6. autonomia
    i_media = n * max(i_mot, i_mot_plano) + sum(x for _, x in c.get("carga_5v_ma", [])) / 1000
    if "pi" in c:
        pi = c["pi"]
        i_pi = (pi["w_visao"] + pi["w_s3"]) / 0.9 / bat["v_nom"]
        i_media += i_pi
    t_h = bat["mah"] / 1000 * 0.8 / i_media
    L += ["## 6. Quanto a bateria dura", "",
          "```",
          f"corrente média ≈ {br(i_media, 2)} A (motores com a corrente da rampa + eletrônica" +
          (f" + Pi {br(i_pi, 2)} A)" if "pi" in c else ")"),
          f"autonomia ≈ {br(bat['mah'], 0)} mAh × 0,8 / {br(i_media * 1000, 0)} mA = {br(t_h * 60, 0)} minutos",
          "```", "",
          f"Uma rodada da OBR tem 5 minutos: dá ~{br(t_h * 60 / 5, 0)} rodadas contínuas por carga. Leve bateria "
          "carregada para cada rodada e meça a tensão antes (não largue com a bateria perto do vazio).", ""]
    if bat["nome"].startswith("2x 18650"):
        L += ["**Atenção às 18650 da lista:** o anúncio fala em \"9900 mAh\". Não existe 18650 com isso: as boas têm "
              "2000 a 3500 mAh. Célula com rótulo falso costuma ter 800 a 1200 mAh e aguenta pouca corrente. A conta "
              "acima usou 2000 mAh; com as falsas, divida o tempo por 2.", ""]

    # 7. garra
    if c.get("servo"):
        s = c["servo"]
        m_vit = 80.0 * s["braco_mm"] / 10.0          # gf.cm
        m_gar = 30.0 * 5.5
        mom = (m_vit + m_gar) / 1000.0                # kgf.cm
        L += ["## 7. Servo do braço da garra", "", "```",
              f"momento com o braço na horizontal = vítima 80 g × {br(s['braco_mm'] / 10, 2)} cm + garra ~30 g × 5,5 cm",
              f"= {br(m_vit, 0)} + {br(m_gar, 0)} = {br(m_vit + m_gar, 0)} gf.cm = {br(mom, 2)} kgf.cm",
              f"{s['nome']}: {br(s['torque_kgfcm'], 1)} kgf.cm a 4,8 V -> uso de {br(mom / s['torque_kgfcm'] * 100, 0)} %",
              "```", "",
              "A vítima pesa no máximo 80 g (manual, p. 42). O MG90S e o SG90 têm o mesmo torque a 4,8 V; o MG90S "
              "vai no braço porque a engrenagem de metal não espana quando a garra bate em algo.", ""]

    # 8. divisores
    L += ["## 8. Divisores de tensão (placas de 3,3 V)", ""]
    if esp.PLACA != "uno":
        L += ["- ECHO do HC-SR04 (5 V) no ESP32: `5 V × 2,2k / (1k + 2,2k) = 3,44 V` (entrada aguenta 3,6 V)."]
        if any(p["id"] == "vbat" for p in esp.PERIFERICOS):
            L += [f"- Bateria no ADC: `{br(bat['v_cheia'])} V × 10k / (22k + 10k) = {br(bat['v_cheia'] * 10 / 32, 2)} V` "
                  f"com ela cheia; vazia ({br(bat['v_vazia'])} V) vira {br(bat['v_vazia'] * 10 / 32, 2)} V. Fica na "
                  "faixa em que o ADC do ESP32 é linear (até ~2,9 V com atenuação de 11 dB). Corrente no divisor: "
                  f"{br(bat['v_cheia'] / 32, 2)} mA, nada para a bateria."]
        else:
            L += ["- Este robô não mede a bateria (não sobrou pino): meça com o multímetro antes de cada rodada."]
        L += [""]
    else:
        L += ["- O Uno trabalha em 5 V: nenhum divisor é necessário.", ""]

    # 9. regras
    d = conf.get("dimensoes_mm", {})
    rg = conf.get("raio_de_giro_mm", {})
    if d:
        L += ["## 9. Tamanho contra a arena", "", "| Medida | Robô | Limite | Situação |", "|---|---|---|---|",
              f"| Largura | {br(d['largura'], 0)} mm | passagem ~230 mm livres (meta 190) | "
              f"{'ok' if d['largura'] <= 190 else 'atenção'} |",
              f"| Altura | {br(d['altura'], 0)} mm | passagem ~240 mm livres, ponte 250 mm (meta 200) | "
              f"{'ok' if d['altura'] <= 200 else 'atenção'} |",
              f"| Comprimento | {br(d['comprimento'], 0)} mm | sem limite, mas cabe no ladrilho de 300 mm | ok |",
              f"| Raio de giro | {br(rg.get('valor', 0), 0)} mm ({rg.get('peca_mais_longe', '')}) | linha a 115 mm da "
              f"parede (100 na Nacional) | {'ok' if rg.get('valor', 999) <= 115 else 'girar parado perto de parede raspa'} |",
              "", "O raio de giro é a maior distância de uma peça até o centro do giro no lugar. Se ele passa de 115 mm, "
              "fazer curva de 90° girando parado perto de uma parede pode raspar. Saída no código: girar andando "
              "(uma roda mais rápida que a outra) quando o ultrassom lateral indicar parede perto.", ""]
    return "\n".join(L)


# ------------------------------------------------------------------ main
def gerar(num):
    pasta = ROBOS[num]
    esp, conf = carregar(pasta)
    base = os.path.join(RAIZ, pasta)
    ele = os.path.join(base, "eletrica")
    os.makedirs(ele, exist_ok=True)
    with open(os.path.join(ele, "esquema_ligacoes.svg"), "w", encoding="utf-8") as f:
        f.write(D.diagrama_ligacoes(esp))
    with open(os.path.join(ele, "alimentacao.svg"), "w", encoding="utf-8") as f:
        f.write(D.diagrama_blocos(f"{esp.NOME}: alimentação",
                                  "Da bateria até cada componente. Tensões nominais; correntes típicas.",
                                  esp.ALIMENTACAO_NOS, esp.ALIMENTACAO_ARESTAS))
    if hasattr(esp, "PLACA_ILHADA"):
        pi = esp.PLACA_ILHADA
        with open(os.path.join(ele, "placa_ilhada.svg"), "w", encoding="utf-8") as f:
            f.write(D.placa_ilhada(pi["titulo"], pi["subtitulo"], pi["colunas"], pi["linhas"], pi["itens"],
                                   pi.get("notas", [])))
    if hasattr(esp, "ARQUITETURA_NOS"):
        with open(os.path.join(ele, "arquitetura.svg"), "w", encoding="utf-8") as f:
            f.write(D.diagrama_blocos(f"{esp.NOME}: quem faz o quê",
                                      "O Pi enxerga e decide; o ESP32-S3 executa em tempo real.",
                                      esp.ARQUITETURA_NOS, esp.ARQUITETURA_ARESTAS, largura_no=270))
    with open(os.path.join(ele, "PINOS.md"), "w", encoding="utf-8") as f:
        f.write(pinos_md(esp))
    md, total = materiais(esp)
    with open(os.path.join(base, "LISTA_DE_MATERIAIS.md"), "w", encoding="utf-8") as f:
        f.write(md)
    materiais_csv(esp, os.path.join(base, "lista_de_materiais.csv"))
    with open(os.path.join(base, "CALCULOS.md"), "w", encoding="utf-8") as f:
        f.write(calculos_md(esp, conf))
    print(f"{esp.NOME}: ok (compra estimada {dinheiro(total)})")


if __name__ == "__main__":
    nums = [int(a) for a in sys.argv[1:]] or [1, 2, 3, 4]
    for k in nums:
        gerar(k)
