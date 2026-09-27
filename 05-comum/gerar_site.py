"""Gera o site de apresentação (GitHub Pages) em ../docs a partir dos Markdown.

    python gerar_site.py

O conteúdo vem dos próprios arquivos do projeto: README, MONTAGEM, ESTRATEGIA,
LISTA_DE_MATERIAIS, CALCULOS, eletrica/PINOS.md, codigo/LEIA-ME.md e
3d/LEIA-ME.md de cada robô, o README da raiz e os dois documentos de regras.
Mudou um Markdown, rode de novo. Imagens, SVG e o robô 3D (GLB) são copiados
para docs/arquivos/ com o mesmo caminho do repositório; link para outro
Markdown vira link para a seção do site; o resto vira link para o GitHub.
"""
from __future__ import annotations

import html
import json
import os
import posixpath
import re
import shutil

import markdown

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
DOCS = os.path.join(RAIZ, "docs")
REPO = "https://github.com/murilo999-666/OBR-seguidor-de-linha"

ROBOS = [
    dict(n=1, pasta="01-robo1-garantia-arduino", nome="Robô 1 — Garantia", sub="Arduino Uno + kit do governo",
         cor="var(--s2)", para="equipe começando agora",
         itens=["Arduino Uno e ponte H L298N", "4 motores TT (4x4)", "4 TCRT5000 + 2 sensores de cor",
                "garra do Nível 2 fica para a fase 8"]),
    dict(n=2, pasta="02-robo2-intermediario-esp32", nome="Robô 2 — Intermediário", sub="ESP32 + motores N20 + garra",
         cor="var(--s1)", para="equipe que já passou do básico",
         itens=["ESP32 e ponte H TB6612", "2 motores N20 + patim", "5 TCRT5000, 2 sensores de cor, 2 ultrassons",
                "garra que passa a vítima por cima da parede de 6 cm"]),
    dict(n=3, pasta="03-robo3-avancado-esp32s3", nome="Robô 3 — Avançado", sub="ESP32-S3, sem câmera",
         cor="var(--s3)", para="dupla experiente, sem Raspberry Pi",
         itens=["ESP32-S3 e 2 pontes H TB6612", "4 motores N20 (4x4)", "barra QTR-8A, 3 sensores de cor, 2 lasers",
                "garra com engrenagens e leitura da cor do triângulo"]),
    dict(n=4, pasta="04-robo4-visao-raspberry-pi", nome="Robô 4 — Visão", sub="Raspberry Pi 5 + câmera 160°",
         cor="var(--s4)", para="dupla experiente, com Raspberry Pi",
         itens=["Robô 3 inteiro + andar do Raspberry Pi 5", "câmera grande-angular no canto",
                "Python + OpenCV decidem, ESP32-S3 executa", "para sozinho se o Pi calar 300 ms"]),
]

# (id da seção, título, arquivo dentro da pasta do robô; None = seção montada à parte)
SECOES = [
    ("visao", "Visão geral", "README.md"),
    ("montagem", "Montagem", "MONTAGEM.md"),
    ("estrategia", "Estratégia", "ESTRATEGIA.md"),
    ("materiais", "Materiais", "LISTA_DE_MATERIAIS.md"),
    ("eletrica", "Elétrica", None),
    ("pinos", "Pinos", "eletrica/PINOS.md"),
    ("calculos", "Cálculos", "CALCULOS.md"),
    ("codigo", "Código", "codigo/LEIA-ME.md"),
    ("tresd", "Arquivos 3D", "3d/LEIA-ME.md"),
]
DIAGRAMAS = [
    ("arquitetura.svg", "Arquitetura: quem decide e quem executa"),
    ("esquema_ligacoes.svg", "Esquema de ligações: cada pino da placa até o componente"),
    ("alimentacao.svg", "Alimentação: da bateria até cada placa"),
    ("placa_ilhada.svg", "Placa ilhada: onde soldar cada coisa"),
]
REGRAS = [("resumo", "00-regras/RESUMO_REGRAS_2026.md"), ("conformidade", "00-regras/CONFORMIDADE.md")]

COPIADOS: dict[str, str] = {}


# ------------------------------------------------------------------ links
def slug(texto):
    """Âncora no estilo do GitHub: minúsculas, sem pontuação, espaço vira hífen."""
    t = html.unescape(re.sub(r"<[^>]+>", "", texto)).strip().lower()
    t = re.sub(r"[^\w\- ]", "", t)
    return t.replace(" ", "-")


