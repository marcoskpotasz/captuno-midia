#!/usr/bin/env python3
"""Gera as artes (JPEG 1080x1350) de um post da Leva e Traz a partir de um JSON.

Uso (dentro de levaetraz/): python3 kit/render.py post.json saida.jpg
  - posts de 1 imagem geram saida.jpg
  - carrosséis geram saida-1.jpg, saida-2.jpg, ... (a lista de arquivos é impressa)

Campos comuns:
  tipo     servico | conteudo | foto            (servico leva rodapé com CTA; os outros, assinatura discreta)
  pilar    corporativo | turismo | familia | seguranca | gestao_escolar | institucional
  layout   veja LAYOUTS abaixo
  tema     claro | marinho | azul | laranja      (layouts de texto; padrão varia por layout)
  chip     selo curto        title  título (<em>...</em> destaca 1-3 palavras)
  subtitle 1 frase           bullets 2 a 4 itens curtos     cta  chamada curta (servico)
  foto     caminho relativo a levaetraz/ (ex.: "fotos/x.jpg" ou "fotos/ia/y.jpg")
  fotos    lista de 3 caminhos (mosaico)
  caption, alt_text

Layouts e campos específicos:
  so_foto       foto, sem texto. "marca": true põe um logo pequeno no canto (padrão: sem nada); "posicao" opcional sobrepõe o enquadramento do catálogo
  foto          foto em tela cheia + título. "posicao_texto": "base" (padrão) | "topo"
  foto_split    foto no topo, título e até 3 itens abaixo
  moldura       foto emoldurada estilo editorial + título curto
  mosaico       3 fotos ("fotos") + faixa com título
  checklist     foto vertical à esquerda + lista com caixas de seleção (bullets)
  frase         frase de impacto grande (title); "autor" opcional
  numero        "numero" gigante (ex.: "30 min") + title + subtitle. Só números confirmados ou de orientação prática
  mito_verdade  "mito" e "verdade" (textos)
  comparativo   "colunas": [{"nome": "Van", "linhas": ["até X lugares", ...]}, ...] (2 ou 3 colunas)
  dica          cartões numerados (bullets)
  classico      texto + itens + faixa de rota
  carrossel     capa (foto se houver "foto", senão frase) + "slides": [{"title","text"}] (3 a 6) + slide final
"""
import html, io, json, pathlib, re, shutil, sys

KIT = pathlib.Path(__file__).resolve().parent
ROOT = KIT.parent  # levaetraz/

NAVY, BLUE, ORANGE, MUTED, PAPER = "#12324F", "#2A5B87", "#F1A205", "#5B6B7B", "#F4F6F9"

TEMAS = {
    "claro":   {"bg": PAPER,  "fg": NAVY,   "em": BLUE,   "muted": MUTED,                  "label": BLUE,  "line": ORANGE, "logo": "logo.png",         "card": "#FFFFFF"},
    "marinho": {"bg": NAVY,   "fg": "#fff", "em": ORANGE, "muted": "rgba(255,255,255,.78)", "label": "#fff", "line": ORANGE, "logo": "logo-branco.png",  "card": "rgba(255,255,255,.07)"},
    "azul":    {"bg": BLUE,   "fg": "#fff", "em": ORANGE, "muted": "rgba(255,255,255,.82)", "label": "#fff", "line": ORANGE, "logo": "logo-branco.png",  "card": "rgba(255,255,255,.10)"},
    "laranja": {"bg": ORANGE, "fg": NAVY,   "em": "#fff", "muted": "rgba(18,50,79,.82)",   "label": NAVY,  "line": NAVY,   "logo": "logo-marinho.png", "card": "rgba(255,255,255,.22)"},
}

