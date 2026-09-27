"""Desenhos elétricos em SVG, gerados a partir do especificacao.py de cada robô.

- diagrama_ligacoes(): placa de controle no meio, periféricos dos lados. Fio de
  sinal sai do pino REAL da placa (na ordem física) e chega no pino do
  periférico. Cada fio tem a sua faixa vertical, então dois fios nunca correm
  sobrepostos. Alimentação não vira fio: cada pino de alimentação ganha uma
  etiqueta colorida (5V, 3,3V, GND, BAT) e a distribuição aparece no desenho da
  alimentação. É o jeito de o desenho continuar legível com 30 ligações.
- diagrama_blocos(): caixas e setas da esquerda para a direita (alimentação e
  arquitetura do robô 4).
- placa_ilhada(): grade de furos com as barras fêmea e os componentes.
"""
from __future__ import annotations

import html

from .placas import PLACAS, posicao, rotulo

FUNDO = "#ffffff"
TINTA = "#1d1d1f"
TINTA2 = "#55565b"
BORDA = "#c9cad0"
CORES_FIO = ["#e8590c", "#1c7ed6", "#2b8a3e", "#ae3ec9", "#d9480f", "#0b7285", "#c2255c", "#5c940d",
             "#6741d9", "#8d5524", "#1098ad", "#e67700", "#364fc7", "#a61e4d"]
REDES = {
    "VBAT": ("#7b2cbf", "BAT"),
    "5V": ("#e03131", "5V"),
    "5V_S": ("#c2255c", "5V servos"),
    "5V_PI": ("#9c36b5", "5V Pi"),
    "3V3": ("#f08c00", "3,3V"),
    "GND": ("#212529", "GND"),
}
FONTE = "font-family:'Segoe UI',Roboto,Arial,sans-serif"
MONO = "font-family:Consolas,'Cascadia Mono',monospace"


def esc(t):
    return html.escape(str(t), quote=True)


def _texto(x, y, t, tam=12, cor=TINTA, peso="400", ancora="start", mono=False, italico=False):
    estilo = MONO if mono else FONTE
    it = ";font-style:italic" if italico else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" style="{estilo};font-size:{tam}px;font-weight:{peso}{it}" '
            f'fill="{cor}" text-anchor="{ancora}" dominant-baseline="middle">{esc(t)}</text>')


def _bandeira(x, y, rede, direcao=1):
    """Etiqueta de alimentação saindo do ponto (x, y) para a direita (1) ou esquerda (-1)."""
    cor, txt = REDES[rede]
    largura = 10 + 7.0 * len(txt)
    x1 = x + direcao * 14
    xr = x1 if direcao > 0 else x1 - largura
    s = [f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x1:.1f}" y2="{y:.1f}" stroke="{cor}" stroke-width="2"/>',
         f'<rect x="{xr:.1f}" y="{y - 8:.1f}" width="{largura:.1f}" height="16" rx="8" fill="{cor}"/>',
         _texto(xr + largura / 2, y + 0.5, txt, 10.5, "#ffffff", "700", "middle")]
    return "\n".join(s)


