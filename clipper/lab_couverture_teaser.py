"""Couverture du TEASER VERTICAL (Arthur, 08/12/2026 : « un nouveau livrable à chaque fois : le teaser en vertical, comme les shorts,
avec une couverture, donc la première image, dans le même style que celle des shorts mais un peu différente pour qu'on comprenne bien
que c'est le teaser ; peut-être changer la couleur, mettre un filtre sur le fond, pour qu'on fasse bien la distinction avec les autres
shorts du même podcast »).

Planche d'essai : 4 designs 1080 x 1920, même famille que la miniature des shorts (design E : Metropolis Bold en capitales, mot-clé en
Lora italique jaune, logo AI Partners en haut, logo de l'invité en bas), avec un repère « TEASER » et un fond nettement différent.
Texte gardé dans la zone sûre centrale (grille Instagram recadrée en 3:4, boutons TikTok en bas à droite).
EXPLORATION : non branché sur le pipeline. Sortie : EPISODES/<marque>/<épisode>/travail/couverture_teaser/.
Lancer : python -m clipper.lab_couverture_teaser --episode E24 [--split] [--final A|B|C|D|D1..D4] [--horizontal]
(--horizontal : même couverture en 16:9 pour le teaser horizontal -> teaser_couverture_16x9.png)
Choix E24 (Arthur, 08/12/2026) : D3 (l'invitée en haut, Thomas en bas, bandeau bleu nuit au milieu).
"""
from __future__ import annotations

import json
import subprocess
import sys
from html import escape
from pathlib import Path

from .lab_miniatures_shorts import BRAND, H, NAVY, ROOT, W, YELLOW, _accent, _fonts, _fr, _shot, _uri

BLUE = "#258AF3"
KEY = f"font-family:L;font-style:italic;font-weight:600;text-transform:none;color:{YELLOW};font-size:1.14em"
TITLE = ("color:#fff;font-weight:700;font-size:{fs}px;line-height:1.12;text-transform:uppercase;letter-spacing:.02em;"
         "text-shadow:0 4px 30px rgba(0,0,0,.55),0 2px 8px rgba(0,0,0,.4);text-wrap:balance")


def _badge(txt: str = "TEASER", color: str = YELLOW) -> str:
    """Repère « TEASER » écrit simplement, sans encadré (Arthur, 08/12/2026 : « l'écriture de teaser en encadré jaune, je trouve que ça
    va pas, écris juste teaser »)."""
    return (f"<div style='color:{color};font-weight:800;font-size:46px;letter-spacing:.42em;margin-right:-.42em;"
            f"text-shadow:0 2px 16px rgba(0,0,0,.45)'>{txt}</div>")


def _bottom(invite: Path | None, label: str = "NOUVEL ÉPISODE DU PODCAST AI CORNER AVEC", bottom: int = 300) -> str:
    return (f"<div style='position:absolute;left:0;right:0;bottom:{bottom}px;display:flex;flex-direction:column;align-items:center;gap:26px'>"
            f"<div style='color:#fff;font-weight:700;font-size:30px;letter-spacing:.14em;text-shadow:0 2px 12px rgba(0,0,0,.5)'>{label}</div>"
            + (f"<div style='background:#fff;border-radius:999px;padding:22px 46px;box-shadow:0 8px 28px rgba(0,0,0,.35)'>"
               f"<img src='{_uri(invite)}' style='display:block;height:54px'></div>" if invite else "") + "</div>")