ROUTES = {
    "corporativo":    "M22 90 L250 90 L250 50 L520 50 L520 20 L900 20",
    "turismo":        "M22 90 C 200 90, 260 20, 460 40 S 720 90, 900 20",
    "familia":        "M22 80 C 160 20, 300 20, 420 70 S 700 100, 900 30",
    "seguranca":      "M22 90 L300 90 L300 30 L620 30 L620 70 L900 70",
    "gestao_escolar": "M22 90 L180 90 L180 55 L400 55 L400 85 L640 85 L640 20 L900 20",
    "institucional":  "M22 60 C 220 20, 380 100, 560 60 S 820 20, 900 40",
}

def tema(p, default="claro"):
    return TEMAS.get(p.get("tema") or default, TEMAS[default])

def css_base(t):
    return f"""
@font-face {{ font-family: "DM Sans"; src: url("{(KIT / 'fonts/DMSans.ttf').as_uri()}"); font-weight: 100 1000; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1350px; }}
body {{ font-family: "DM Sans", sans-serif; color: {t['fg']}; background: {t['bg']}; position: relative; overflow: hidden; }}
.logo {{ height: 92px; display: block; }}
.label {{ display: flex; align-items: center; gap: 16px; font-weight: 700; font-size: 22px; letter-spacing: 4px; text-transform: uppercase; color: {t['label']}; }}
.label::before {{ content: ""; width: 48px; height: 4px; background: {t['line']}; }}
h1 {{ font-weight: 800; line-height: 1.06; letter-spacing: -1.6px; }}
h1 em, .em {{ font-style: normal; color: {t['em']}; }}
.muted {{ color: {t['muted']}; }}
.top {{ position: absolute; left: 80px; right: 80px; top: 64px; display: flex; align-items: center; justify-content: space-between; }}
.since {{ font-size: 20px; font-weight: 600; letter-spacing: 4px; text-transform: uppercase; color: {t['muted']}; }}
.footer {{ position: absolute; left: 80px; right: 80px; bottom: 64px; display: flex; align-items: flex-end; justify-content: space-between; gap: 40px; border-top: 2px solid {ORANGE}; padding-top: 26px; color: #fff; }}
.cta {{ font-size: 33px; font-weight: 800; line-height: 1.15; max-width: 540px; }}
.contact {{ text-align: right; font-size: 22px; line-height: 1.5; font-weight: 500; white-space: nowrap; opacity: .85; }}
.contact b {{ font-weight: 700; font-size: 25px; }}
.sig {{ position: absolute; left: 80px; right: 80px; bottom: 60px; display: flex; align-items: center; justify-content: space-between; font-size: 22px; font-weight: 600; color: {t['muted']}; }}
.sig .logo {{ height: 64px; }}
.items {{ display: grid; }}
.item {{ display: grid; grid-template-columns: 62px 1fr; align-items: baseline; border-top: 1px solid #D5DCE4; padding: 20px 0; }}
.item:last-child {{ border-bottom: 1px solid #D5DCE4; }}
.item .n {{ font-size: 22px; font-weight: 700; color: {ORANGE}; letter-spacing: 1px; }}
.item .t {{ font-size: 29px; font-weight: 600; line-height: 1.25; }}
"""

def safe(text):
    t = html.escape(text or "")
    for tag in ("em", "br"):
        t = (t.replace(f"&lt;{tag}&gt;", f"<{tag}>").replace(f"&lt;/{tag}&gt;", f"</{tag}>")
              .replace(f"&lt;{tag}/&gt;", f"<{tag}/>"))
    return t

def tsize(title, sizes=(78, 70, 62, 54)):
    n = len(re.sub(r"</?em>", "", title or ""))
    return sizes[0] if n <= 34 else sizes[1] if n <= 48 else sizes[2] if n <= 64 else sizes[3]