def destino_md(caminho):
    """Markdown do repositório -> página e seção do site (ou None)."""
    for r in ROBOS:
        if caminho == r["pasta"]:
            return f"robo{r['n']}.html"
        for sid, _, arq in SECOES:
            if arq and caminho == f"{r['pasta']}/{arq}":
                return f"robo{r['n']}.html#{sid}"
    extra = {"README.md": "index.html", "00-regras/RESUMO_REGRAS_2026.md": "regras.html#resumo",
             "00-regras/CONFORMIDADE.md": "regras.html#conformidade"}
    return extra.get(caminho)


def copiar(caminho):
    """Copia um arquivo do repositório para docs/arquivos/ e devolve o caminho no site."""
    if caminho in COPIADOS:
        return COPIADOS[caminho]
    origem = os.path.join(RAIZ, *caminho.split("/"))
    if not os.path.isfile(origem):
        return None
    rel = "arquivos/" + caminho
    destino = os.path.join(DOCS, *rel.split("/"))
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    shutil.copy2(origem, destino)
    COPIADOS[caminho] = rel
    return rel


def resolver(url, base, prefixo):
    if re.match(r"^[a-z][a-z0-9+.-]*:", url) or url.startswith("//"):
        return url
    if url.startswith("#"):
        return f"#{prefixo}-{url[1:]}" if prefixo else url
    caminho, _, frag = url.partition("#")
    alvo = posixpath.normpath(posixpath.join(base, caminho)) if base else posixpath.normpath(caminho)
    alvo = alvo.rstrip("/") if alvo not in (".", "") else ""
    d = destino_md(alvo)
    if d:
        return d
    if posixpath.splitext(alvo)[1].lower() in (".png", ".jpg", ".jpeg", ".gif", ".svg"):
        c = copiar(alvo)
        if c:
            return c
    local = os.path.join(RAIZ, *alvo.split("/")) if alvo else RAIZ
    tipo = "tree" if (url.endswith("/") or os.path.isdir(local)) else "blob"
    return f"{REPO}/{tipo}/main/{alvo}" + (f"#{frag}" if frag else "")


def reescrever(h, arquivo, prefixo):
    base = posixpath.dirname(arquivo)

    def troca(m):
        novo = resolver(html.unescape(m.group(2)), base, prefixo)
        extra = ' target="_blank" rel="noopener"' if m.group(1) == "href" and novo.startswith("http") else ""
        return f'{m.group(1)}="{html.escape(novo, quote=True)}"{extra}'
    return re.sub(r'(href|src)="([^"]*)"', troca, h)


# --------------------------------------------------------------- markdown
def ler(caminho):
    with open(os.path.join(RAIZ, *caminho.split("/")), encoding="utf-8") as f:
        return f.read()


def partes_md(txt):
    """(título do H1, texto sem o H1)."""
    linhas = txt.splitlines()
    if linhas and linhas[0].startswith("# "):
        return linhas[0][2:].strip(), "\n".join(linhas[1:])
    return "", txt


def md_para_html(txt, arquivo, prefixo, rebaixar=1):
    txt = re.sub(r"^(\s*[-*]) \[ \] ", r"\1 ☐ ", txt, flags=re.M)
    txt = re.sub(r"^(\s*[-*]) \[x\] ", r"\1 ☑ ", txt, flags=re.M | re.I)
    md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"],
                           extension_configs={"toc": {"slugify": lambda v, sep: f"{prefixo}-{slug(v)}"}})
    h = md.convert(txt)
    if rebaixar:
        h = re.sub(r"<(/?)h([1-5])\b", lambda m: f"<{m.group(1)}h{min(int(m.group(2)) + rebaixar, 6)}", h)
    h = re.sub(r"<thead>\s*<tr>\s*(?:<th[^>]*>\s*</th>\s*)+</tr>\s*</thead>", "", h)
    h = h.replace("<table>", '<div class="tabela-wrap"><table>').replace("</table>", "</table></div>")
    h = re.sub(r"<img ", '<img loading="lazy" ', h)
    return reescrever(h, arquivo, prefixo)


def intro_e_corpo(txt):
    """Separa o texto antes do primeiro '## ' (sem a imagem de abertura) do resto."""
    txt = re.sub(r"^!\[[^\]]*\]\([^)]*\)\s*$", "", txt, count=1, flags=re.M)
    m = re.search(r"^## ", txt, flags=re.M)
    return (txt[:m.start()], txt[m.start():]) if m else (txt, "")