def diagrama_ligacoes(spec):
    placa = PLACAS[spec.PLACA]
    passo = 24.0
    n = max(len(placa["esquerda"]), len(placa["direita"]))
    W = 1480
    mcu_w = 230
    mcu_x0 = W / 2 - mcu_w / 2
    mcu_x1 = mcu_x0 + mcu_w
    topo = 150.0
    mcu_h = n * passo + 70

    def y_pino(i):
        return topo + 55 + i * passo

    # quem liga em quê
    perifs = []
    for k, p in enumerate(spec.PERIFERICOS):
        cor = p.get("cor", CORES_FIO[k % len(CORES_FIO)])
        sinais, lados = [], []
        for pin in p["pinos"]:
            nome, dest = pin[0], pin[1]
            pos = posicao(spec.PLACA, dest) if dest not in REDES and not str(dest).startswith("@") else None
            if pos:
                lados.append(pos[0])
                sinais.append(y_pino(pos[1]))
        lado = p.get("lado") or (max(set(lados), key=lados.count) if lados else "direita")
        media = sum(sinais) / len(sinais) if sinais else 9999
        perifs.append(dict(p=p, cor=cor, lado=lado, media=media))

    # empilha cada coluna na ordem dos pinos da placa (menos cruzamentos)
    col_w = 250
    margem_bandeira = 95                  # espaço fora das caixas para as etiquetas de alimentação
    col_x = {"esquerda": 40 + margem_bandeira, "direita": W - 40 - margem_bandeira - col_w}
    caixas = []
    for lado in ("esquerda", "direita"):
        y = topo
        for pf in sorted([q for q in perifs if q["lado"] == lado], key=lambda q: q["media"]):
            h = 34 + 22 * len(pf["p"]["pinos"]) + 8
            pf.update(x=col_x[lado], y=y, h=h)
            caixas.append(pf)
            y += h + 18
    H = max(topo + mcu_h, max([c["y"] + c["h"] for c in caixas] + [0])) + 150

    # fios de sinal com faixa própria
    fios = {"esquerda": [], "direita": []}
    for pf in caixas:
        for j, pin in enumerate(pf["p"]["pinos"]):
            nome, dest = pin[0], pin[1]
            nota = pin[2] if len(pin) > 2 else ""
            pos = posicao(spec.PLACA, dest) if dest not in REDES and not str(dest).startswith("@") else None
            if not pos:
                continue
            lado_mcu, i = pos
            yp = pf["y"] + 34 + 22 * j + 11
            fios[lado_mcu].append(dict(ym=y_pino(i), yp=yp, cor=pf["cor"], pf=pf, nota=nota,
                                       via=pin[3] if len(pin) > 3 else ""))
    svg_fios = []
    for lado, lista in fios.items():
        lista.sort(key=lambda f: min(f["ym"], f["yp"]))
        faixas = []                       # fim da última ocupação de cada faixa
        for f in lista:
            a, b = sorted((f["ym"], f["yp"]))
            for k, fim in enumerate(faixas):
                if fim < a - 6:
                    faixas[k] = b
                    f["faixa"] = k
                    break
            else:
                faixas.append(b)
                f["faixa"] = len(faixas) - 1
        n_f = max(1, len(faixas))
        for f in lista:
            if lado == "direita":
                x_m = mcu_x1
                x_p = f["pf"]["x"]
                canal0, canal1 = x_m + 70, x_p - 30
            else:
                x_m = mcu_x0
                x_p = f["pf"]["x"] + col_w
                canal0, canal1 = x_m - 70, x_p + 30
            passo_f = min(10.0, abs(canal1 - canal0) / n_f)
            xl = canal0 + (1 if lado == "direita" else -1) * f["faixa"] * passo_f
            d = f"M{x_m:.1f},{f['ym']:.1f} H{xl:.1f} V{f['yp']:.1f} H{x_p:.1f}"
            svg_fios.append(f'<path d="{d}" fill="none" stroke="{f["cor"]}" stroke-width="2.2" '
                            f'stroke-linejoin="round" stroke-linecap="round"/>')
            svg_fios.append(f'<circle cx="{x_m:.1f}" cy="{f["ym"]:.1f}" r="3.2" fill="{f["cor"]}"/>')
            if f["via"]:            # resistor no fio (divisor de tensão)
                xr = (xl + x_p) / 2
                svg_fios.append(f'<rect x="{xr - 16:.1f}" y="{f["yp"] - 6:.1f}" width="32" height="12" rx="2" '
                                f'fill="#fff" stroke="{f["cor"]}" stroke-width="1.8"/>')
                svg_fios.append(_texto(xr, f["yp"] - 15, f["via"], 10, f["cor"], "700", "middle"))

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" height="{H:.0f}">',
           f'<rect width="100%" height="100%" fill="{FUNDO}"/>',
           _texto(40, 40, spec.TITULO_ESQUEMA, 24, TINTA, "700"),
           _texto(40, 72, spec.SUBTITULO_ESQUEMA, 14, TINTA2)]
    out += svg_fios

    # placa de controle
    cor_placa = spec.COR_PLACA if hasattr(spec, "COR_PLACA") else "#1f2328"
    out.append(f'<rect x="{mcu_x0:.1f}" y="{topo:.1f}" width="{mcu_w}" height="{mcu_h:.1f}" rx="10" fill="{cor_placa}"/>')
    out.append(_texto(W / 2, topo + 24, placa["nome"], 15, "#ffffff", "700", "middle"))
    usados = {}
    for pf in caixas:
        for pin in pf["p"]["pinos"]:
            pos = posicao(spec.PLACA, pin[1]) if pin[1] not in REDES and not str(pin[1]).startswith("@") else None
            if pos:
                usados[pos] = pf["cor"]
    for lado in ("esquerda", "direita"):
        for i, nome in enumerate(placa[lado]):
            y = y_pino(i)
            x = mcu_x0 if lado == "esquerda" else mcu_x1
            cor = usados.get((lado, i), "#8a8d93")
            out.append(f'<rect x="{x - 5:.1f}" y="{y - 5:.1f}" width="10" height="10" rx="2" fill="{cor}"/>')
            tx = x + 12 if lado == "esquerda" else x - 12
            rede = placa["alimentacao"].get(nome)
            cor_txt = "#ffffff" if (lado, i) in usados or rede else "#9da1a8"
            out.append(_texto(tx, y, rotulo(spec.PLACA, nome), 12, cor_txt, "600" if (lado, i) in usados else "400",
                              "start" if lado == "esquerda" else "end", mono=True))
            if rede and rede in REDES and nome in getattr(spec, "PINOS_ALIMENTACAO_USADOS", []):
                out.append(_bandeira(x, y, rede, -1 if lado == "esquerda" else 1))

    # periféricos
    for pf in caixas:
        p = pf["p"]
        x, y, h = pf["x"], pf["y"], pf["h"]
        out.append(f'<rect x="{x}" y="{y:.1f}" width="{col_w}" height="{h:.1f}" rx="8" fill="#fbfbfc" '
                   f'stroke="{BORDA}" stroke-width="1.2"/>')
        out.append(f'<rect x="{x}" y="{y:.1f}" width="{col_w}" height="28" rx="8" fill="{pf["cor"]}"/>')
        out.append(f'<rect x="{x}" y="{y + 18:.1f}" width="{col_w}" height="10" fill="{pf["cor"]}"/>')
        out.append(_texto(x + 12, y + 15, p["nome"], 13, "#ffffff", "700"))
        lado_mcu = pf["lado"]
        for j, pin in enumerate(p["pinos"]):
            nome, dest = pin[0], pin[1]
            yy = y + 34 + 22 * j + 11
            borda_sinal = x + col_w if lado_mcu == "esquerda" else x
            borda_fora = x if lado_mcu == "esquerda" else x + col_w
            if dest in REDES:
                out.append(_texto(borda_fora + (12 if lado_mcu == "direita" else -12) * -1, yy, nome, 12, TINTA,
                                  "600", "end" if lado_mcu == "direita" else "start", mono=True))
                out.append(_bandeira(borda_fora, yy, dest, 1 if lado_mcu == "direita" else -1))
            elif str(dest).startswith("@"):     # ligação que não vai à placa (motor, outro módulo)
                out.append(_texto(borda_sinal + (12 if lado_mcu == "direita" else -12), yy, nome, 12, TINTA, "600",
                                  "start" if lado_mcu == "direita" else "end", mono=True))
                out.append(_texto(borda_fora + (-10 if lado_mcu == "direita" else 10), yy, dest[1:], 11, TINTA2,
                                  "400", "end" if lado_mcu == "direita" else "start", italico=True))
            else:
                out.append(f'<circle cx="{borda_sinal:.1f}" cy="{yy:.1f}" r="3.6" fill="{pf["cor"]}"/>')
                out.append(_texto(borda_sinal + (12 if lado_mcu == "direita" else -12), yy, nome, 12, TINTA, "600",
                                  "start" if lado_mcu == "direita" else "end", mono=True))
                nota = pin[2] if len(pin) > 2 else ""
                if nota:                         # nota dentro da caixa, do lado de fora
                    out.append(_texto(borda_fora + (-10 if lado_mcu == "direita" else 10), yy, nota, 11, TINTA2,
                                      "400", "end" if lado_mcu == "direita" else "start", italico=True))

    # legenda
    yl = H - 110
    out.append(f'<line x1="40" y1="{yl - 20:.1f}" x2="{W - 40}" y2="{yl - 20:.1f}" stroke="{BORDA}"/>')
    out.append(_texto(40, yl, "Etiquetas de alimentação (não viram fio no desenho: cada uma liga no barramento de mesmo nome):",
                      12.5, TINTA2))
    x = 40
    for rede in getattr(spec, "REDES_USADAS", ["VBAT", "5V", "3V3", "GND"]):
        cor, txt = REDES[rede]
        out.append(_bandeira(x, yl + 28, rede, 1))
        out.append(_texto(x + 34 + 7.0 * len(txt), yl + 28, spec.DESCRICAO_REDES.get(rede, ""), 12, TINTA2))
        x += 330
    y_nota = yl + 60
    for nota in getattr(spec, "NOTAS_ESQUEMA", []):
        out.append(_texto(40, y_nota, "• " + nota, 12.5, TINTA))
        y_nota += 20
    out.append("</svg>")
    svg = "\n".join(out)
    # a altura cresce se houver muitas notas
    if y_nota + 20 > H:
        svg = svg.replace(f'viewBox="0 0 {W} {H:.0f}" width="{W}" height="{H:.0f}"',
                          f'viewBox="0 0 {W} {y_nota + 20:.0f}" width="{W}" height="{y_nota + 20:.0f}"')
    return svg


