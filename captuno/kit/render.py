#!/usr/bin/env python3
"""Gera as artes de um post da Captuno (@captuno.oficial) a partir de um JSON.

Uso (dentro de captuno/):
  python3 kit/render.py fila/post.json fila/post.jpg
  - formato "imagem"    -> post.jpg (1080x1350)
  - formato "carrossel" -> post-1.jpg, post-2.jpg, ... (1080x1350)
  - formato "video"     -> post.mp4 (1080x1920, ~3 s por cena) + post-capa.jpg (capa do Reels)
  A lista de arquivos gerados é impressa no fim.

Campos comuns:
  tipo        conteudo | servico
  formato     imagem | carrossel | video
  layout      (imagem) frase | numero | lista | mito_verdade | comparativo | pergunta | chat | citacao | oferta
              (carrossel e video) usam "slides" e ignoram layout
  identidade  noite | violeta | papel | lima | editorial | dados | grade   (muda cores E tipografia)
  chip        selo curto (ex.: "Gestão escolar")
  title       título; <em>palavra</em> destaca 1 a 3 palavras
  subtitle    1 a 2 frases
  fonte       fonte do dado (obrigatória quando houver número ou estudo), ex.: "Inep, Censo Escolar 2024"
  cta         só em servico (ex.: "Raio-X grátis no link da bio")
  caption, alt_text

Campos por layout (imagem):
  numero        "numero": "8 em 10" | "47%" ...  + title + subtitle + fonte
  lista         "bullets": 3 a 5 itens (até ~70 caracteres cada)
  mito_verdade  "mito", "verdade"
  comparativo   "colunas": [{"nome": "...", "linhas": ["...", "..."]}, {...}]  (2 colunas, até 4 linhas)
  pergunta      "opcoes": 3 ou 4 alternativas (enquete para comentários)
  chat          "mensagens": [{"de": "familia"|"escola", "texto": "...", "hora": "22:07"}] (até 5)
  citacao       "citacao", "autor", "obra" (só citações verificadas, curtas)
  oferta        "bullets" (2 a 4) + cta  (para posts de serviço)
  frase         só title + subtitle

Carrossel e vídeo:
  "slides": [{"kicker": "opcional", "title": "...", "text": "...", "numero": "opcional", "fonte": "opcional"}]
  carrossel: 4 a 8 slides internos + capa (title/subtitle) + slide final automático (salvar/compartilhar ou CTA)
  vídeo: 3 a 6 cenas; a capa (title) é a 1ª cena; a cena final traz @captuno.oficial
"""
import html, json, pathlib, re, shutil, subprocess, sys, os

KIT = pathlib.Path(__file__).resolve().parent
FONTS = KIT / "fonts"

INK, PRIMARY, LIME, SOFT = "#0F0D2B", "#4B3BFF", "#D4F542", "#ECEAFE"

ID = {
  "noite":    dict(bg=INK, fg="#FFFFFF", muted="rgba(255,255,255,.74)", em=LIME, card="rgba(255,255,255,.07)", line=LIME,
                   head="Manrope", hw=800, body="Inter", label="Inter", deco="rings", logo="light"),
  "violeta":  dict(bg=PRIMARY, fg="#FFFFFF", muted="rgba(255,255,255,.82)", em=LIME, card="rgba(255,255,255,.12)", line=LIME,
                   head="Manrope", hw=800, body="Inter", label="Inter", deco="rings", logo="light"),
  "papel":    dict(bg="#F6F2E9", fg=INK, muted="#4E4A63", em=PRIMARY, card="#FFFFFF", line=PRIMARY,
                   head="Fraunces", hw=600, body="Inter", label="IBM Plex Mono", deco="rule", logo="dark"),
  "lima":     dict(bg=LIME, fg=INK, muted="#2D3A10", em=PRIMARY, card="rgba(255,255,255,.55)", line=INK,
                   head="Space Grotesk", hw=700, body="Inter", label="Space Grotesk", deco="blocks", logo="dark"),
  "editorial":dict(bg="#FFFFFF", fg="#111111", muted="#55535F", em=PRIMARY, card="#F3F2F7", line="#111111",
                   head="DM Serif Display", hw=400, body="Inter", label="IBM Plex Mono", deco="rule", logo="dark"),
  "dados":    dict(bg="#101014", fg="#F2F2F2", muted="rgba(242,242,242,.7)", em=LIME, card="rgba(255,255,255,.06)", line=LIME,
                   head="Space Grotesk", hw=700, body="Inter", label="IBM Plex Mono", deco="grid", logo="light"),
  "grade":    dict(bg=SOFT, fg=INK, muted="#4E4A63", em=PRIMARY, card="#FFFFFF", line=PRIMARY,
                   head="Manrope", hw=800, body="Inter", label="Space Grotesk", deco="grid", logo="dark"),
}