# ------------------------------------------------------------------ dados
def conferencia(r):
    with open(os.path.join(RAIZ, r["pasta"], "3d", "conferencia.json"), encoding="utf-8") as f:
        return json.load(f)


def compra(r):
    txt = ler(f"{r['pasta']}/LISTA_DE_MATERIAIS.md")
    m = re.search(r"\*\*Para comprar agora:\*\* (R\$ [\d.,]+)", txt)
    menor = re.search(r"a compra cai para (R\$ [\d.,]+?)\.?(?:\s|$)", txt)
    if m and menor:
        num = lambda t: float(t[3:].replace(".", "").replace(",", "."))
        return f"R$ {br(int(num(menor.group(1)) + 0.5))} a {br(int(num(m.group(1)) + 0.5))}"   # meio sobe
    return m.group(1) if m else "—"


def br(v, casas=0):
    s = f"{v:,.{casas}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def tiles(r):
    c = conferencia(r)
    d = c["dimensoes_mm"]
    pecas = c["pecas_impressas"]
    total = sum(p["quantidade"] for p in pecas)
    pla = sum(p["massa_g"] * p["quantidade"] for p in pecas)
    t = [("Massa estimada", f"{br(c['massa_estimada_g'])} g", "pelo CAD"),
         ("Tamanho", f"{br(d['largura'])} x {br(d['comprimento'])}", f"x {br(d['altura'])} mm de altura"),
         ("Peças impressas", f"{total}", f"{len(pecas)} diferentes, ~{br(pla)} g de PLA"),
         ("Raio de giro", f"{br(c['raio_de_giro_mm']['valor'], 1)} mm", "linha pode estar a 115 mm da parede"),
         ("Para comprar", compra(r), "o resto vem do kit ou da escola")]
    return "".join(f'<div class="tile"><div class="rotulo">{a}</div><div class="valor">{b}</div>'
                   f'<div class="sub">{s}</div></div>' for a, b, s in t)


# ---------------------------------------------------------------- páginas
def cabecalho(titulo, descricao, ativo, com_3d=False):
    nav = [("index.html", "Início", "inicio")] + [(f"robo{r['n']}.html", f"Robô {r['n']}", f"robo{r['n']}")
                                                  for r in ROBOS] + [("regras.html", "Regras", "regras")]
    atual = ' aria-current="page"'
    links = "".join(f'<a href="{h}"{atual if k == ativo else ""}>{t}</a>' for h, t, k in nav)
    mapa = ('<script type="importmap">\n{ "imports": {\n'
            '  "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",\n'
            '  "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"\n} }\n</script>\n') if com_3d else ""
    return f"""<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(titulo)}</title>
<meta name="description" content="{html.escape(descricao, quote=True)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect x='8' y='20' width='48' height='26' rx='6' fill='%231baf7a'/%3E%3Ccircle cx='18' cy='48' r='8' fill='%230b0b0b'/%3E%3Ccircle cx='46' cy='48' r='8' fill='%230b0b0b'/%3E%3Cpath d='M22 20V10h20v10' fill='none' stroke='%23eb6834' stroke-width='5'/%3E%3C/svg%3E">
<link rel="stylesheet" href="assets/estilo.css">
{mapa}</head>
<body>
<header class="topo">
  <div class="topo-in">
    <a class="marca" href="index.html">🤖 OBR 2026 · 4 robôs</a>
    <nav class="nav" aria-label="Páginas">{links}</nav>
    <a class="gh" href="{REPO}" target="_blank" rel="noopener">GitHub</a>
    <button id="tema" class="tema" type="button">☾ Escuro</button>
  </div>
</header>
<main>
"""


def rodape():
    return f"""</main>
<footer>
  <p>Todos os arquivos (STL, 3D montado, esquemas, listas e geradores) estão no repositório:
  <a href="{REPO}" target="_blank" rel="noopener">github.com/murilo999-666/OBR-seguidor-de-linha</a>.</p>
  <p class="pequeno">Página gerada por <code>05-comum/gerar_site.py</code> a partir dos Markdown do repositório.
  Regras: Manual de Regras OBR 2026 v1.1 (julho/2026).</p>
</footer>
<script src="assets/app.js"></script>
</body>
</html>
"""