def design(lettre: str, d: dict) -> str:
    logo = _uri(BRAND / "assets" / "logo.png")
    base = (f"<html><head><meta charset='utf-8'><style>{_fonts()}body{{margin:0}}.c{{position:relative;width:{W}px;height:{H}px;"
            f"overflow:hidden;font-family:M;background:{NAVY}}}</style></head><body><div class='c'>")
    titre = _accent(d["titre"], d["mot"], KEY)
    top_logo = f"<img src='{logo}' style='position:absolute;left:50%;top:300px;transform:translateX(-50%);height:58px'>"
    center = (lambda fs=96, extra="": f"<div style='position:absolute;left:80px;right:80px;top:0;bottom:0;display:flex;flex-direction:column;"
              f"align-items:center;justify-content:center;text-align:center;gap:54px{extra}'>"
              f"{_badge()}<div style='{TITLE.format(fs=fs)}'>{titre}</div></div>")
    fond = _uri(d["fond"])
    if lettre == "A":      # BLEU AI PARTNERS : même image floutée, passée en bichromie bleue (noir et blanc + bleu de la marque)
        return base + (f"<img src='{fond}' style='position:absolute;inset:-60px;width:{W + 120}px;height:{H + 120}px;object-fit:cover;"
                       f"filter:blur(24px) grayscale(1) contrast(1.1)'>"
                       f"<div style='position:absolute;inset:0;background:{BLUE};mix-blend-mode:multiply'></div>"
                       f"<div style='position:absolute;inset:0;background:linear-gradient(to bottom,rgba(21,29,83,.55),rgba(21,29,83,.25) 45%,rgba(21,29,83,.7))'></div>"
                       + top_logo + center() + _bottom(d["invite"]) + "</div></body></html>")
    if lettre == "B":      # DUO : Thomas et l'invité détourés, face à face en bas, fond bleu nuit et lignes « montagne » d'AI Partners
        return base + (f"<div style='position:absolute;inset:0;background:radial-gradient(120% 70% at 50% 35%,#24317F 0%,{NAVY} 60%,#0B1038 100%)'></div>"
                       f"<img src='{_uri(BRAND / 'assets' / 'outro_bg.png')}' style='position:absolute;inset:0;width:{W}px;height:{H}px;object-fit:cover;"
                       f"mix-blend-mode:screen;opacity:.3'>"
                       f"<img src='{_uri(d['host_cut'])}' style='position:absolute;left:-760px;bottom:-170px;height:1250px'>"
                       f"<img src='{_uri(d['guest_cut'])}' style='position:absolute;left:-520px;bottom:-170px;height:1250px'>"
                       f"<div style='position:absolute;left:0;right:0;bottom:0;height:760px;background:linear-gradient(to bottom,rgba(11,16,56,0),rgba(11,16,56,.85) 75%)'></div>"
                       f"<img src='{logo}' style='position:absolute;left:50%;top:300px;transform:translateX(-50%);height:58px'>"
                       f"<div style='position:absolute;left:80px;right:80px;top:420px;display:flex;flex-direction:column;align-items:center;text-align:center;gap:44px'>"
                       f"{_badge()}<div style='{TITLE.format(fs=92)}'>{titre}</div></div>"
                       + _bottom(d["invite"]) + "</div></body></html>")
    if lettre == "C":      # NOIR ET BLANC : image nette en noir et blanc, voile sombre ; seuls le jaune et le logo de l'invité gardent la couleur
        return base + (f"<img src='{fond}' style='position:absolute;inset:0;width:{W}px;height:{H}px;object-fit:cover;object-position:{d['pos']};"
                       f"filter:grayscale(1) contrast(1.05) brightness(.9)'>"
                       f"<div style='position:absolute;inset:0;background:linear-gradient(to bottom,rgba(0,0,0,.55),rgba(0,0,0,.35) 40%,rgba(0,0,0,.75))'></div>"
                       + top_logo + center() + _bottom(d["invite"]) + "</div></body></html>")
    # D : ÉCRAN PARTAGÉ, Thomas en haut, l'invité en bas (comme dans le teaser), bandeau bleu nuit au milieu avec le titre
    return base + (f"<img src='{_uri(d['fond_host'])}' style='position:absolute;left:0;top:0;width:{W}px;height:{H // 2}px;object-fit:cover;"
                   f"object-position:{d['pos_host']};filter:saturate(.85)'>"
                   f"<img src='{fond}' style='position:absolute;left:0;top:{H // 2}px;width:{W}px;height:{H // 2}px;object-fit:cover;"
                   f"object-position:{d['pos']};filter:saturate(.85)'>"
                   f"<div style='position:absolute;inset:0;background:linear-gradient(to bottom,rgba(21,29,83,.55),rgba(21,29,83,.1) 25%,rgba(21,29,83,.1) 75%,rgba(21,29,83,.6))'></div>"
                   f"<img src='{logo}' style='position:absolute;left:50%;top:300px;transform:translateX(-50%);height:58px;filter:drop-shadow(0 2px 10px rgba(0,0,0,.5))'>"
                   f"<div style='position:absolute;left:0;right:0;top:50%;transform:translateY(-50%);background:{NAVY};padding:60px 70px 66px;"
                   f"display:flex;flex-direction:column;align-items:center;text-align:center;gap:40px;box-shadow:0 0 60px rgba(0,0,0,.45)'>"
                   f"{_badge()}<div style='{TITLE.format(fs=84)};text-shadow:none'>{d['titre2']}</div></div>"
                   + _bottom(d["invite"]) + "</div></body></html>")