FONT_FILES = [("Manrope", 500, "manrope-latin-500-normal"), ("Manrope", 700, "manrope-latin-700-normal"), ("Manrope", 800, "manrope-latin-800-normal"),
  ("Inter", 400, "inter-latin-400-normal"), ("Inter", 500, "inter-latin-500-normal"), ("Inter", 600, "inter-latin-600-normal"), ("Inter", 700, "inter-latin-700-normal"),
  ("Fraunces", 400, "fraunces-latin-400-normal"), ("Fraunces", 600, "fraunces-latin-600-normal"), ("Fraunces", 700, "fraunces-latin-700-normal"),
  ("Space Grotesk", 500, "space-grotesk-latin-500-normal"), ("Space Grotesk", 700, "space-grotesk-latin-700-normal"),
  ("IBM Plex Mono", 400, "ibm-plex-mono-latin-400-normal"), ("IBM Plex Mono", 600, "ibm-plex-mono-latin-600-normal"),
  ("DM Serif Display", 400, "dm-serif-display-latin-400-normal")]

def fonts_css():
    out = ""
    for fam, w, f in FONT_FILES:
        out += f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:normal;src:url('file://{FONTS}/{f}.woff2') format('woff2');}}\n"
    out += f"@font-face{{font-family:'DM Serif Display';font-style:italic;src:url('file://{FONTS}/dm-serif-display-latin-400-italic.woff2') format('woff2');}}\n"
    out += f"@font-face{{font-family:'Fraunces';font-style:italic;font-weight:400;src:url('file://{FONTS}/fraunces-latin-400-italic.woff2') format('woff2');}}\n"
    return out

def esc(s): return html.escape(s or "", quote=False)
def rich(s):  # permite só <em> no título
    s = esc(s)
    return s.replace("&lt;em&gt;", "<em>").replace("&lt;/em&gt;", "</em>")

def logo(t, size=1.0):
    c = "#FFFFFF" if t["logo"] == "light" else INK
    dot = LIME if t["logo"] == "light" else PRIMARY
    s = int(48 * size)
    return f'''<div class="logo"><svg width="{s}" height="{s}" viewBox="0 0 48 48" fill="none" stroke-linecap="round"><path d="M25 18.8A6 6 0 1 0 27.64 26.05" stroke="{c}" stroke-width="4.5"/><path d="M28.25 13.18A12.5 12.5 0 1 0 33.75 28.28" stroke="{c}" stroke-width="4.5"/><path d="M31.5 7.55A19 19 0 1 0 39.86 30.5" stroke="{c}" stroke-width="4.5"/><circle cx="36.6" cy="18.7" r="4" fill="{dot}"/></svg><span style="font-size:{int(34*size)}px;color:{c}">captuno</span></div>'''

