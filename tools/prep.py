"""Prepara as imagens do site do Marcello Brendow a partir de _ref/hd (python site/tools/prep.py)."""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
sys.stdout.reconfigure(encoding='utf-8')
RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REF = os.path.join(RAIZ, "_ref"); SITE = os.path.join(RAIZ, "site")
sys.path.insert(0, REF)
from obras import OBRAS, HERO  # noqa
ESR = os.path.expanduser("~/Documents/L R G Z/Ferramentas/ferramentas/realesrgan")
TMP = os.path.join(REF, "tmp"); os.makedirs(TMP, exist_ok=True)

def out(p):
    p = os.path.join(SITE, p); os.makedirs(os.path.dirname(p), exist_ok=True); return p

def x4(im, nome):
    o = os.path.join(TMP, nome + "-x4.png")
    if not os.path.exists(o):
        i = os.path.join(TMP, nome + ".png"); im.convert("RGB").save(i)
        subprocess.run([os.path.join(ESR, "realesrgan-ncnn-vulkan.exe"), "-i", i, "-o", o, "-n", "realesrgan-x4plus",
                        "-m", os.path.join(ESR, "models")], capture_output=True)
    return Image.open(o)

def corta(im, cx=.5, cy=.5, s=1.0, r=4/5):
    W, H = im.size
    w = s * min(W, H * r); h = w / r
    x = min(max(cx * W - w / 2, 0), W - w); y = min(max(cy * H - h / 2, 0), H - h)
    return im.crop((round(x), round(y), round(x + w), round(y + h)))

def salva(im, path, w, q=82):
    im = im.convert("RGB")
    if im.width != w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(path, "WEBP", quality=q, method=6); return im

def hd(k): return Image.open(os.path.join(REF, "hd", k + ".png")).convert("RGB")

C = {"costas": (.5, .5, 1), "lirios": (.58, .45, .85), "raposa": (.6, .5, .85), "gladperna": (.45, .55, 1),
     "bento": (.5, .5, 1), "buda": (.65, .45, .75), "fenix": (.55, .5, 1), "lobo": (.45, .55, .95),
     "peonia": (.45, .6, .9), "leaoolho": (.5, .5, 1), "jesus": (.45, .5, 1), "coliseu": (.45, .5, 1),
     "lotus": (.55, .62, .8), "pitbull": (.5, .6, 1), "budaombro": (.4, .5, 1), "samurai": (.5, .5, 1),
     "floralcic": (.4, .55, .9), "leoa": (.6, .5, .85), "calvario": (.5, .5, 1), "pagode": (.5, .45, 1),
     "rosasperna": (.4, .5, 1), "gladbraco": (.5, .5, 1), "aguia": (.55, .5, 1), "cristocab": (.45, .65, .9),
     "rosasombro": (.45, .5, .9), "batman": (.45, .5, 1), "leaocruz": (.45, .5, 1), "anjo": (.5, .45, 1),
     "bebe": (.5, .45, 1), "floralpan": (.45, .5, .9), "coroa": (.5, .4, 1), "aranha": (.55, .5, 1),
     "rostofem": (.55, .5, .9), "flores2": (.6, .4, .85), "leaobraco": (.5, .45, 1), "pomba": (.45, .5, .9),
     "borboletas": (.5, .5, 1), "ramo": (.5, .5, 1), "floralbraco": (.45, .6, .9),
     "proj1_a": (.5, .55, 1), "proj1_b": (.5, .6, 1), "proj1_c": (.5, .5, 1),
     "proj2_a": (.5, .45, 1), "proj2_b": (.5, .5, 1), "proj2_c": (.4, .5, 1),
     "cic_fresca": (.45, .55, 1), "cic_cicat": (.5, .5, 1), "cic_floral": (.45, .6, .9), "estudio": (.5, .42, 1)}

def pronta(k):
    im = corta(hd(k), *C[k])
    if im.width < 1000: im = x4(im, "c_" + k)
    return im

if __name__ == "__main__":
    so = sys.argv[1:]
    dados = []
    for k, f, filt, t in OBRAS:
        if not so or k in so:
            im = pronta(k)
            salva(im, out(f"img/p/{k}.webp"), 720, 80); salva(im, out(f"img/g/{k}.webp"), 1280, 84)
        dados.append({"c": k, "f": filt, "t": t})
    with open(out("js/obras.js"), "w", encoding="utf8") as fh:
        fh.write("window.OBRAS=" + json.dumps(dados, ensure_ascii=False) + ";\n")
    for k in HERO:
        if not so or k in so: salva(pronta(k), out(f"img/h/{k}.webp"), 1200, 84)
    for k in ["proj1_a", "proj1_b", "proj1_c", "proj2_a", "proj2_b", "proj2_c", "cic_fresca", "cic_cicat", "cic_floral", "estudio"]:
        if not so or k in so: salva(pronta(k), out(f"img/x/{k}.webp"), 960, 82)
    print("ok", len(dados))