def design_split(v: int, d: dict) -> str:
    """Variantes du design D (Arthur, 08/12/2026 : « fais des variations dans le style du D, et fais gaffe à ce qu'il n'y ait pas le
    logo sur la tête ») : deux photos l'une sur l'autre et un bandeau bleu nuit au milieu. Aucun logo ni texte sur un visage : le logo
    AI Partners va dans un bandeau (haut ou milieu), les photos sont décalées pour que les têtes restent dans la zone visible."""
    logo, logo_b = _uri(BRAND / "assets" / "logo.png"), _uri(BRAND / "assets" / "aip_logo_black.png")
    base = (f"<html><head><meta charset='utf-8'><style>{_fonts()}body{{margin:0}}.c{{position:relative;width:{W}px;height:{H}px;"
            f"overflow:hidden;font-family:M;background:{NAVY}}}</style></head><body><div class='c'>")
    host, guest = _uri(d["crop_host"]), _uri(d["crop_guest"])
    inv = (f"<span style='background:#fff;border-radius:999px;padding:14px 32px;display:inline-flex'>"
           f"<img src='{_uri(d['invite'])}' style='display:block;height:40px'></span>") if d["invite"] else ""
    avec = (f"<div style='display:flex;align-items:center;justify-content:center;gap:22px;color:#fff;font-weight:700;font-size:26px;"
            f"letter-spacing:.14em'>NOUVEL ÉPISODE AVEC {inv}</div>")

    def photo(src, top, h, pos, extra=""):
        return (f"<img src='{src}' style='position:absolute;left:0;top:{top}px;width:{W}px;height:{h}px;object-fit:cover;"
                f"object-position:{pos};{extra}'>")

    def band(top, h, inner, bg=NAVY):
        return (f"<div style='position:absolute;left:0;right:0;top:{top}px;height:{h}px;background:{bg};display:flex;flex-direction:column;"
                f"align-items:center;justify-content:center;text-align:center;gap:30px;box-shadow:0 0 50px rgba(0,0,0,.45)'>{inner}</div>")
    title = f"<div style='{TITLE.format(fs=80)};text-shadow:none;padding:0 60px'>{d['titre2']}</div>"
    if v == 1:     # bandeau du haut avec le logo, Thomas, bandeau titre, l'invitée ; mention de l'invité en bas
        return base + (photo(host, 200, 640, "50% 50%") + photo(guest, 1310, 610, "50% 50%")
                       + band(0, 200, f"<img src='{logo}' style='height:56px;margin-top:40px'>")
                       + band(840, 470, _badge() + title + avec) + "</div></body></html>")
    if v == 2:     # tout dans le bandeau du milieu (logo, TEASER, titre, invité) : photos sans aucun texte
        return base + (photo(host, 0, 720, "50% 50%") + photo(guest, 1200, 720, "50% 50%")
                       + band(720, 480, f"<img src='{logo}' style='height:48px'>" + _badge() + title + avec)
                       + "</div></body></html>")
    if v == 3:     # l'invitée en haut, Thomas en bas ; logo dans le bandeau du milieu
        return base + (photo(guest, 200, 640, "50% 50%") + photo(host, 1310, 610, "50% 50%")
                       + band(0, 200, f"<img src='{logo}' style='height:56px;margin-top:40px'>")
                       + band(840, 470, _badge() + title + avec) + "</div></body></html>")
    # 4 : comme 1, photos en noir et blanc légèrement teintées de bleu, bandeau bleu AI Partners
    bw = "filter:grayscale(1) contrast(1.05)"
    tint = "<div style='position:absolute;inset:0;background:rgba(37,138,243,.18);mix-blend-mode:multiply'></div>"
    return base + (photo(host, 200, 640, "50% 50%", bw) + photo(guest, 1310, 610, "50% 50%", bw) + tint
                   + band(0, 200, f"<img src='{logo}' style='height:56px;margin-top:40px'>")
                   + band(840, 470, _badge(color="#fff") + title.replace("text-shadow:none", "text-shadow:none;color:#fff") + avec, BLUE)
                   + "</div></body></html>")