def pagina_robo(r):
    pasta, n = r["pasta"], r["n"]
    readme = ler(f"{pasta}/README.md")
    titulo, corpo = partes_md(readme)
    intro, resto = intro_e_corpo(corpo)
    intro_html = md_para_html(intro, f"{pasta}/README.md", "visao", rebaixar=0)
    intro_html = intro_html.replace("<p>", '<p class="lead">', 1)
    glb = copiar(f"{pasta}/3d/montagem/robo{n}_montado.glb")
    pecas = copiar(f"{pasta}/3d/montagem/robo{n}_pecas.json")
    img_iso = copiar(f"{pasta}/imagens/robo{n}_iso.png")
    sub = "".join(f'<a href="#{sid}">{t}</a>' for sid, t, _ in SECOES)

    partes = [cabecalho(f"{titulo} · OBR 2026", f"{titulo}: projeto completo para a OBR 2026 (Resgate, Nível 2).",
                        f"robo{n}", com_3d=True)]
    partes.append(f"""<section class="heroi" id="inicio" style="--cor: {r['cor']}">
  <div class="olho">Modelo {n} de 4 · para {html.escape(r['para'])}</div>
  <h1>{html.escape(titulo)}</h1>
  {intro_html}
  <p class="botoes">
    <a class="botao primario" href="{REPO}/tree/main/{pasta}" target="_blank" rel="noopener">Arquivos deste robô no GitHub</a>
    <a class="botao" href="{REPO}/tree/main/{pasta}/3d/imprimir" target="_blank" rel="noopener">STL para imprimir</a>
    <a class="botao" href="#montagem">Manual de montagem</a>
  </p>
  <div class="v3d" id="v3d">
    <div class="palco"><img class="fallback" src="{img_iso}" alt="{html.escape(titulo)} montado"></div>
    <div class="ctrl">
      <button type="button" data-acao="girar" class="ativo">⟳ Girar</button>
      <label>Passo <input type="range" data-acao="passo" min="0" max="9" value="0" aria-label="Passo da montagem"></label>
      <label>Explodir <input type="range" data-acao="explodir" min="0" max="1.6" step="0.05" value="0" aria-label="Vista explodida"></label>
    </div>
    <div class="info3d"><span data-info>Carregando o modelo 3D…</span><span>arraste para girar · role para aproximar</span></div>
  </div>
  <div class="tiles">{tiles(r)}</div>
</section>
<nav class="subnav" aria-label="Seções do robô">{sub}</nav>
""")
    for sid, nome, arq in SECOES:
        if arq is None:
            cartoes = []
            for svg, legenda in DIAGRAMAS:
                c = copiar(f"{pasta}/eletrica/{svg}")
                if c:
                    cartoes.append(f'<figure class="cartao fig"><a href="{c}" target="_blank" rel="noopener">'
                                   f'<img loading="lazy" src="{c}" alt="{html.escape(legenda)}"></a>'
                                   f'<figcaption>{html.escape(legenda)} · <a href="{c}" target="_blank" rel="noopener">'
                                   'abrir em tamanho grande</a></figcaption></figure>')
            partes.append(f'<section id="{sid}"><div class="olho">{nome}</div><h2>Diagramas elétricos</h2>'
                          f'<p class="nota">Gerados de <code>especificacao.py</code>. Clique para abrir em tamanho '
                          f'grande. A tabela de pinos está na <a href="#pinos">próxima seção</a>.</p>'
                          f'<div class="pilha">{"".join(cartoes)}</div></section>')
            continue
        caminho = f"{pasta}/{arq}"
        if sid == "visao":
            h1, h = "Visão geral", md_para_html(resto, caminho, sid)
        else:
            h1, texto = partes_md(ler(caminho))
            h = md_para_html(texto, caminho, sid)
        olho = f"Robô {n}" if sid == "visao" else nome
        partes.append(f'<section id="{sid}" class="md"><div class="olho">{olho}</div>'
                      f'<h2>{html.escape(h1)}</h2>{h}'
                      f'<p class="fonte">Arquivo: <a href="{REPO}/blob/main/{caminho}" target="_blank" rel="noopener">'
                      f'{caminho}</a></p></section>')
    partes.append(f"""<script type="module">
import {{ iniciarRobo }} from "./assets/visualizador3d.js";
iniciarRobo(document.getElementById("v3d"), {{ glb: "{glb}", pecas: "{pecas}" }})
  .catch((e) => {{ console.warn(e); document.getElementById("v3d").classList.add("sem3d"); }});
</script>
""")
    partes.append(rodape())
    return "".join(partes)