def deco(t, w, h):
    d = t["deco"]
    if d == "rings":
        r = int(max(w, h) * .55)
        return f'<div style="position:absolute;right:-{int(r*.45)}px;top:-{int(r*.35)}px;width:{r}px;height:{r}px;border-radius:50%;border:{int(r*.09)}px solid {t["card"]};box-sizing:border-box"></div>'
    if d == "grid":
        return f'<div style="position:absolute;inset:0;background-image:linear-gradient({t["card"]} 2px,transparent 2px),linear-gradient(90deg,{t["card"]} 2px,transparent 2px);background-size:90px 90px;opacity:.9"></div>'
    if d == "blocks":
        return f'<div style="position:absolute;right:0;bottom:0;width:38%;height:22%;background:{INK};opacity:.06"></div><div style="position:absolute;left:0;top:0;width:100%;height:14px;background:{INK}"></div>'
    return f'<div style="position:absolute;left:80px;right:80px;top:150px;height:3px;background:{t["line"]}"></div>'

def css(t, w, h):
    return f"""{fonts_css()}
*{{box-sizing:border-box}} body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:{t['bg']};color:{t['fg']};font-family:'{t['body']}',sans-serif}}
.page{{position:relative;width:{w}px;height:{h}px;overflow:hidden;background:{t['bg']}}}
.wrap{{position:absolute;inset:80px;display:flex;flex-direction:column;gap:34px}}
.top{{display:flex;justify-content:space-between;align-items:center}}
.logo{{display:flex;align-items:center;gap:12px;font-family:'Manrope';font-weight:800;letter-spacing:-.02em}}
.chip{{font-family:'{t['label']}';font-weight:600;font-size:25px;letter-spacing:.08em;text-transform:uppercase;color:{t['em'] if t['logo']=='dark' else t['fg']};border:2px solid {t['line']};padding:10px 20px;border-radius:999px}}
h1,h2{{margin:0;font-family:'{t['head']}';font-weight:{t['hw']};letter-spacing:{'-.03em' if t['head'] in ('Manrope','Space Grotesk') else '-.01em'};line-height:1.04}}
h1 em,h2 em{{font-style:{'italic' if t['head'] in ('Fraunces','DM Serif Display') else 'normal'};color:{t['em']}}}
p{{margin:0;font-size:36px;line-height:1.42;color:{t['muted']}}}
.label{{font-family:'{t['label']}';font-size:24px;letter-spacing:.1em;text-transform:uppercase;color:{t['em'] if t['logo']=='dark' else t['line']}}}
.card{{background:{t['card']};border-radius:26px;padding:34px 38px}}
.fonte{{font-family:'{t['label']}';font-size:21px;color:{t['muted']};letter-spacing:.02em}}
.foot{{display:flex;justify-content:space-between;align-items:center;font-family:'{t['label']}';font-size:23px;color:{t['muted']}}}
.grow{{flex:1;min-height:0;display:flex;flex-direction:column;justify-content:center;gap:28px}}
.item{{display:flex;gap:26px;align-items:flex-start;font-size:35px;line-height:1.35}}
.n{{flex:none;width:58px;height:58px;border-radius:50%;background:{t['em']};color:{t['bg'] if t['logo']=='dark' else INK};display:flex;align-items:center;justify-content:center;font-family:'{t['head']}';font-weight:700;font-size:28px}}
.cta{{display:flex;justify-content:space-between;align-items:center;background:{LIME if t['bg']!=LIME else INK};color:{INK if t['bg']!=LIME else '#fff'};padding:30px 38px;border-radius:22px;font-family:'Manrope';font-weight:800;font-size:36px}}
"""

def doc(t, w, h, inner):
    return f'<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><style>{css(t,w,h)}</style></head><body><div class="page">{deco(t,w,h)}{inner}</div></body></html>'

def head_size(text, base):
    n = len(re.sub(r"<[^>]+>", "", text or ""))
    return base if n < 45 else int(base * .86) if n < 75 else int(base * .74) if n < 110 else int(base * .64)

def top(t, p, counter=""):
    chip = f'<div class="chip">{esc(p.get("chip"))}</div>' if p.get("chip") else ""
    right = f'<div class="fonte">{counter}</div>' if counter else chip
    return f'<div class="top">{logo(t)}{right}</div>'