def route_svg(pilar, w=920, h=110, color=BLUE, grid=True):
    g = ""
    if grid:
        g = "".join(f'<line x1="{x}" y1="0" x2="{x}" y2="110" stroke="#fff" stroke-opacity=".07"/>' for x in range(0, 921, 46))
        g += "".join(f'<line x1="0" y1="{y}" x2="920" y2="{y}" stroke="#fff" stroke-opacity=".07"/>' for y in range(5, 110, 35))
    d = ROUTES.get(pilar, ROUTES["corporativo"])
    pts = re.findall(r"(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)", d)
    (x0, y0), (x1, y1) = pts[0], pts[-1]
    return (f'<svg viewBox="0 0 920 110" width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg">{g}'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="2" stroke-dasharray="10 12"/>'
            f'<circle cx="{x0}" cy="{y0}" r="12" fill="{NAVY}" stroke="#fff" stroke-width="4"/>'
            f'<circle cx="{x1}" cy="{y1}" r="16" fill="{ORANGE}"/><circle cx="{x1}" cy="{y1}" r="6" fill="{NAVY}"/></svg>')

def items_html(bullets, n=4):
    return "".join(f'<div class="item"><span class="n">{i+1:02d}</span><span class="t">{safe(b)}</span></div>'
                   for i, b in enumerate((bullets or [])[:n]))

def logo(name="logo.png", cls="logo"):
    return f'<img class="{cls}" src="{(KIT / name).as_uri()}">'

def footer(cta):
    return (f'<div class="footer"><div class="cta">{safe(cta)}</div>'
            f'<div class="contact"><b>levaetraztransporte.com.br</b><br>@levaetraz.transporte</div></div>')

def sig(t):
    return f'<div class="sig">{logo(t["logo"])}<span>@levaetraz.transporte</span></div>'

def closing(p, t, navy_band=True):
    """Serviço: rodapé com CTA (sobre faixa marinho). Conteúdo: assinatura discreta."""
    if p.get("tipo") == "servico" and p.get("cta"):
        band = f'<div style="position:absolute;left:0;right:0;bottom:0;height:200px;background:{NAVY}"></div>' if navy_band else ""
        return band + footer(p["cta"])
    return sig(t)

def photo(rel, override=None):
    pth = (ROOT / rel).resolve()
    if not pth.exists():
        raise SystemExit(f"foto não encontrada: {rel}")
    pos = "center center"
    for cat in (ROOT / "fotos" / "fotos.json", ROOT / "fotos" / "ia" / "fotos.json"):
        if cat.exists():
            for f in json.loads(cat.read_text(encoding="utf-8")):
                if pathlib.Path(f["arquivo"]).name == pth.name:
                    pos = f.get("posicao", pos)
    if override:
        pos = override
    return f"url('{pth.as_uri()}') {pos} / cover no-repeat"

def page(t, body, css="", cls=""):
    return (f'<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>{css_base(t)}{css}</style></head>'
            f'<body class="{cls}">{body}</body></html>')

# ---------------- layouts ----------------

def so_foto(p):
    t = TEMAS["marinho"]
    mark = ""
    if p.get("marca"):
        mark = (f'<div style="position:absolute;right:48px;bottom:48px;background:rgba(18,50,79,.55);padding:14px 20px;border-radius:6px">'
                f'{logo("logo-branco.png")}</div>')
    css = f".bg {{ position:absolute; inset:0; background:{photo(p['foto'], p.get('posicao'))}; }} .logo {{ height: 54px; }}"
    return page(t, f'<div class="bg"></div>{mark}', css)

