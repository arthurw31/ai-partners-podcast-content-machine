"""Essai (02/12/2026, Arthur) : miniature « texte au centre », mise en page inspirée des grands podcasts d'interview
(personnes rejetées aux bords, gros titre empilé au milieu, un mot sur un pavé de couleur), aux couleurs AI Partners.

    python -m clipper.lab_miniature_centre        -> EPISODES/.../travail/miniatures_centre/ (variantes + planche)

Pas encore branché dans `thumbnail` : à intégrer si l'équipe retient ce format.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .config import Brand, EPISODES_DIR
import json

from .canva_template import _pill
from .thumbnail import grade_person, load_logo

W, H = 2560, 1440
NAVY = (12, 18, 54)
NAVY2 = (36, 49, 127)       # bleu nuit AI Partners
BLUE = (37, 138, 243)       # #258AF3
STYLE = {"hl": "blanc"}   # bandeau blanc, texte bleu nuit (choix d'Arthur, 02/12/2026)
PILL_DARK = [(20, 30, 92), (12, 20, 70), (6, 12, 48)]   # bleu nuit très foncé : contraste avec le fond studio bleu
TPL_DIR = Brand("ai-corner").assets_dir / "thumbnail"
TPL = json.loads((TPL_DIR / "template.json").read_text(encoding="utf-8"))


def _usual_background() -> Image.Image:
    """Le fond habituel des miniatures : fond studio bleu du gabarit + ses deux cadres flous au mur (decor_1, decor_2)."""
    tw, th = TPL["size"]
    k = W / tw
    c = Image.open(TPL_DIR / "background.png").convert("RGBA").resize((W, H), Image.LANCZOS)
    for lay in TPL["layers"]:
        if lay["role"].startswith("decor"):
            x, y, w, h = (v * k for v in lay["img"])
            im = Image.open(TPL_DIR / lay["file"]).convert("RGBA").resize((int(w), int(h)), Image.LANCZOS)
            c.alpha_composite(im, (int(x), int(y)))
    return c


def _tile(role: str, logo: Image.Image | None = None) -> Image.Image:
    """Cube 3D du gabarit Canva (animateur : cube sombre + logo AI Partners ; invité : cube blanc + logo de l'entreprise),
    recomposé seul, sur fond transparent, à partir des calques du gabarit."""
    lay = {l["role"]: l for l in TPL["layers"]}
    cube = lay[f"{role}_cube"]
    x0, y0, w0, h0 = cube["img"]
    t = Image.new("RGBA", (int(w0) + 40, int(h0) + 40), (0, 0, 0, 0))
    im = Image.open(TPL_DIR / cube["file"]).convert("RGBA").resize((int(w0), int(h0)), Image.LANCZOS)
    if cube.get("flip_h"):
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    t.alpha_composite(im, (20, 20))
    lg = lay[f"{role}_logo"]
    bx, by, bw, bh = lg["box"]
    if role == "host":
        li = Image.open(TPL_DIR / lg["file"]).convert("RGBA").resize((int(bw), int(bh)), Image.LANCZOS)
        li = li.rotate(-lg["rot"], expand=False, resample=Image.BICUBIC)
        t.alpha_composite(li, (int(bx - x0 + 20), int(by - y0 + 20)))
    elif logo is not None:
        fw, fh = TPL["guest_logo_fill"]
        k = min(bw * fw / logo.width, bh * fh / logo.height)
        li = logo.resize((int(logo.width * k), int(logo.height * k)), Image.LANCZOS).rotate(-lg["rot"], expand=True,
                                                                                               resample=Image.BICUBIC)
        t.alpha_composite(li, (int(bx - x0 + 20 + (bw - li.width) / 2), int(by - y0 + 20 + (bh - li.height) / 2)))
    return t


def _font(brand: Brand, name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(brand.assets_dir / "fonts" / name), size)


def _background(wide: Path) -> Image.Image:
    """Studio flou, très assombri et teinté bleu nuit (fond sombre : les visages et le texte ressortent)."""
    bg = Image.open(wide).convert("RGB").resize((W, H)).filter(ImageFilter.GaussianBlur(40))
    a = np.asarray(bg, np.float32) / 255
    lum = a.mean(axis=2, keepdims=True)
    tint = np.array(NAVY2, np.float32) / 255
    out = (0.25 * lum + 0.05) * 0.5 + tint * lum * 0.55
    # vignette : bords et centre plus sombres là où va le texte
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W / 2)) ** 2 * 0.6 + ((yy - H / 2) / (H / 2)) ** 2 * 0.4)
    out = np.clip(out * v[..., None] * 1.6, 0, 1)
    return Image.fromarray((out * 255).astype(np.uint8)).convert("RGBA")


def _head_x(alpha: np.ndarray) -> float:
    ys, xs = np.nonzero(alpha > 128)
    top = ys.min()
    band = xs[ys < top + (ys.max() - top) * 0.18]
    return float(np.median(band)), float(top)


def _person(canvas: Image.Image, cut: Path, side: str, head_h: float = 0.62, edge: float = 0.10):
    p = grade_person(Image.open(cut).convert("RGBA"))
    a = np.asarray(p.split()[3])
    hx, top = _head_x(a)
    bottom = a.shape[0]
    k = H * 1.0 / (bottom - top)                 # personne plus haute que l'image : coupée en bas, tête en haut
    p = p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS)
    hx, top = hx * k, top * k
    x = (edge * W if side == "left" else (1 - edge) * W) - hx
    y = H * 0.07 - top
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    layer.alpha_composite(p, (int(x), int(y))) if x >= 0 and y >= 0 else layer.paste(p, (int(x), int(y)), p)
    # fondu vers le centre : la personne s'efface sous le texte au lieu de le couper net
    m = np.asarray(layer.split()[3], np.float32)
    xs = np.arange(W)[None, :]
    fade = np.clip((0.36 * W - xs) / (0.10 * W), 0, 1) if side == "left" else np.clip((xs - 0.64 * W) / (0.10 * W), 0, 1)
    layer.putalpha(Image.fromarray((m * (0.15 + 0.85 * fade)).astype(np.uint8)))
    return layer, x + hx, y + top


def _title(canvas: Image.Image, brand: Brand, lines: list[str], hl: int, max_w: float = 0.44, max_h: float = 0.66):
    """Titre empilé en colonne étroite et haute entre les deux personnes (police condensée Oswald Bold), une ligne
    sur le bandeau bleu foncé du gabarit."""
    d = ImageDraw.Draw(canvas)

    def fnt(sz):
        return ImageFont.truetype(str(brand.assets_dir / "fonts" / "Metropolis-ExtraBold.ttf"), sz)
    size = 520
    while size > 120:
        f = fnt(size)
        lh = size * 1.06
        if max(d.textlength(t, font=f) for t in lines) <= max_w * W and lh * len(lines) <= max_h * H:
            break
        size -= 6
    lh = size * 1.06
    total = lh * len(lines)
    y0 = H * 0.53 - total / 2 + size * 0.80
    cap = d.textbbox((0, 0), "H", font=f, anchor="ls")[1]          # hauteur des capitales (négative)
    # 1er passage : le bandeau (calé sur les capitales, pas sur les accents) ; 2e passage : tous les textes par-dessus
    b = y0 + hl * lh
    l, _, r, _ = d.textbbox((W / 2, b), lines[hl], font=f, anchor="ms")
    # bandeau qui englobe aussi les jambages (« q » de « qui », Arthur 02/12/2026 : « le q de qui n'est pas entouré »)
    pad = size * 0.14
    desc = d.textbbox((W / 2, b), lines[hl], font=f, anchor="ms")[3] - b
    box = [int(l - pad), int(b + cap - size * 0.12), int(r + pad), int(b + max(size * 0.12, desc + size * 0.08))]
    hl_fill, hl_font = "white", f
    if STYLE["hl"] in ("navy", "gabarit", "vif", "blanc"):
        cols = {"navy": PILL_DARK, "gabarit": TPL["pill"]["colors"], "vif": [BLUE, BLUE, BLUE],
                "blanc": [(255, 255, 255)] * 3}[STYLE["hl"]]
        pl = _pill((box[2] - box[0], box[3] - box[1]), cols)
        mk = Image.new("L", pl.size, 0)
        ImageDraw.Draw(mk).rounded_rectangle([0, 0, pl.width - 1, pl.height - 1], int(pl.height * 0.12), fill=255)
        canvas.paste(pl, (box[0], box[1]), mk)
        if STYLE["hl"] == "blanc":
            hl_fill = NAVY2
    elif STYLE["hl"] == "souligne":
        th = int(size * 0.13)
        ImageDraw.Draw(canvas).rounded_rectangle([l, int(b + size * 0.06), r, int(b + size * 0.06) + th], th // 2, fill=BLUE)
    elif STYLE["hl"] == "jaune":
        hl_fill = (242, 232, 109)                          # jaune des mots-clés des sous-titres (#F2E86D)
    elif STYLE["hl"] == "lora":
        # comme les sous-titres validés (variante B) : mot-clé en serif italique jaune
        hl_font = ImageFont.truetype(str(brand.assets_dir / "fonts" / "Lora-Italic-VF.ttf"), int(size * 1.12))
        try:
            hl_font.set_variation_by_name("SemiBold")
        except Exception:
            pass
        hl_fill = (242, 232, 109)
    for i, t in enumerate(lines):
        b = y0 + i * lh
        ff = hl_font if i == hl else f
        if not (i == hl and STYLE["hl"] in ("navy", "gabarit", "vif", "blanc")):
            sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((W / 2, b + 8), t, font=ff, fill=(0, 0, 0, 170), anchor="ms")
            canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(canvas)
        d.text((W / 2, b), t, font=ff, fill=hl_fill if i == hl else "white", anchor="ms")


def _badges(canvas: Image.Image, brand: Brand, guest_logo: Path | None):
    """Haut gauche : pavé blanc « AI CORNER » (comme l'étiquette de l'émission) ; bas centre : AI Partners × invité."""
    d = ImageDraw.Draw(canvas)
    f = _font(brand, "Metropolis-ExtraBold.ttf", 64)
    t = "AI CORNER"
    if STYLE.get("badge", True):          # étiquette retirable (Arthur, 02/12/2026 : « enlève le AI Corner »)
        w = d.textlength(t, font=f)
        x, y = 70, 60
        d.rectangle([x, y, x + w + 48, y + 100], fill="white")
        d.text((x + 24, y + 50), t, font=f, fill=NAVY2, anchor="lm")
    aip = load_logo(brand.asset("logo.png"), on_light=False)
    logos = [aip]
    if guest_logo:
        logos.append(load_logo(guest_logo, on_light=False, height=400))
    hgt = 70
    ims = [lg.resize((int(lg.width * hgt / lg.height), hgt), Image.LANCZOS) for lg in logos]
    fx = _font(brand, "Metropolis-Bold.ttf", 56)
    gap = 44
    xw = d.textlength("×", font=fx)
    total = sum(i.width for i in ims) + (gap * 2 + xw) * (len(ims) - 1)
    cx, cy = W / 2 - total / 2, H - 70 - hgt
    for k, im in enumerate(ims):
        canvas.alpha_composite(im, (int(cx), int(cy)))
        cx += im.width
        if k < len(ims) - 1:
            d.text((cx + gap + xw / 2, cy + hgt / 2), "×", font=fx, fill="white", anchor="mm")
            cx += gap * 2 + xw


def make(ep_dir: Path, brand: Brand, host_cut: Path, guest_cut: Path, variants: list[tuple[list[str], int]]):
    work = ep_dir / "travail"
    out = work / "miniatures_centre"
    out.mkdir(exist_ok=True)
    gl = brand.assets_dir / "guests" / "elevenlabs.svg"
    t_host = _tile("host")
    t_guest = _tile("guest", load_logo(brand.assets_dir / "guests" / "elevenlabs_on_light.svg", on_light=True, height=800))
    paths = []
    for n, (lines, hl) in enumerate(variants, 1):
        c = _usual_background()
        hl_, hx, hy = _person(c, host_cut, "left")
        gl_, gx, gy = _person(c, guest_cut, "right")
        # cubes 3D facultatifs (Thomas, 02/12/2026 : « garder les deux petits carrés arrondis si on a les logos en bas ? maybe not »)
        for (tile, cx, cy, side) in (((t_host, hx, hy, "left"), (t_guest, gx, gy, "right")) if STYLE.get("tiles", True) else ()):
            th = int(H * 0.25)
            tl = tile.resize((int(tile.width * th / tile.height), th), Image.LANCZOS)
            # un tiers du cube caché derrière la tête, côté centre, à hauteur des yeux
            x = cx + W * 0.105 - tl.width / 3 if side == "left" else cx - W * 0.125 - tl.width * 2 / 3
            c.alpha_composite(tl, (int(x), int(cy + H * 0.05)))
        c.alpha_composite(hl_)
        c.alpha_composite(gl_)
        _title(c, brand, lines, hl)
        _badges(c, brand, gl if gl.exists() else None)
        p = out / f"variante_{n}.jpg"
        c.convert("RGB").resize((1280, 720), Image.LANCZOS).save(p, quality=93)
        c.convert("RGB").save(out / f"variante_{n}_HD.png")
        paths.append(p)
    # planche numérotée
    ims = [Image.open(p).resize((960, 540)) for p in paths]
    rows = (len(ims) + 1) // 2
    sheet = Image.new("RGB", (960 * 2 + 30, 550 * rows + 10), "white")
    fn = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 56)
    for k, im in enumerate(ims):
        x, y = 10 + (k % 2) * 970, 10 + (k // 2) * 550
        sheet.paste(im, (x, y))
        dd = ImageDraw.Draw(sheet)
        dd.rounded_rectangle([x + 830, y + 14, x + 910, y + 94], 16, fill=NAVY2)
        dd.text((x + 870, y + 54), str(k + 1), font=fn, fill="white", anchor="mm")
    sheet.save(out / "planche.jpg", quality=90)
    return out / "planche.jpg"


if __name__ == "__main__":
    brand = Brand("ai-corner")
    ep = EPISODES_DIR / "ai-corner" / "E24_shana-inch_elevenlabs"
    cuts = ep / "travail" / "work" / "thumbnail" / "cutouts"
    V = [
        (["IA ou", "humain :", "qui doit", "décrocher ?"], 2),
        (["Service", "client :", "IA ou", "humain ?"], 2),
        (["IA", "ou", "humain ?"], 2),
        (["Qui doit", "décrocher ?", "L'IA ou", "l'humain"], 1),
        (["Service client", "IA ou humain :", "qui", "décroche ?"], 3),
        (["IA ou humain,", "qui doit", "décrocher", "au service client ?"], 2),
    ]
    print(make(ep, brand, cuts / "frames_host_3s_f_00609.00.png", cuts / "frames_guest_forced_f_01294.70.png", V))
    sys.exit(0)
