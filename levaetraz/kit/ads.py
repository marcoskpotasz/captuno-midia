#!/usr/bin/env python3
"""Peças de anúncio (Meta Ads) da Leva e Traz: feed 4:5, Stories/Reels 9:16, cartões de carrossel 1:1 e vídeos 9:16.

Uso (dentro de levaetraz/): python3 kit/ads.py anuncios/pecas.json anuncios/saida/
Reaproveita a identidade e os layouts de kit/render.py.
"""
import io, json, pathlib, shutil, subprocess, sys, tempfile
import render as R

def sized(html, h):
    return html.replace("height: 1350px;", f"height: {h}px;", 1)

# ---------- 9:16 (Stories / Reels) ----------
def story(p):
    t = R.TEMAS["marinho"]
    css = f"""
    .bg {{ position:absolute; inset:0; background:{R.photo(p['foto'])}; }}
    .shade {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(18,50,79,.85) 0%, rgba(18,50,79,.10) 18%, rgba(18,50,79,.15) 40%, rgba(18,50,79,.92) 64%, #12324F 82%); }}
    .top {{ top: 230px; }}
    .content {{ position:absolute; left:80px; right:80px; bottom:470px; }}
    h1 {{ font-size:{R.tsize(p['title'], (84, 76, 68, 60))}px; margin-top:26px; }}
    .sub {{ font-size:34px; line-height:1.38; margin-top:26px; }}
    .btn {{ position:absolute; left:80px; right:80px; bottom:330px; height:96px; border-radius:48px; background:{R.ORANGE}; color:{R.NAVY};
            display:flex; align-items:center; justify-content:center; font-size:34px; font-weight:800; letter-spacing:.5px; }}
    """
    body = (f'<div class="bg"></div><div class="shade"></div>'
            f'<div class="top">{R.logo("logo-branco.png")}<div class="since">Desde 1997 · São Paulo</div></div>'
            f'<div class="content"><div class="label">{R.safe(p.get("chip"))}</div><h1>{R.safe(p["title"])}</h1>'
            f'<p class="sub muted">{R.safe(p.get("subtitle"))}</p></div>'
            f'<div class="btn">{R.safe(p.get("botao") or "Chamar no WhatsApp")}</div>')
    return sized(R.page(t, body, css, "dark"), 1920)

# ---------- 1:1 (cartão de carrossel) ----------
def card(c, i, total):
    t = R.TEMAS["marinho"]
    if c.get("cta"):
        css = f"""
        .content {{ position:absolute; left:80px; right:80px; top:300px; }}
        h1 {{ font-size:76px; margin-top:24px; }}
        .sub {{ font-size:34px; margin-top:24px; line-height:1.35; }}
        .top {{ top:70px; }}
        .btn {{ position:absolute; left:80px; bottom:90px; padding:26px 44px; border-radius:44px; background:{R.ORANGE}; color:{R.NAVY}; font-size:32px; font-weight:800; }}
        """
        body = (f'<div class="top">{R.logo("logo-branco.png")}</div>'
                f'<div class="content"><div class="label">{R.safe(c.get("chip"))}</div><h1>{R.safe(c["title"])}</h1>'
                f'<p class="sub muted">{R.safe(c.get("text"))}</p></div><div class="btn">{R.safe(c["cta"])}</div>')
        return sized(R.page(t, body, css, "dark"), 1080)
    css = f"""
    .bg {{ position:absolute; inset:0; background:{R.photo(c['foto'])}; }}
    .shade {{ position:absolute; inset:0; background:linear-gradient(180deg, rgba(18,50,79,.55) 0%, rgba(18,50,79,0) 22%, rgba(18,50,79,0) 45%, rgba(18,50,79,.92) 78%); }}
    .n {{ position:absolute; left:70px; top:60px; font-size:26px; font-weight:800; color:#fff; letter-spacing:2px; background:{R.ORANGE}; color:{R.NAVY}; padding:10px 18px; }}
    .logo {{ position:absolute; right:60px; top:50px; height:62px; }}
    .content {{ position:absolute; left:70px; right:70px; bottom:70px; color:#fff; }}
    h1 {{ font-size:66px; }}
    .sub {{ font-size:30px; margin-top:16px; line-height:1.35; }}
    """
    body = (f'<div class="bg"></div><div class="shade"></div><div class="n">{i:02d} / {total:02d}</div>{R.logo("logo-branco.png")}'
            f'<div class="content"><h1>{R.safe(c["title"])}</h1><p class="sub muted">{R.safe(c.get("text"))}</p></div>')
    return sized(R.page(t, body, css, "dark"), 1080)