def foto(p):
    t = TEMAS["marinho"]
    topo = p.get("posicao_texto") == "topo"
    grad = ("linear-gradient(0deg, rgba(18,50,79,.10) 0%, rgba(18,50,79,.15) 35%, rgba(18,50,79,.88) 62%, #12324F 82%)" if topo else
            "linear-gradient(180deg, rgba(18,50,79,.75) 0%, rgba(18,50,79,.15) 20%, rgba(18,50,79,.2) 38%, rgba(18,50,79,.9) 62%, #12324F 80%)")
    servico = p.get("tipo") == "servico"
    pos = "top: 220px;" if topo else ("bottom: 250px;" if servico else "bottom: 180px;")
    css = f"""
    .bg {{ position:absolute; inset:0; background:{photo(p['foto'])}; }}
    .shade {{ position:absolute; inset:0; background:{grad}; }}
    .content {{ position:absolute; left:80px; right:80px; {pos} }}
    h1 {{ font-size:{tsize(p['title'], (80, 72, 64, 56))}px; margin-top:26px; max-width:920px; }}
    .sub {{ font-size:30px; line-height:1.38; margin-top:24px; max-width:860px; }}
    """
    top = f'<div class="top">{logo("logo-branco.png")}<div class="since">Desde 1997 · São Paulo</div></div>'
    if topo:
        top = f'<div class="top">{logo("logo-branco.png")}</div>'
        css += ".top { top: auto; bottom: 64px; justify-content: flex-start; }"
    end = footer(p["cta"]) if servico and p.get("cta") else ("" if topo else f'<div class="sig"><span></span><span>@levaetraz.transporte</span></div>')
    if topo and servico:
        end = ""  # no topo o CTA vai no subtítulo/legenda; rodapé = logo
    return page(t, f'<div class="bg"></div><div class="shade"></div>{top}'
                   f'<div class="content"><div class="label">{safe(p.get("chip"))}</div><h1>{safe(p["title"])}</h1>'
                   f'<p class="sub muted">{safe(p.get("subtitle"))}</p></div>{end}', css)

def foto_split(p):
    t = TEMAS["claro"]
    css = f"""
    .ph {{ position:absolute; left:0; right:0; top:0; height:560px; background:{photo(p['foto'])}; clip-path: polygon(0 0, 100% 0, 100% 86%, 0 100%); }}
    .badge {{ position:absolute; left:60px; top:52px; background:#fff; padding:18px 26px; border-radius:6px; box-shadow:0 8px 30px rgba(0,0,0,.18); }}
    .badge .logo {{ height:70px; }}
    .content {{ position:absolute; left:80px; right:80px; top:600px; }}
    h1 {{ font-size:{tsize(p['title'], (66, 60, 54, 48))}px; margin-top:22px; max-width:920px; }}
    .sub {{ font-size:28px; line-height:1.38; margin-top:18px; max-width:900px; }}
    .items {{ margin-top:26px; width:920px; }} .item {{ padding:15px 0; }} .item .t {{ font-size:27px; }}
    .footer {{ bottom: 44px; border-top: none; padding-top: 0; }}
    """
    end = closing(p, t)
    if p.get("tipo") == "servico" and p.get("cta"):
        end = f'<div style="position:absolute;left:0;right:0;bottom:0;height:190px;background:{NAVY}"></div>' + footer(p["cta"])
    return page(t, f'<div class="ph"></div><div class="badge">{logo()}</div>'
                   f'<div class="content"><div class="label">{safe(p.get("chip"))}</div><h1>{safe(p["title"])}</h1>'
                   f'<p class="sub muted">{safe(p.get("subtitle"))}</p><div class="items">{items_html(p.get("bullets"), 3)}</div></div>{end}', css)

def moldura(p):
    t = tema(p, "claro")
    css = f"""
    .frame {{ position:absolute; left:80px; right:80px; top:80px; height:820px; background:{photo(p['foto'])}; border:14px solid #fff; box-shadow:0 18px 50px rgba(18,50,79,.22); }}
    .tag {{ position:absolute; left:80px; top:80px; background:{ORANGE}; color:{NAVY}; font-weight:800; font-size:20px; letter-spacing:3px; text-transform:uppercase; padding:14px 22px; }}
    .content {{ position:absolute; left:80px; right:80px; top:950px; }}
    h1 {{ font-size:{tsize(p['title'], (60, 54, 48, 44))}px; max-width:920px; }}
    .sub {{ font-size:27px; line-height:1.38; margin-top:16px; max-width:900px; }}
    .sig {{ bottom: 50px; }}
    """
    end = closing(p, t, navy_band=False) if p.get("tipo") != "servico" else sig(t)
    return page(t, f'<div class="frame"></div><div class="tag">{safe(p.get("chip"))}</div>'
                   f'<div class="content"><h1>{safe(p["title"])}</h1><p class="sub muted">{safe(p.get("subtitle"))}</p></div>{end}', css)