def design_h(d: dict, w: int = 1920, h: int = 1080) -> str:
    """Même couverture que D3 pour le teaser HORIZONTAL 16:9 (Arthur, 08/12/2026 : « fais la même cover pour le teaser horizontal ») :
    les deux face à face, chacun du côté où il REGARDE L'AUTRE (photos serrées, hauteur entière de la caméra), bandeau bleu nuit au milieu avec le logo
    AI Partners, « TEASER », le titre et « Nouvel épisode avec <logo> ». Aucun texte ni logo sur un visage."""
    logo = _uri(BRAND / "assets" / "logo.png")
    # LES DEUX SE REGARDENT (Arthur, 08/12/2026 : « inverse les deux interlocuteurs pour qu'ils se regardent, retiens ça comme règle ») :
    # celui dont la tête est tournée vers la droite de l'image (yaw YuNet > 0) va à GAUCHE, l'autre à droite
    left, right = d["crop_guest_h"], d["crop_host_h"]
    if d.get("yaw_host", 0) > d.get("yaw_guest", 0):
        left, right = right, left
    bw = 820                                               # largeur du bandeau central
    pw = (w - bw) // 2
    inv = (f"<span style='background:#fff;border-radius:999px;padding:12px 28px;display:inline-flex'>"
           f"<img src='{_uri(d['invite'])}' style='display:block;height:34px'></span>") if d["invite"] else ""
    avec = (f"<div style='display:flex;align-items:center;justify-content:center;gap:20px;color:#fff;font-weight:700;font-size:23px;"
            f"letter-spacing:.14em'>NOUVEL ÉPISODE AVEC {inv}</div>")
    title = f"<div style='{TITLE.format(fs=66)};text-shadow:none;padding:0 50px'>{d['titre2']}</div>"
    photo = (lambda src, left: f"<img src='{src}' style='position:absolute;left:{left}px;top:0;width:{pw}px;height:{h}px;"
             f"object-fit:cover;object-position:50% 50%'>")
    return (f"<html><head><meta charset='utf-8'><style>{_fonts()}body{{margin:0}}.c{{position:relative;width:{w}px;height:{h}px;"
            f"overflow:hidden;font-family:M;background:{NAVY}}}</style></head><body><div class='c'>"
            + photo(_uri(left), 0) + photo(_uri(right), w - pw)
            + f"<div style='position:absolute;top:0;bottom:0;left:{pw}px;width:{bw}px;background:{NAVY};display:flex;flex-direction:column;"
              f"align-items:center;justify-content:center;text-align:center;gap:36px;box-shadow:0 0 50px rgba(0,0,0,.45)'>"
              f"<img src='{logo}' style='height:46px;margin-bottom:24px'>{_badge()}{title}{avec}</div>"
            + "</div></body></html>")