# ---------- vídeo 9:16 ----------
def scene_overlay(s, last=False):
    """Texto da cena sobre fundo transparente (a foto entra pelo ffmpeg)."""
    t = R.TEMAS["marinho"]
    if last:
        css = f"""
        body {{ background:{R.NAVY}; }}
        .content {{ position:absolute; left:90px; right:90px; top:640px; text-align:left; }}
        .logo {{ height:120px; }}
        h1 {{ font-size:78px; margin-top:70px; }}
        .sub {{ font-size:36px; margin-top:28px; line-height:1.38; }}
        .btn {{ position:absolute; left:90px; right:90px; bottom:420px; height:104px; border-radius:52px; background:{R.ORANGE}; color:{R.NAVY};
                display:flex; align-items:center; justify-content:center; font-size:36px; font-weight:800; }}
        .site {{ position:absolute; left:0; right:0; bottom:330px; text-align:center; font-size:26px; color:rgba(255,255,255,.75); font-weight:600; }}
        """
        body = (f'<div class="content">{R.logo("logo-branco.png")}<h1>{R.safe(s["title"])}</h1>'
                f'<p class="sub muted">{R.safe(s.get("text"))}</p></div><div class="btn">{R.safe(s.get("botao") or "Chamar no WhatsApp")}</div>'
                f'<div class="site">levaetraztransporte.com.br · @levaetraz.transporte</div>')
        return sized(R.page(t, body, css, "dark"), 1920)
    css = f"""
    body {{ background: transparent; }}
    .shade {{ position:absolute; left:0; right:0; bottom:0; height:1100px; background:linear-gradient(180deg, rgba(18,50,79,0) 0%, rgba(18,50,79,.85) 45%, rgba(18,50,79,.95) 100%); }}
    .topshade {{ position:absolute; left:0; right:0; top:0; height:420px; background:linear-gradient(180deg, rgba(18,50,79,.7), rgba(18,50,79,0)); }}
    .top {{ top:230px; }} .logo {{ height:78px; }}
    .content {{ position:absolute; left:80px; right:80px; bottom:440px; color:#fff; }}
    h1 {{ font-size:{R.tsize(s['title'], (92, 82, 72, 64))}px; }}
    .sub {{ font-size:36px; margin-top:24px; line-height:1.38; }}
    .bar {{ width:110px; height:8px; background:{R.ORANGE}; margin-bottom:34px; }}
    """
    body = (f'<div class="topshade"></div><div class="shade"></div><div class="top">{R.logo("logo-branco.png")}</div>'
            f'<div class="content"><div class="bar"></div><h1>{R.safe(s["title"])}</h1><p class="sub muted">{R.safe(s.get("text"))}</p></div>')
    return sized(R.page(t, body, css, "dark"), 1920)