def mosaico(p):
    t = tema(p, "marinho")
    f = (p.get("fotos") or [p.get("foto")] * 3)[:3]
    css = f"""
    .a {{ position:absolute; left:0; top:0; width:640px; height:900px; background:{photo(f[0])}; }}
    .b {{ position:absolute; left:652px; top:0; right:0; height:444px; background:{photo(f[1])}; }}
    .c {{ position:absolute; left:652px; top:456px; right:0; height:444px; background:{photo(f[2])}; }}
    .band {{ position:absolute; left:0; right:0; top:900px; bottom:0; background:{t['bg']}; border-top:8px solid {ORANGE}; }}
    .content {{ position:absolute; left:80px; right:80px; top:960px; }}
    h1 {{ font-size:{tsize(p['title'], (62, 56, 50, 46))}px; margin-top:18px; max-width:920px; }}
    .sig {{ bottom: 48px; }} .sig .logo {{ height: 56px; }}
    """
    return page(t, f'<div class="a"></div><div class="b"></div><div class="c"></div><div class="band"></div>'
                   f'<div class="content"><div class="label">{safe(p.get("chip"))}</div><h1>{safe(p["title"])}</h1></div>{sig(t)}', css)

def checklist(p):
    t = TEMAS["claro"]
    rows = "".join(f'<div class="ck"><span class="box">✓</span><span>{safe(b)}</span></div>' for b in (p.get("bullets") or [])[:5])
    css = f"""
    .ph {{ position:absolute; left:0; top:0; bottom:0; width:400px; background:{photo(p['foto'])}; }}
    .ph::after {{ content:""; position:absolute; inset:0; background:linear-gradient(90deg, rgba(18,50,79,.0) 60%, rgba(18,50,79,.35)); }}
    .side {{ position:absolute; left:400px; top:0; bottom:0; width:16px; background:{ORANGE}; }}
    .content {{ position:absolute; left:476px; right:70px; top:110px; }}
    .logo {{ height:66px; }}
    .label {{ margin-top:70px; font-size:20px; }}
    h1 {{ font-size:{tsize(p['title'], (58, 52, 47, 43))}px; margin-top:22px; }}
    .list {{ margin-top:44px; display:grid; gap:22px; }}
    .ck {{ display:grid; grid-template-columns:52px 1fr; gap:18px; align-items:start; font-size:28px; font-weight:600; line-height:1.28; }}
    .box {{ width:44px; height:44px; border:3px solid {BLUE}; border-radius:6px; color:{ORANGE}; font-weight:900; font-size:30px; display:grid; place-items:center; }}
    .sig {{ left:476px; right:70px; justify-content:flex-end; }}
    """
    return page(t, f'<div class="ph"></div><div class="side"></div>'
                   f'<div class="content">{logo()}<div class="label">{safe(p.get("chip"))}</div><h1>{safe(p["title"])}</h1>'
                   f'<div class="list">{rows}</div></div><div class="sig"><span>@levaetraz.transporte</span></div>', css)

def frase(p):
    t = tema(p, "azul")
    autor = f'<div class="autor">{safe(p["autor"])}</div>' if p.get("autor") else ""
    css = f"""
    .q {{ position:absolute; left:64px; top:150px; font-size:300px; font-weight:800; line-height:1; color:{t['line']}; opacity:.9; }}
    .content {{ position:absolute; left:90px; right:90px; top:420px; }}
    h1 {{ font-size:{tsize(p['title'], (88, 80, 72, 62))}px; line-height:1.1; }}
    .autor {{ margin-top:40px; font-size:26px; font-weight:700; letter-spacing:3px; text-transform:uppercase; color:{t['muted']}; }}
    .lines {{ position:absolute; left:80px; bottom:170px; opacity:.85; }}
    """
    return page(t, f'<div class="q">“</div><div class="content"><h1>{safe(p["title"])}</h1>{autor}</div>'
                   f'<div class="lines">{route_svg(p.get("pilar"), 600, 72, NAVY if p.get("tema") in ("azul", "laranja") else BLUE, False)}</div>{sig(t)}', css)