def foot(t, p):
    if p.get("tipo") == "servico" and p.get("cta"):
        return f'<div class="cta"><span>{esc(p["cta"])}</span><span>→</span></div>'
    return f'<div class="foot"><span>@captuno.oficial</span><span>{"salve para consultar depois" if p.get("tipo")=="conteudo" else "captuno.com.br"}</span></div>'

def fonte_html(p):
    return f'<div class="fonte">Fonte: {esc(p["fonte"])}</div>' if p.get("fonte") else ""

def body_layout(t, p):
    L = p.get("layout", "frase")
    title = f'<h1 style="font-size:{head_size(p.get("title"), 96)}px">{rich(p.get("title"))}</h1>'
    sub = f'<p>{esc(p.get("subtitle"))}</p>' if p.get("subtitle") else ""
    if L == "numero":
        mid = f'<div style="font-family:\'{t["head"]}\';font-weight:{t["hw"]};font-size:220px;line-height:.9;color:{t["em"]};letter-spacing:-.04em">{esc(p.get("numero"))}</div><h1 style="font-size:{head_size(p.get("title"),70)}px">{rich(p.get("title"))}</h1>{sub}{fonte_html(p)}'
        return f'<div class="grow">{mid}</div>'
    if L in ("lista", "oferta"):
        items = "".join(f'<div class="item"><div class="n">{i}</div><div>{esc(b)}</div></div>' for i, b in enumerate(p.get("bullets", []), 1))
        return f'{title}{sub}<div class="grow"><div class="card" style="display:flex;flex-direction:column;gap:26px">{items}</div>{fonte_html(p)}</div>'
    if L == "mito_verdade":
        def box(lbl, txt, strong):
            bg = t["em"] if strong else t["card"]
            col = (t["bg"] if t["logo"] == "dark" else INK) if strong else t["fg"]
            return f'<div style="background:{bg};color:{col};border-radius:26px;padding:34px 38px;display:flex;flex-direction:column;gap:14px"><div style="font-family:\'{t["label"]}\';font-size:24px;letter-spacing:.12em;text-transform:uppercase;opacity:.85">{lbl}</div><div style="font-size:38px;line-height:1.35;font-weight:600">{esc(txt)}</div></div>'
        return f'{title}<div class="grow">{box("Mito", p.get("mito"), False)}{box("Verdade", p.get("verdade"), True)}{fonte_html(p)}</div>'
    if L == "comparativo":
        cols = "".join(f'<div class="card" style="flex:1;display:flex;flex-direction:column;gap:20px"><div class="label">{esc(c.get("nome"))}</div>' + "".join(f'<div style="font-size:31px;line-height:1.35;border-top:2px solid {t["line"]};padding-top:16px">{esc(l)}</div>' for l in c.get("linhas", [])) + '</div>' for c in p.get("colunas", []))
        return f'{title}{sub}<div class="grow"><div style="display:flex;gap:22px">{cols}</div>{fonte_html(p)}</div>'
    if L == "pergunta":
        ops = "".join(f'<div style="border:3px solid {t["line"]};border-radius:20px;padding:24px 30px;font-size:34px;font-weight:600"><span class="label" style="margin-right:18px">{"ABCD"[i]}</span>{esc(o)}</div>' for i, o in enumerate(p.get("opcoes", [])))
        return f'{title}{sub}<div class="grow" style="gap:18px">{ops}<div class="fonte">Responda nos comentários com a letra</div></div>'
    if L == "chat":
        bub = ""
        for m in p.get("mensagens", [])[:5]:
            me = m.get("de") == "familia"
            bub += f'<div style="display:flex;justify-content:{"flex-end" if me else "flex-start"}"><div style="max-width:80%;background:{"#D9FDD3" if me else "#FFFFFF"};color:#111B21;border-radius:20px;padding:18px 24px 10px;font-size:31px;line-height:1.35;box-shadow:0 1px 0 rgba(0,0,0,.08)">{esc(m.get("texto"))}<div style="text-align:right;font-size:20px;color:#667781;margin-top:6px">{esc(m.get("hora",""))}</div></div></div>'
        phone = f'<div style="border-radius:30px;overflow:hidden;background:#EFE7DE;box-shadow:0 30px 60px rgba(0,0,0,.25)"><div style="background:#075E54;color:#fff;padding:22px 28px;font-size:28px;font-weight:600">Secretaria · Escola</div><div style="display:flex;flex-direction:column;gap:14px;padding:26px">{bub}</div></div>'
        return f'<h1 style="font-size:{head_size(p.get("title"),76)}px">{rich(p.get("title"))}</h1><div class="grow">{phone}{sub}</div>'
    if L == "citacao":
        q = f'<div style="font-family:\'{t["head"]}\';font-size:{head_size(p.get("citacao"),70)}px;line-height:1.15;font-style:{"italic" if t["head"] in ("Fraunces","DM Serif Display") else "normal"}">“{esc(p.get("citacao"))}”</div>'
        a = f'<div class="label">{esc(p.get("autor"))}{(" · " + esc(p.get("obra"))) if p.get("obra") else ""}</div>'
        return f'<div class="grow">{q}{a}{sub}</div>'
    return f'<div class="grow">{title}{sub}{fonte_html(p)}</div>'