def shoot(jobs):
    """jobs: lista de (html, largura, altura, saida, transparente)."""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    tmp = R.KIT / "_ads.html"
    with sync_playwright() as pw:
        exe = R.find_browser()
        browser = pw.chromium.launch(executable_path=exe) if exe else pw.chromium.launch()
        for html, w, h, out, transp in jobs:
            pg = browser.new_page(viewport={"width": w, "height": h})
            tmp.write_text(html, encoding="utf-8")
            pg.goto(tmp.as_uri()); pg.wait_for_timeout(500)
            png = pg.screenshot(type="png", omit_background=transp)
            pg.close()
            if transp:
                pathlib.Path(out).write_bytes(png)
            else:
                Image.open(io.BytesIO(png)).convert("RGB").save(out, "JPEG", quality=92, optimize=True)
            print("ok", out)
        browser.close()
    tmp.unlink(missing_ok=True)

def make_video(v, outdir):
    """Cenas de 3 s com zoom lento na foto + texto; transição em fade; cartão final estático."""
    work = pathlib.Path(tempfile.mkdtemp())
    scenes = v["cenas"]
    jobs = []
    for i, s in enumerate(scenes):
        last = s.get("final", False)
        jobs.append((scene_overlay(s, last), 1080, 1920, str(work / f"o{i}.png"), not last))
    shoot(jobs)
    clips = []
    for i, s in enumerate(scenes):
        d = s.get("dur", 3.2)
        out = work / f"c{i}.mp4"
        if s.get("final"):
            cmd = ["ffmpeg", "-y", "-loop", "1", "-t", str(d), "-i", str(work / f"o{i}.png"),
                   "-vf", "scale=1080:1920,format=yuv420p", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(out)]
        else:
            foto = str((R.ROOT / s["foto"]).resolve())
            frames = int(d * 30)
            z = "min(zoom+0.0009,1.12)" if i % 2 == 0 else "if(eq(on,0),1.12,max(zoom-0.0009,1.0))"
            fc = (f"[0:v]scale=-2:2200,crop=1238:2200,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30[bg];"
                  f"[1:v]format=rgba,fade=t=in:st=0.25:d=0.5:alpha=1[tx];[bg][tx]overlay=0:0,format=yuv420p[v]")
            cmd = ["ffmpeg", "-y", "-loop", "1", "-i", foto, "-loop", "1", "-i", str(work / f"o{i}.png"),
                   "-filter_complex", fc, "-map", "[v]", "-t", str(d), "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", str(out)]
        subprocess.run(cmd, check=True, capture_output=True)
        clips.append((out, d))
    # encadeia com fade de 0,4 s
    inputs, fc, prev, off = [], "", "0:v", 0.0
    for i, (c, d) in enumerate(clips):
        inputs += ["-i", str(c)]
    for i in range(1, len(clips)):
        off += clips[i - 1][1] - 0.4
        lab = f"x{i}"
        fc += f"[{prev}][{i}:v]xfade=transition=fade:duration=0.4:offset={off:.2f}[{lab}];"
        prev = lab
    out = pathlib.Path(outdir) / f"{v['id']}.mp4"
    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex", fc.rstrip(";"), "-map", f"[{prev}]",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out)]
    subprocess.run(cmd, check=True, capture_output=True)
    shutil.rmtree(work)
    print("ok", out)

def main(spec, outdir):
    spec = json.loads(pathlib.Path(spec).read_text(encoding="utf-8"))
    outdir = pathlib.Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    jobs = []
    for a in spec.get("imagens", []):
        jobs.append((R.LAYOUTS[a["layout"]](a), 1080, 1350, str(outdir / f"{a['id']}_4x5.jpg"), False))
        if a.get("story"):
            jobs.append((story(dict(a, **a["story"])), 1080, 1920, str(outdir / f"{a['id']}_9x16.jpg"), False))
    for c in spec.get("carrosseis", []):
        n = len(c["cartoes"])
        for i, k in enumerate(c["cartoes"]):
            jobs.append((card(k, i + 1, n), 1080, 1080, str(outdir / f"{c['id']}_card{i+1}_1x1.jpg"), False))
    if jobs:
        shoot(jobs)
    for v in spec.get("videos", []):
        make_video(v, outdir)

if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).parent))
    main(sys.argv[1], sys.argv[2])