def numero(p):
    t = tema(p, "laranja")
    css = f"""
    .top {{ top: 70px; }} .logo {{ height: 76px; }}
    .num {{ position:absolute; left:70px; right:70px; top:250px; font-size:{260 if len(p.get('numero','')) <= 4 else 200}px; font-weight:800; letter-spacing:-8px; line-height:1; }}
    .content {{ position:absolute; left:80px; right:80px; top:600px; }}
    h1 {{ font-size:{tsize(p['title'], (66, 60, 54, 48))}px; max-width:900px; }}
    .rule {{ width:120px; height:6px; background:{t['line'] if p.get('tema') != 'laranja' else NAVY}; margin:34px 0; }}
    .sub {{ font-size:32px; line-height:1.42; max-width:880px; }}
    """
    end = closing(p, t)
    return page(t, f'<div class="top">{logo(t["logo"])}<div class="since">{safe(p.get("chip"))}</div></div>'
                   f'<div class="num">{safe(p.get("numero"))}</div>'
                   f'<div class="content"><h1>{safe(p["title"])}</h1><div class="rule"></div><p class="sub muted">{safe(p.get("subtitle"))}</p></div>{end}', css)

def mito_verdade(p):
    t = TEMAS["claro"]
    css = f"""
    .m {{ position:absolute; left:0; right:0; top:0; height:600px; background:{NAVY}; color:#fff; padding:70px 80px; }}
    .v {{ position:absolute; left:0; right:0; top:600px; bottom:0; padding:70px 80px; }}
    .tag {{ display:inline-block; font-weight:800; font-size:24px; letter-spacing:5px; padding:12px 22px; }}
    .m .tag {{ background:rgba(255,255,255,.12); color:#fff; }}
    .v .tag {{ background:{ORANGE}; color:{NAVY}; }}
    .m p {{ margin-top:60px; font-size:{tsize(p.get("mito"), (74, 66, 58, 50))}px; font-weight:800; line-height:1.12; letter-spacing:-1px; text-decoration: line-through; text-decoration-color:{ORANGE}; text-decoration-thickness:6px; }}
    .v p {{ margin-top:40px; font-size:44px; font-weight:600; line-height:1.36; max-width:900px; }}
    .m .logo {{ position:absolute; right:80px; top:64px; height:62px; }}
    """
    return page(t, f'<div class="m">{logo("logo-branco.png")}<span class="tag">MITO</span><p>{safe(p.get("mito"))}</p></div>'
                   f'<div class="v"><span class="tag">VERDADE</span><p>{safe(p.get("verdade"))}</p></div>'
                   f'<div class="sig"><span class="muted">{safe(p.get("chip"))}</span><span>@levaetraz.transporte</span></div>', css)

def comparativo(p):
    t = tema(p, "claro")
    cols = p.get("colunas", [])[:3]
    cells = "".join(f'<div class="col"><div class="hd">{safe(c["nome"])}</div>' + "".join(f'<div class="row">{safe(r)}</div>' for r in c.get("linhas", [])[:4]) + '</div>' for c in cols)
    css = f"""
    .content {{ position:absolute; left:80px; right:80px; top:220px; }}
    h1 {{ font-size:{tsize(p['title'], (68, 62, 56, 50))}px; margin-top:24px; }}
    .sub {{ font-size:29px; margin-top:18px; line-height:1.38; }}
    .grid {{ display:grid; grid-template-columns:repeat({len(cols)}, 1fr); gap:20px; margin-top:60px; }}
    .col {{ background:{t['card']}; border-top:8px solid {BLUE}; box-shadow:0 10px 30px rgba(18,50,79,.08); }}
    .col:nth-child(2) {{ border-top-color:{ORANGE}; }}
    .hd {{ font-size:40px; font-weight:800; padding:34px 28px 24px; }}
    .row {{ font-size:29px; font-weight:500; line-height:1.3; padding:24px 28px; border-top:1px solid #E3E8EE; }}
    """
    end = closing(p, t)
    return page(t, f'<div class="top">{logo(t["logo"])}<div class="since">{safe(p.get("chip"))}</div></div>'
                   f'<div class="content"><h1>{safe(p["title"])}</h1><p class="sub muted">{safe(p.get("subtitle"))}</p><div class="grid">{cells}</div></div>{end}', css)