def main(episode: str = "E24") -> Path:
    from PIL import Image, ImageDraw, ImageFont
    ep = next((ROOT / "EPISODES" / "ai-corner").glob(f"{episode}_*"))
    w = ep / "travail"
    out = w / "couverture_teaser"
    out.mkdir(parents=True, exist_ok=True)
    clips = json.loads((w / "clips.json").read_text(encoding="utf-8"))
    choix = json.loads((w / "miniatures" / "miniature_choisie.json").read_text(encoding="utf-8"))
    cams = ep / "rushs" / "cameras"

    def frame(cam: Path, t: float, name: str) -> Path:
        p = out / name
        if not p.exists():
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(cam), "-frames:v", "1", "-q:v", "2", str(p)],
                           check=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return p

    gt, ht = float(choix.get("guest_t") or 0), float(choix.get("host_t") or 0)
    cut = w / "work" / "thumbnail" / "cutouts"
    company = clips.get("company", "")
    g = BRAND / "assets" / "guests"
    cands = [g / f"{company.lower()}_on_light.{x}" for x in ("svg", "png")] + [g / f"{company.lower()}.{x}" for x in ("svg", "png")]
    titre = _fr(" ".join(choix.get("lines") or []) or clips.get("episode_title", ""))
    d = {"titre": titre, "mot": (sys.argv[sys.argv.index("--mot") + 1] if "--mot" in sys.argv else titre.split()[-2]),
         "fond": frame(next(cams.glob("invite_*.mp4")), gt, "fond_invite.jpg"),
         "fond_host": frame(next(cams.glob("animateur_*.mp4")), ht, "fond_animateur.jpg"),
         "guest_cut": next(cut.glob(f"*_f_{gt:08.2f}.png"), None) or sorted(cut.glob("frames_guest*.png"))[-1],
         "host_cut": next(cut.glob(f"*_f_{ht:08.2f}.png"), None) or sorted(cut.glob("frames_host*.png"))[-1],
         "pos": "53% 50%", "pos_host": "40% 50%",
         "invite": next((f for f in cands if f.exists()), None)}
    lines = choix.get("lines") or []                       # titre en 2 lignes pour le bandeau (D) : coupure après « : »
    if len(lines) == 4:
        d["titre2"] = _accent(_fr(" ".join(lines[:2])), d["mot"], KEY) + "<br>" + _accent(_fr(" ".join(lines[2:])), d["mot"], KEY)
    else:
        d["titre2"] = _accent(titre, d["mot"], KEY)
    def tight(src: Path, cutout: Path, name: str) -> Path:
        """Recadre l'image de la caméra serré sur la personne (1,5:1), tête dans le tiers haut : position tirée du détourage."""
        import numpy as np
        a = np.array(Image.open(cutout).split()[3]) > 128
        rows = np.where(a.any(1))[0]
        top = int(rows[0])
        xs = np.where(a[top:top + 260].any(0))[0]
        cx = int(xs.mean())
        im = Image.open(src).convert("RGB")
        cw = 1150
        ch = int(cw / 1.5)
        x0 = max(0, min(im.width - cw, cx - cw // 2))
        y0 = max(0, min(im.height - ch, top - int(ch * .12)))
        p = out / name
        im.crop((x0, y0, x0 + cw, y0 + ch)).save(p, quality=95)
        return p
    d["crop_host"] = tight(d["fond_host"], d["host_cut"], "fond_animateur_serre.jpg")
    d["crop_guest"] = tight(d["fond"], d["guest_cut"], "fond_invite_serre.jpg")
    def tight_h(src: Path, cutout: Path, name: str, width: int = 550) -> Path:
        """Bande verticale (550 / 1080) de l'image de la caméra, centrée sur la tête : pour la couverture 16:9."""
        import numpy as np
        a = np.array(Image.open(cutout).split()[3]) > 128
        top = int(np.where(a.any(1))[0][0])
        cx = int(np.where(a[top:top + 260].any(0))[0].mean())
        im = Image.open(src).convert("RGB")
        cw = int(im.height * width / 1080)
        x0 = max(0, min(im.width - cw, cx - cw // 2))
        p = out / name
        im.crop((x0, 0, x0 + cw, im.height)).save(p, quality=95)
        return p
    from .thumbnail import score_frame                     # sens de la tête : > 0 = tournée vers la droite de l'image
    for k, f in (("yaw_host", d["fond_host"]), ("yaw_guest", d["fond"])):
        sc = score_frame(f, "left")
        d[k] = sc["yaw"] if sc else 0.0
    d["crop_host_h"] = tight_h(d["fond_host"], d["host_cut"], "fond_animateur_vertical.jpg")
    d["crop_guest_h"] = tight_h(d["fond"], d["guest_cut"], "fond_invite_vertical.jpg")
    if "--horizontal" in sys.argv:                         # couverture du teaser 16:9, même design que D3
        return _shot(design_h(d), out / "teaser_couverture_16x9.png", size=(1920, 1080))
    if "--split" in sys.argv:                              # variantes du design D
        files = [_shot(design_split(v, d), out / f"design_D{v}.png") for v in (1, 2, 3, 4)]
        tw, th = 360, 640
        sheet = Image.new("RGB", (tw * 4 + 20 * 5, th + 110), "white")
        dr = ImageDraw.Draw(sheet)
        try:
            font = ImageFont.truetype(str(BRAND / "assets" / "fonts" / "Metropolis-Bold.ttf"), 34)
        except OSError:
            font = None
        for i, f in enumerate(files):
            dr.text((20 + i * (tw + 20) + tw // 2 - 22, 25), f"D{i + 1}", fill=NAVY, font=font)
            sheet.paste(Image.open(f).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS), (20 + i * (tw + 20), 90))
        p = out / "planche_couvertures_D.jpg"
        sheet.save(p, quality=90)
        return p
    if "--final" in sys.argv:
        lettre = sys.argv[sys.argv.index("--final") + 1]
        html = design_split(int(lettre[1]), d) if len(lettre) == 2 and lettre[0] == "D" else design(lettre, d)
        return _shot(html, out / "teaser_vertical_couverture.png")
    lettres = "ABCD"
    files = [_shot(design(l, d), out / f"design_{l}.png") for l in lettres]
    ref = w / "miniatures_shorts" / "short_1_miniature.png"     # pour comparer avec la couverture d'un short
    if ref.exists():
        lettres, files = lettres + "-", files + [ref]
    tw, th = 360, 640
    sheet = Image.new("RGB", (tw * len(files) + 20 * (len(files) + 1), th + 110), "white")
    dr = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(str(BRAND / "assets" / "fonts" / "Metropolis-Bold.ttf"), 34)
    except OSError:
        font = None
    for i, (l, f) in enumerate(zip(lettres, files)):
        dr.text((20 + i * (tw + 20) + tw // 2 - (12 if l != '-' else 70), 25), l if l != '-' else 'short (actuel)', fill=NAVY, font=font)
        sheet.paste(Image.open(f).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS), (20 + i * (tw + 20), 90))
    p = out / "planche_couvertures.jpg"
    sheet.save(p, quality=90)
    return p


if __name__ == "__main__":
    print(main(sys.argv[sys.argv.index("--episode") + 1] if "--episode" in sys.argv else "E24"))