def pagina_inicio():
    titulo, corpo = partes_md(ler("README.md"))
    intro, resto = intro_e_corpo(corpo)
    intro = re.sub(r"^\*\*Página para apresentar:\*\*.*$", "", intro, flags=re.M)
    intro_html = md_para_html(intro, "README.md", "inicio", rebaixar=0).replace("<p>", '<p class="lead">', 1)
    familia = copiar("imagens/familia_4_robos.png")
    cartoes = []
    for r in ROBOS:
        img = copiar(f"{r['pasta']}/imagens/robo{r['n']}_iso.png")
        c = conferencia(r)
        lis = "".join(f"<li>{html.escape(i)}</li>" for i in r["itens"])
        cartoes.append(f"""<article class="cartao robo" style="--cor: {r['cor']}">
  <a href="robo{r['n']}.html" class="robo-img"><img loading="lazy" src="{img}" alt="{html.escape(r['nome'])}"></a>
  <div class="olho">Para {html.escape(r['para'])}</div>
  <h3><a href="robo{r['n']}.html">{html.escape(r['nome'])}</a></h3>
  <p class="nota">{html.escape(r['sub'])}</p>
  <ul class="limpa">{lis}</ul>
  <p class="nota">~{br(c['massa_estimada_g'])} g · comprar: <b>{compra(r)}</b></p>
  <a class="botao" href="robo{r['n']}.html">Abrir o Robô {r['n']} →</a>
</article>""")
    corpo_html = md_para_html(resto, "README.md", "inicio")
    return (cabecalho("OBR 2026 · 4 robôs para a Robótica de Resgate",
                      "Quatro projetos completos de robô para a OBR 2026 (Resgate, Nível 2): 3D, elétrica, "
                      "materiais, contas, montagem e estratégia.", "inicio")
            + f"""<section class="heroi">
  <div class="olho">OBR 2026 · Modalidade Prática · Resgate · Nível 2</div>
  <h1>{html.escape(titulo)}</h1>
  {intro_html}
  <p class="botoes">
    <a class="botao primario" href="{REPO}" target="_blank" rel="noopener">Ver todos os arquivos no GitHub</a>
    <a class="botao" href="#modelos">Os 4 modelos</a>
    <a class="botao" href="regras.html">Regras e conformidade</a>
  </p>
  <div class="heroi-img"><img src="{familia}" alt="Os 4 robôs lado a lado, do mais simples ao com visão"></div>
  <p class="legenda">Da esquerda para a direita: Robô 1 (Arduino), Robô 2 (ESP32), Robô 3 (ESP32-S3) e Robô 4 (Raspberry Pi), na mesma escala.</p>
</section>
<section id="modelos">
  <div class="olho">Escolha um</div>
  <h2>Os 4 modelos</h2>
  <div class="grade-robos">{''.join(cartoes)}</div>
</section>
<section class="md" id="detalhes">{corpo_html}</section>
""" + rodape())


def pagina_regras():
    partes = [cabecalho("Regras da OBR 2026 e conformidade dos 4 robôs",
                        "Resumo do Manual de Regras da OBR 2026 (Resgate, Nível 2) e a análise de cada robô.",
                        "regras")]
    for sid, caminho in REGRAS:
        t, texto = partes_md(ler(caminho))
        partes.append(f'<section id="{sid}" class="md"><h1>{html.escape(t)}</h1>{md_para_html(texto, caminho, sid)}'
                      f'<p class="fonte">Arquivo: <a href="{REPO}/blob/main/{caminho}" target="_blank" rel="noopener">'
                      f'{caminho}</a></p></section>')
    partes.append(rodape())
    return "".join(partes)


def main():
    if os.path.isdir(os.path.join(DOCS, "arquivos")):
        shutil.rmtree(os.path.join(DOCS, "arquivos"))
    os.makedirs(DOCS, exist_ok=True)
    paginas = {"index.html": pagina_inicio(), "regras.html": pagina_regras()}
    for r in ROBOS:
        paginas[f"robo{r['n']}.html"] = pagina_robo(r)
    for nome, conteudo in paginas.items():
        with open(os.path.join(DOCS, nome), "w", encoding="utf-8", newline="\n") as f:
            f.write(conteudo)
    open(os.path.join(DOCS, ".nojekyll"), "w").close()
    tam = sum(os.path.getsize(os.path.join(DOCS, *c.split("/"))) for c in COPIADOS.values())
    print(f"{len(paginas)} páginas, {len(COPIADOS)} arquivos copiados ({tam / 1e6:.1f} MB) em {DOCS}")


if __name__ == "__main__":
    main()