def diagrama_blocos(titulo, subtitulo, nos, arestas, largura_no=250, W=None):
    """Diagrama de blocos da esquerda para a direita.

    nos: lista de dict(id, titulo, linhas=[...], cor, nivel (opcional))
    arestas: lista de (de, para, rotulo, cor)
    """
    por_id = {n["id"]: n for n in nos}
    niveis = {}
    for n in nos:
        if "nivel" in n:
            niveis[n["id"]] = n["nivel"]
    mudou = True
    while mudou:
        mudou = False
        for a, b, *_ in arestas:
            na = niveis.get(a, 0)
            if niveis.get(b, -1) < na + 1 and "nivel" not in por_id[b]:
                niveis[b] = na + 1
                mudou = True
        for n in nos:
            niveis.setdefault(n["id"], 0)
    col = {}
    for n in nos:
        col.setdefault(niveis[n["id"]], []).append(n)
    passo_x = largura_no + 110
    ncol = max(col) + 1
    W = W or 60 + ncol * passo_x
    y_top = 110
    pos = {}
    altura_total = 0
    for c in range(ncol):
        y = y_top
        for n in col.get(c, []):
            h = 36 + 18 * len(n.get("linhas", [])) + 10
            pos[n["id"]] = (40 + c * passo_x, y, largura_no, h)
            y += h + 26
        altura_total = max(altura_total, y)
    H = altura_total + 40
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" width="{W}" height="{H:.0f}">',
           f'<rect width="100%" height="100%" fill="{FUNDO}"/>',
           '<defs><marker id="seta" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
           'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>',
           _texto(40, 40, titulo, 22, TINTA, "700"), _texto(40, 70, subtitulo, 13.5, TINTA2)]
    saidas = {}
    for a, b, rot, cor in arestas:
        saidas.setdefault(a, []).append((b, rot, cor))
    for a, lista in saidas.items():
        xa, ya, wa, ha = pos[a]
        for k, (b, rot, cor) in enumerate(lista):
            xb, yb, wb, hb = pos[b]
            y0 = ya + ha / 2 + (k - (len(lista) - 1) / 2) * 8
            y1 = yb + hb / 2
            xm = xa + wa + 36 + (k % 3) * 8
            d = f"M{xa + wa:.1f},{y0:.1f} H{xm:.1f} V{y1:.1f} H{xb - 2:.1f}"
            out.append(f'<path d="{d}" fill="none" stroke="{cor}" stroke-width="2.4" stroke-linejoin="round" '
                       f'marker-end="url(#seta)"/>')
            if rot:
                out.append(_texto(xb - 8, y1 - 10, rot, 11, cor, "700", "end"))
    for n in nos:
        x, y, w, h = pos[n["id"]]
        cor = n.get("cor", "#495057")
        out.append(f'<rect x="{x}" y="{y:.1f}" width="{w}" height="{h:.1f}" rx="10" fill="#fbfbfc" stroke="{cor}" '
                   f'stroke-width="2"/>')
        out.append(f'<rect x="{x}" y="{y:.1f}" width="8" height="{h:.1f}" rx="4" fill="{cor}"/>')
        out.append(_texto(x + 18, y + 20, n["titulo"], 13.5, TINTA, "700"))
        for j, linha in enumerate(n.get("linhas", [])):
            out.append(_texto(x + 18, y + 42 + 18 * j, linha, 12, TINTA2))
    out.append("</svg>")
    return "\n".join(out)