def dica(p):
    t = tema(p, "marinho")
    cards = "".join(f'<div class="card"><span class="n">{i+1}</span><span class="t">{safe(b)}</span></div>'
                    for i, b in enumerate((p.get("bullets") or [])[:4]))
    css = f"""
    .content {{ position:absolute; left:80px; right:80px; top:250px; bottom:{250 if p.get('tipo') == 'servico' else 180}px; display:flex; flex-direction:column; }}
    h1 {{ font-size:{tsize(p['title'], (80, 72, 64, 56))}px; margin-top:30px; max-width:920px; }}
    .sub {{ font-size:31px; line-height:1.38; margin-top:24px; max-width:880px; }}
    .cards {{ margin-top:auto; display:grid; gap:18px; }}
    .card {{ display:grid; grid-template-columns:80px 1fr; gap:10px; align-items:center; background:{t['card']}; border-left:6px solid {t['line']}; padding:26px 30px; border-radius:4px; }}
    .card .n {{ font-size:46px; font-weight:800; color:{t['em'] if p.get('tema') == 'laranja' else ORANGE}; }}
    .card .t {{ font-size:31px; font-weight:600; line-height:1.28; }}
    """
    end = footer(p["cta"]) if p.get("tipo") == "servico" and p.get("cta") else sig(t)
    return page(t, f'<div class="top">{logo(t["logo"])}<div class="since">Desde 1997 · São Paulo</div></div>'
                   f'<div class="content"><div class="label">{safe(p.get("chip"))}</div><h1>{safe(p["title"])}</h1>'
                   f'<p class="sub muted">{safe(p.get("subtitle"))}</p><div class="cards">{cards}</div></div>{end}', css)

def classico(p):
    t = TEMAS["claro"]
    css = f"""
    .content {{ position:absolute; left:80px; right:80px; top:236px; }}
    h1 {{ font-size:{tsize(p['title'])}px; margin-top:30px; max-width:920px; }}
    .sub {{ font-size:31px; line-height:1.38; margin-top:28px; max-width:880px; }}
    .items {{ margin-top:44px; width:860px; }}
    .panel {{ position:absolute; left:0; right:0; bottom:0; height:380px; background:{NAVY}; clip-path: polygon(0 60px, 100% 0, 100% 100%, 0 100%); }}
    .lines {{ position:absolute; left:80px; bottom:196px; }}
    """
    end = footer(p.get("cta") or "Leva e Traz Transporte")
    return page(t, f'<div class="top">{logo()}<div class="since">Desde 1997 · São Paulo</div></div>'
                   f'<div class="content"><div class="label">{safe(p.get("chip"))}</div><h1>{safe(p["title"])}</h1>'
                   f'<p class="sub muted">{safe(p.get("subtitle"))}</p><div class="items">{items_html(p.get("bullets"))}</div></div>'
                   f'<div class="panel"></div><div class="lines">{route_svg(p.get("pilar"))}</div>{end}', css)

