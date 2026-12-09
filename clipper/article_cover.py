"""Couverture de l'article de blog, en FRANÇAIS ET en ANGLAIS (Arthur, 09/12/2026 : « je veux bien que tu crées à chaque fois l'image
et que tu la mettes sur Webflow ; refais ce modèle depuis le dépôt » ; consigne de Mohamed : copie du modèle Canva « AI PARTNERS -
ARTICLE TEMPLATE », titre de l'article à la place du texte, vérifier qu'il tient sans déborder, 1920 x 1080, WebP, champ
main-image-image-field de Webflow avec le titre en texte alternatif, sans toucher au statut brouillon / publié).

Le modèle Canva est refait dans le dépôt, sans passer par Canva ni par une conversion :
- fond = `MARQUES/<marque>/assets/article/fond_couverture_article.png` : fond bleu nuit, grand « A » en filigrane, lueur bleue en bas et
  logo AI PARTNERS, reconstitué le 09/12/2026 à partir des 34 couvertures déjà publiées sur le blog (médiane image par image, le titre
  changeant d'une couverture à l'autre) ;
- titre = Inter SemiBold blanc, centré (mesuré sur la couverture Coty : corps ≈ 96 px, interligne 1,09, centre du bloc à y ≈ 540),
  3 lignes au plus, corps réduit jusqu'à ce que le titre tienne dans sa zone ; contrôle sur l'image rendue (aucun pixel du titre hors
  de la zone) ;
- sortie en WebP directement (Pillow, qualité 90), nommée comme sur le blog : `<slug>-fr.webp`, `<slug>-en.webp`.

Titre par défaut = le H1 de l'article sans l'année entre parenthèses ; une ligne « | Titre de couverture | fr | en | » dans
`paquet_publication.md` le remplace.

Lancer : python -m clipper.article_cover --episode E24 [--title-fr "…"] [--title-en "…"]
Sorties : EPISODES/<marque>/<épisode>/travail/article/couverture/<slug>-fr.webp, <slug>-en.webp (+ planche.jpg pour regarder).
"""
from __future__ import annotations

import html
import re
import sys
from pathlib import Path

from .lab_miniatures_shorts import BRAND, ROOT, _shot, _uri

W, H = 1920, 1080
FONT = BRAND / "assets" / "fonts" / "Inter-VF.ttf"
BG = BRAND / "assets" / "article" / "fond_couverture_article.png"
WEIGHT = 680
TRACKING = -0.025            # espacement des lettres, en em
MAX_W = 1660                 # ligne la plus longue de la couverture Coty : 141 -> 1782 px
ZONE = (100, 365, 1820, 735)  # le titre doit rester dedans : sous le logo (bas du logo ≈ 318), au-dessus du bas de l'image
CENTER_Y = 521
LEADING = 0.97
SIZES = range(110, 63, -2)
ZONE_TOLERANCE = 3            # pixels clairs tolérés hors zone (bruit de compression du fond)


def _font(size: int):
    from PIL import ImageFont
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_axes([32, WEIGHT])         # axes d'Inter : opsz, wght
    except Exception:
        pass
    return f


def _width(text: str, size: int) -> float:
    return _font(size).getlength(text) + TRACKING * size * (len(text) - 1)


def _wrap(title: str, size: int, max_lines: int = 3) -> list[str] | None:
    """Coupe le titre en lignes équilibrées (≤ MAX_W) : on cherche la coupe la plus régulière parmi celles qui tiennent."""
    words = title.split()
    if _width(title, size) > max_lines * MAX_W:  # ne tiendra jamais : inutile d'essayer toutes les coupes
        return None
    best = None
    for n in range(1, max_lines + 1):
        if n > len(words):
            break

        def splits(ws, k):
            if k == 1:
                yield [ws]
                return
            for i in range(1, len(ws) - k + 2):
                for rest in splits(ws[i:], k - 1):
                    yield [ws[:i]] + rest
        for parts in splits(words, n):
            lines = [" ".join(p) for p in parts]
            ws = [_width(l, size) for l in lines]
            if max(ws) > MAX_W:
                continue
            # jamais une ligne qui commence par « : » ou un mot d'une lettre seul en fin de ligne
            if any(l.split()[0] in (":", "?", "!") for l in lines) or any(len(l.split()[-1]) == 1 for l in lines[:-1]):
                continue
            score = max(ws) - min(ws)
            if best is None or score < best[0]:
                best = (score, lines)
        if best:
            return best[1]
    return None


def layout(title: str) -> tuple[int, list[str]]:
    for size in SIZES:
        lines = _wrap(title, size)
        if lines and len(lines) * size * LEADING <= ZONE[3] - ZONE[1]:
            return size, lines
    raise ValueError(f"titre trop long pour la couverture, à raccourcir : {title!r}")


def _fr_spaces(t: str) -> str:
    nb = " "
    return re.sub(r"\s+([:;?!])", nb + r"\1", t)