def page_imagem(t, p):
    inner = f'<div class="wrap">{top(t, p)}{body_layout(t, p)}{foot(t, p)}</div>'
    return doc(t, 1080, 1350, inner)

def page_slide(t, p, s, i, n, w=1080, h=1350):
    k = f'<div class="label">{esc(s.get("kicker"))}</div>' if s.get("kicker") else ""
    num = f'<div style="font-family:\'{t["head"]}\';font-weight:{t["hw"]};font-size:170px;line-height:.9;color:{t["em"]};letter-spacing:-.04em">{esc(s["numero"])}</div>' if s.get("numero") else ""
    fonte = f'<div class="fonte">Fonte: {esc(s["fonte"])}</div>' if s.get("fonte") else ""
    bar = f'<div style="height:8px;border-radius:999px;background:{t["card"]}"><div style="width:{int(100*i/n)}%;height:100%;border-radius:999px;background:{t["em"]}"></div></div>'
    inner = f'<div class="wrap" style="{"inset:250px 80px 340px 80px" if h==1920 else ""}">{top(t, p, f"{i}/{n}")}<div class="grow">{k}{num}<h2 style="font-size:{head_size(s.get("title"),78)}px">{rich(s.get("title"))}</h2><p style="font-size:37px">{esc(s.get("text"))}</p>{fonte}</div>{bar}</div>'
    return doc(t, w, h, inner)

def page_capa(t, p, n, w=1080, h=1350):
    hint = '<div class="fonte">arraste para o lado →</div>' if p.get("formato") == "carrossel" else '<div class="fonte">assista até o fim</div>'
    chip = f'<div class="chip" style="align-self:flex-start">{esc(p.get("chip"))}</div>' if p.get("chip") else ""
    inner = f'<div class="wrap" style="{"inset:250px 80px 340px 80px" if h==1920 else ""}"><div class="top">{logo(t)}<div class="fonte">1/{n}</div></div><div class="grow">{chip}<h1 style="font-size:{head_size(p.get("title"),108 if h==1920 else 100)}px">{rich(p.get("title"))}</h1>{f"<p>{esc(p.get(chr(115)+chr(117)+chr(98)+chr(116)+chr(105)+chr(116)+chr(108)+chr(101)))}</p>" if p.get("subtitle") else ""}</div>{hint}</div>'
    return doc(t, w, h, inner)