def slide(p, i, total, s):
    t = TEMAS["claro"] if i % 2 == 0 else tema({"tema": p.get("tema_slides", "claro")}, "claro")
    css = f"""
    .logo {{ height:70px; }}
    .count {{ font-size:24px; font-weight:700; color:{t['muted']}; letter-spacing:2px; }}
    .big {{ position:absolute; left:72px; top:240px; font-size:230px; font-weight:800; color:{ORANGE if t is TEMAS['claro'] else t['em']}; line-height:1; letter-spacing:-6px; }}
    .content {{ position:absolute; left:80px; right:80px; top:540px; }}
    h1 {{ font-size:{tsize(s['title'], (78, 70, 62, 56))}px; max-width:920px; }}
    .rule {{ width:90px; height:5px; background:{t['line']}; margin-top:34px; }}
    .txt {{ font-size:40px; line-height:1.42; margin-top:34px; max-width:900px; }}
    .next {{ position:absolute; right:80px; bottom:64px; font-size:24px; font-weight:700; letter-spacing:1px; color:{t['muted']}; }}
    """
    return page(t, f'<div class="top">{logo(t["logo"])}<div class="count">{i:02d} / {total:02d}</div></div>'
                   f'<div class="big">{i-1:02d}</div>'
                   f'<div class="content"><h1>{safe(s["title"])}</h1><div class="rule"></div><p class="txt muted">{safe(s.get("text"))}</p></div>'
                   f'<div class="next">Arraste →</div>', css)

def slide_cta(p, total):
    t = TEMAS["marinho"]
    css = f"""
    .count {{ font-size:24px; font-weight:700; color:rgba(255,255,255,.6); letter-spacing:2px; }}
    .content {{ position:absolute; left:80px; right:80px; top:330px; }}
    h1 {{ font-size:{tsize(p.get('cta') or '', (80, 74, 66, 58))}px; margin-top:28px; }}
    .sub {{ font-size:31px; line-height:1.4; margin-top:28px; max-width:860px; }}
    .lines {{ position:absolute; left:80px; bottom:250px; }}
    """
    return page(t, f'<div class="top">{logo("logo-branco.png")}<div class="count">{total:02d} / {total:02d}</div></div>'
                   f'<div class="content"><div class="label">Leva e Traz Transporte</div><h1>{safe(p.get("cta") or "Salve este post e compartilhe")}</h1>'
                   f'<p class="sub muted">{safe(p.get("cta_sub") or "Precisa de transporte? Peça um orçamento sem compromisso pelo link da bio.")}</p></div>'
                   f'<div class="lines">{route_svg(p.get("pilar"))}</div>{footer("Desde 1997 em São Paulo")}', css)

def carrossel(p):
    slides = p["slides"][:6]
    total = len(slides) + 2
    cover = dict(p, tipo="conteudo")
    pages = [foto(cover) if p.get("foto") else frase(dict(cover, tema=p.get("tema") or "azul"))]
    pages += [slide(p, i + 2, total, s) for i, s in enumerate(slides)]
    pages.append(slide_cta(p, total))
    return pages

LAYOUTS = {"so_foto": so_foto, "foto": foto, "foto_split": foto_split, "moldura": moldura, "mosaico": mosaico,
           "checklist": checklist, "frase": frase, "numero": numero, "mito_verdade": mito_verdade,
           "comparativo": comparativo, "dica": dica, "classico": classico}

# ---------------- render ----------------

def find_browser():
    for b in ("google-chrome", "chromium", "chromium-browser"):
        if shutil.which(b):
            return shutil.which(b)
    return None

def shoot(pages, outs):
    from playwright.sync_api import sync_playwright
    from PIL import Image
    tmp = KIT / "_render.html"
    with sync_playwright() as pw:
        exe = find_browser()
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        pg = browser.new_page(viewport={"width": 1080, "height": 1350})
        for h, out in zip(pages, outs):
            tmp.write_text(h, encoding="utf-8")
            pg.goto(tmp.as_uri()); pg.wait_for_timeout(500)
            Image.open(io.BytesIO(pg.screenshot(type="png"))).convert("RGB").save(out, "JPEG", quality=90, optimize=True)
            print("ok", out)
        browser.close()
    tmp.unlink(missing_ok=True)

def main(src, out):
    p = json.loads(pathlib.Path(src).read_text(encoding="utf-8"))
    layout = p.get("layout", "classico")
    if layout == "carrossel":
        pages = carrossel(p)
        stem = out[:-4] if out.lower().endswith(".jpg") else out
        outs = [f"{stem}-{i+1}.jpg" for i in range(len(pages))]
    else:
        pages = [LAYOUTS[layout](p)]
        outs = [out]
    shoot(pages, outs)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