def page(title: str) -> str:
    size, lines = layout(title)
    block_h = len(lines) * size * LEADING
    top = CENTER_Y - block_h / 2
    body = "<br>".join(html.escape(l) for l in lines)
    return (f"<html><head><meta charset='utf-8'><style>@font-face{{font-family:I;src:url('{_uri(FONT)}');font-weight:100 900}}"
            f"body{{margin:0}}.c{{position:relative;width:{W}px;height:{H}px;overflow:hidden;background:url('{_uri(BG)}') 0 0/{W}px {H}px}}"
            f".t{{position:absolute;left:0;right:0;top:{top:.0f}px;text-align:center;color:#fff;font-family:I;font-weight:{WEIGHT};"
            f"font-variation-settings:'opsz' 32;font-size:{size}px;line-height:{LEADING};letter-spacing:{TRACKING}em;white-space:nowrap}}"
            f"</style></head><body><div class='c'><div class='t'>{body}</div></div></body></html>")


def overflow(png: Path) -> int:
    """Nombre de pixels du titre (clairs, absents du fond) hors de la zone permise : 0 attendu."""
    import numpy as np
    from PIL import Image
    a = np.asarray(Image.open(png).convert("L"), dtype=np.int16)
    b = np.asarray(Image.open(BG).convert("L").resize((W, H)), dtype=np.int16)
    text = (a - b) > 60
    x0, y0, x1, y1 = ZONE
    inside = np.zeros_like(text)
    inside[y0:y1, x0:x1] = True
    return int((text & ~inside).sum())


def render(title: str, out_webp: Path) -> Path:
    from PIL import Image
    out_webp.parent.mkdir(parents=True, exist_ok=True)
    png = out_webp.with_suffix(".png")
    _shot(page(title), png, size=(W, H))
    bad = overflow(png)
    if bad > ZONE_TOLERANCE:
        raise RuntimeError(f"le titre déborde de sa zone ({bad} pixels) : {out_webp.name}")
    Image.open(png).convert("RGB").save(out_webp, "WEBP", quality=90, method=6)
    png.unlink()
    return out_webp


def titles(art: Path) -> dict[str, str]:
    """Titre de couverture de chaque langue : ligne « Titre de couverture » du paquet, sinon le H1 sans l'année."""
    out = {}
    pq = art / "paquet_publication.md"
    if pq.exists():
        m = re.search(r"^\|\s*Titre de couverture\s*\|([^|]+)\|([^|]+)\|", pq.read_text(encoding="utf-8"), re.M)
        if m:
            out = {"fr": m.group(1).strip(), "en": m.group(2).strip()}
    for lang in ("fr", "en"):
        f = art / f"article_{lang.upper()}.md"
        if lang not in out and f.exists():
            h1 = next((l[2:].strip() for l in f.read_text(encoding="utf-8").splitlines() if l.startswith("# ")), "")
            out[lang] = re.sub(r"\s*\(\d{4}\)\s*$", "", h1)
    return out


def slug(art: Path) -> str:
    pq = art / "paquet_publication.md"
    m = re.search(r"^\|\s*Slug\s*\|\s*([a-z0-9-]+)", pq.read_text(encoding="utf-8"), re.M) if pq.exists() else None
    if not m:
        raise ValueError("slug introuvable dans paquet_publication.md (ligne « | Slug | … |)")
    return m.group(1)


def alt(title: str) -> str:
    """Texte alternatif, comme sur les couvertures déjà publiées : « <titre> - AI Partners »."""
    return f"{title} - AI Partners"


def main(episode: str) -> list[Path]:
    from PIL import Image
    ep = next((ROOT / "EPISODES" / "ai-corner").glob(f"{episode}_*"))
    art = ep / "travail" / "article"
    t = titles(art)
    for lang in ("fr", "en"):
        flag = f"--title-{lang}"
        if flag in sys.argv:
            t[lang] = sys.argv[sys.argv.index(flag) + 1]
    if set(t) != {"fr", "en"}:
        raise ValueError("il faut les deux articles (article_FR.md et article_EN.md) : une couverture par langue")
    s = slug(art)
    out = art / "couverture"
    files = [render(_fr_spaces(t["fr"]), out / f"{s}-fr.webp"), render(t["en"], out / f"{s}-en.webp")]
    sheet = Image.new("RGB", (2 * 960 + 60, 540 + 40), "white")
    for i, f in enumerate(files):
        sheet.paste(Image.open(f).convert("RGB").resize((960, 540)), (20 + i * 980, 20))
    sheet.save(out / "planche.jpg", quality=88)
    (out / "alt.txt").write_text(f"fr\t{alt(t['fr'])}\nen\t{alt(t['en'])}\n", encoding="utf-8")
    return files


if __name__ == "__main__":
    for f in main(sys.argv[sys.argv.index("--episode") + 1] if "--episode" in sys.argv else "E24"):
        print(f)