def placa_ilhada(titulo, subtitulo, colunas, linhas, itens, notas=()):
    """Vista de cima da placa ilhada (componentes do lado de cima).

    itens: dicts com tipo:
      "barra": nome, c, l, n, dir ("h" ou "v"), cor, rotulos (lista, opcional)
      "modulo": nome, c0, l0, c1, l1, cor   (contorno do módulo encaixado)
      "resistor": rotulo, c0, l0, c1, l1
      "borne": nome, c, l, n, dir
      "fio": c0, l0, c1, l1, cor, rotulo (jumper por cima)
    """
    s = 18.0            # px por furo (2,54 mm)
    mx, my = 60.0, 120.0
    W = mx * 2 + colunas * s + 360
    H = my + linhas * s + 90 + 22 * len(notas)

    def xy(c, l):
        return mx + s / 2 + c * s, my + s / 2 + l * s

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">',
           f'<rect width="100%" height="100%" fill="{FUNDO}"/>',
           _texto(40, 40, titulo, 22, TINTA, "700"), _texto(40, 70, subtitulo, 13.5, TINTA2),
           f'<rect x="{mx - 8}" y="{my - 8}" width="{colunas * s + 16}" height="{linhas * s + 16}" rx="6" '
           f'fill="#d9b27c" stroke="#b08850"/>']
    for c in range(colunas):
        for l in range(linhas):
            x, y = xy(c, l)
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2" fill="#c8894b"/>'
                       f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.6" fill="#5b3b1c"/>')
    legenda = []
    for it in itens:
        t = it["tipo"]
        if t == "modulo":
            x0, y0 = xy(it["c0"], it["l0"])
            x1, y1 = xy(it["c1"], it["l1"])
            out.append(f'<rect x="{min(x0, x1) - s / 2:.1f}" y="{min(y0, y1) - s / 2:.1f}" width="{abs(x1 - x0) + s:.1f}" '
                       f'height="{abs(y1 - y0) + s:.1f}" rx="4" fill="{it["cor"]}" fill-opacity="0.18" '
                       f'stroke="{it["cor"]}" stroke-width="2" stroke-dasharray="6 4"/>')
            out.append(_texto((x0 + x1) / 2, min(y0, y1) + 10, it["nome"], 13, it["cor"], "700", "middle"))
        elif t in ("barra", "borne"):
            n = it["n"]
            c, l = it["c"], it["l"]
            dc, dl = (1, 0) if it.get("dir", "v") == "h" else (0, 1)
            x0, y0 = xy(c, l)
            x1, y1 = xy(c + dc * (n - 1), l + dl * (n - 1))
            cor = it.get("cor", "#222")
            out.append(f'<rect x="{min(x0, x1) - 7:.1f}" y="{min(y0, y1) - 7:.1f}" width="{abs(x1 - x0) + 14:.1f}" '
                       f'height="{abs(y1 - y0) + 14:.1f}" rx="3" fill="{cor}" fill-opacity="0.9"/>')
            for k in range(n):
                x, y = xy(c + dc * k, l + dl * k)
                out.append(f'<rect x="{x - 2.5:.1f}" y="{y - 2.5:.1f}" width="5" height="5" fill="#e8c35a"/>')
                rot = it.get("rotulos")
                if rot and k < len(rot) and rot[k]:
                    if dl:
                        lado = it.get("lado_rotulo", "esquerda")
                        out.append(_texto(x - 11 if lado == "esquerda" else x + 11, y, rot[k], 9.5, TINTA, "600",
                                          "end" if lado == "esquerda" else "start", mono=True))
                    elif n > 6:          # muitos pinos lado a lado: rótulo em pé para não encavalar
                        out.append(f'<text x="{x:.1f}" y="{y - 11:.1f}" transform="rotate(-90 {x:.1f} {y - 11:.1f})" '
                                   f'style="{MONO};font-size:9.5px;font-weight:600" fill="{TINTA}" '
                                   f'dominant-baseline="middle">{esc(rot[k])}</text>')
                    else:
                        out.append(_texto(x, y - 13, rot[k], 9.5, TINTA, "600", "middle", mono=True))
            if it.get("nome"):
                legenda.append((cor, it["nome"]))
        elif t == "resistor":
            x0, y0 = xy(it["c0"], it["l0"])
            x1, y1 = xy(it["c1"], it["l1"])
            out.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#555" stroke-width="2"/>')
            xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
            out.append(f'<rect x="{xm - 12:.1f}" y="{ym - 5:.1f}" width="24" height="10" rx="4" fill="#d6c7a1" '
                       f'stroke="#555" transform="rotate({90 if x0 == x1 else 0} {xm:.1f} {ym:.1f})"/>')
            out.append(_texto(xm + 16, ym, it["rotulo"], 10, TINTA, "700"))
        elif t == "fio":
            x0, y0 = xy(it["c0"], it["l0"])
            x1, y1 = xy(it["c1"], it["l1"])
            out.append(f'<path d="M{x0:.1f},{y0:.1f} L{x1:.1f},{y1:.1f}" stroke="{it["cor"]}" stroke-width="3" '
                       f'stroke-linecap="round" fill="none" opacity="0.9"/>')
            if it.get("rotulo"):
                out.append(_texto((x0 + x1) / 2 + 6, (y0 + y1) / 2 - 8, it["rotulo"], 10, it["cor"], "700"))
    xl = mx + colunas * s + 40
    yl = my
    out.append(_texto(xl, yl, "Legenda", 14, TINTA, "700"))
    for cor, nome in legenda:
        yl += 24
        out.append(f'<rect x="{xl}" y="{yl - 7}" width="22" height="14" rx="3" fill="{cor}"/>')
        out.append(_texto(xl + 30, yl, nome, 12, TINTA))
    yn = my + linhas * s + 45
    for nota in notas:
        out.append(_texto(40, yn, "• " + nota, 12.5, TINTA))
        yn += 22
    out.append("</svg>")
    return "\n".join(out)