def page_final(t, p, n, w=1080, h=1350):
    if p.get("tipo") == "servico":
        msg, sub = "Quer aplicar isso na sua escola?", (p.get("cta") or "Raio-X de Captação grátis no link da bio")
    else:
        msg, sub = "Salve este post e envie para quem cuida da sua escola.", "Conteúdo novo todos os dias em @captuno.oficial"
    inner = f'<div class="wrap" style="{"inset:250px 80px 340px 80px" if h==1920 else ""}"><div class="top">{logo(t)}<div class="fonte">{n}/{n}</div></div><div class="grow"><h2 style="font-size:84px">{esc(msg)}</h2><p>{esc(sub)}</p></div>{foot(t, p)}</div>'
    return doc(t, w, h, inner)

def chrome_path():
    for c in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if os.path.exists(c): return c
    return None

def shoot(pages, w, h):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        exe = chrome_path()
        b = pw.chromium.launch(executable_path=exe, args=["--allow-file-access-from-files"]) if exe else pw.chromium.launch(args=["--allow-file-access-from-files"])
        for html_s, out in pages:
            tmp = pathlib.Path(out).with_suffix(".tmp.html"); tmp.write_text(html_s, encoding="utf-8")
            pg = b.new_page(viewport={"width": w, "height": h})
            pg.goto("file://" + str(tmp.resolve())); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
            pg.screenshot(path=str(out), type="jpeg", quality=92, clip={"x": 0, "y": 0, "width": w, "height": h})
            pg.close(); tmp.unlink()
        b.close()

def main():
    src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    p = json.loads(src.read_text(encoding="utf-8"))
    t = ID.get(p.get("identidade", "noite"), ID["noite"])
    fmt = p.get("formato", "imagem")
    files = []
    if fmt == "imagem":
        shoot([(page_imagem(t, p), out)], 1080, 1350); files = [out]
    elif fmt == "carrossel":
        sl = p["slides"]; n = len(sl) + 2
        pages = [(page_capa(t, p, n), out.with_name(f"{out.stem}-1.jpg"))]
        pages += [(page_slide(t, p, s, i, n), out.with_name(f"{out.stem}-{i}.jpg")) for i, s in enumerate(sl, 2)]
        pages.append((page_final(t, p, n), out.with_name(f"{out.stem}-{n}.jpg")))
        shoot(pages, 1080, 1350); files = [x for _, x in pages]
    elif fmt == "video":
        sl = p["slides"]; n = len(sl) + 2
        frames = [(page_capa(t, p, n, 1080, 1920), out.with_name(f"{out.stem}-cena1.jpg"))]
        frames += [(page_slide(t, p, s, i, n, 1080, 1920), out.with_name(f"{out.stem}-cena{i}.jpg")) for i, s in enumerate(sl, 2)]
        frames.append((page_final(t, p, n, 1080, 1920), out.with_name(f"{out.stem}-cena{n}.jpg")))
        shoot(frames, 1080, 1920)
        durs = [2.8] + [3.6] * len(sl) + [3.0]
        cmd = ["ffmpeg", "-y", "-loglevel", "error"]
        for (_, f), d in zip(frames, durs): cmd += ["-loop", "1", "-t", str(d), "-i", str(f)]
        fc, prev, off = [], "[0]", 0.0
        for k in range(1, len(frames)):
            off += durs[k-1] - 0.4
            lab = f"[v{k}]"; fc.append(f"{prev}[{k}]xfade=transition=fade:duration=0.4:offset={off:.2f}{lab}"); prev = lab
        fc[-1] = fc[-1].rsplit("[", 1)[0] + ",format=yuv420p[v]"
        mp4 = out.with_suffix(".mp4")
        cmd += ["-filter_complex", ";".join(fc), "-map", "[v]", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-movflags", "+faststart", str(mp4)]
        subprocess.run(cmd, check=True)
        capa = out.with_name(f"{out.stem}-capa.jpg"); shutil.copy(frames[0][1], capa)
        for _, f in frames: pathlib.Path(f).unlink()
        files = [mp4, capa]
    for f in files: print(f)

if __name__ == "__main__":
    main()
