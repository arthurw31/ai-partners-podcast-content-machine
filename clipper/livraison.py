"""Dossier LIVRABLES d'un épisode : les versions finales de chaque livrable, rangées et nommées clairement, prêtes à être
copiées telles quelles sur le Drive (Arthur, 13/10/2026 : « une fois tout fait, un dossier qui ait toutes les versions
finales de chaque livrable, pour qu'on n'ait plus qu'à le copier dans le Drive »).

`python -m clipper livraison --brand <m> --input <E>.mp4` -> EPISODES/<marque>/<épisode>/LIVRABLES/ :
    LISEZMOI.md              quoi publier où, titre, état des contrôles, ce qui manque
    1_episode_youtube/       épisode .mp4 · miniature.jpg / _HD.png · titre_et_description.md
    2_shorts/short_N/        UN dossier par short : short_N_<titre>.mp4 + ses 3 textes (short_N_linkedin_thomas_FR.txt,
                             short_N_linkedin_AIPARTNERS_EN.txt, short_N_instagram_tiktok_youtube_FR.txt : à coller tels quels)
    3_carrousel_linkedin/    carrousel.pdf · slides/ · post_linkedin.md
    4_newsletter/            email.html · email.txt · objet.txt · apercu.png · images/
    5_teaser/                teaser .mp4, teaser vertical (9:16) + sa couverture, textes
    6_pour_validation_invite/  À PARTAGER À L'INVITÉ (lien du dossier Drive) : épisode, teaser, shorts et posts de communication,
                             nommés pour lui (Arthur, 02/12/2026 : « tous les éléments à envoyer à l'invité pour qu'ils checkent »)
    7_article_blog/          article GEO du site, en FRANÇAIS ET EN ANGLAIS (article_FR.md, article_EN.md) + couvertures <slug>-fr/-en.webp + paquet_publication.md
                             (title, meta, slug, schéma, image, vérification des faits) ; brouillon déjà créé dans Webflow (08/12/2026)

Le pipeline n'écrit JAMAIS dans LIVRABLES : seule cette commande le fait, à partir de travail/. Chaque élément est contrôlé
(QA OK, miniature et titre validés par l'équipe, carrousel / newsletter / posts plus récents que les choix dont ils
dépendent) ; ce qui n'est pas prêt est copié quand même s'il existe, mais signalé « À REVOIR » dans LISEZMOI.md.
On relance la commande après chaque retouche : LIVRABLES est refait (ce ne sont que des copies).
"""
from __future__ import annotations

import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

from .config import episode_home

OK, WARN, MISSING = "OK", "À REVOIR", "MANQUANT"


def _qa_status(f: Path) -> str:
    if not f.exists():
        return ""
    m = re.search(r"—\s*(OK|ATTENTION|ÉCHEC)\s*$", f.read_text(encoding="utf-8").splitlines()[0])
    return m.group(1) if m else ""


def _copy(src: Path, dst: Path, done: list) -> None:
    """Lien dur vers le fichier de travail/ (même contenu, aucune place en plus : Arthur, 20/11/2026, disque plein) ;
    copie si le lien est impossible (autre disque). Un lien qui pointe vers une ancienne version est refait."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and os.path.samefile(src, dst):
        done.append(dst)
        return
    if not dst.exists() or dst.stat().st_size != src.stat().st_size or dst.stat().st_mtime < src.stat().st_mtime \
            or os.stat(dst).st_nlink == 1:
        tmp = dst.with_name(dst.name + ".tmp")
        tmp.unlink(missing_ok=True)
        try:
            os.link(src, tmp)
        except OSError:
            shutil.copy2(src, tmp)
        os.replace(tmp, dst)
    done.append(dst)


GUEST_DIR = "6_pour_validation_invite"


def _name(s: str) -> str:
    """Nom lisible dans un nom de fichier (« Shana Inch » -> « Shana_Inch »), casse gardée."""
    return re.sub(r"[^\w-]+", "_", s, flags=re.UNICODE).strip("_") or "x"


def _guest_folder(work: Path, out: Path, done: list, clips: dict, title: dict, stem: str) -> list:
    """Dossier à partager à l'invité : ses vidéos et les 4 posts de communication (modèle « Communication AI Corner » de l'équipe :
    post de l'entreprise invitée EN, post de l'invité FR, post AI PARTNERS EN, post de Thomas FR), en .docx + un .txt par post."""
    rows = []
    g = out / GUEST_DIR
    guest, company = clips.get("guest") or "l'invité", clips.get("company") or "l'entreprise"
    num = stem.split("_")[0]
    yt = title.get("youtube") or num
    # 1. épisode complet (+ sa miniature), 2. teaser, 3. shorts : les MÊMES fichiers que dans les dossiers 1, 2 et 5 (liens durs)
    ep = sorted((work / "episode").glob("*_episode.mp4")) if (work / "episode").exists() else []
    if ep:
        _copy(ep[0], g / "1_Episode_complet" / f"AI_Corner_{num}_episode_complet.mp4", done)
        mini = work / "miniatures" / "miniature_finale.jpg"
        if mini.exists():
            _copy(mini, g / "1_Episode_complet" / f"AI_Corner_{num}_miniature_YouTube.jpg", done)
    tz = work / "livrables" / "teaser_16x9.mp4"            # avec sa couverture en 1re image (08/12/2026), sinon le rendu
    if not tz.exists():
        tz = work / "renders" / "teaser.mp4"
    if tz.exists():
        _copy(tz, g / "2_Teaser" / f"AI_Corner_{num}_teaser.mp4", done)
    tv = work / "livrables" / "teaser_vertical_9x16.mp4"
    if tv.exists():
        _copy(tv, g / "2_Teaser" / f"AI_Corner_{num}_teaser_vertical.mp4", done)
    n_sh = 0
    for c in clips.get("clips", []):
        n = int(c["index"])
        found = sorted((work / "livrables").glob(f"clip_{n:02d}_*_9x16.mp4")) if (work / "livrables").exists() else []
        if found:
            n_sh += 1
            _copy(found[0], g / "3_Shorts" / f"Short_{n}_{_slug(c.get('hook_title') or c.get('title', ''), 45)}.mp4", done)
    # 4. posts de communication
    tj = work / "teaser_clip.json"
    tc = json.loads(tj.read_text(encoding="utf-8")) if tj.exists() else {}
    rel = clips.get("release") or {}
    posts = [(f"Post {company} (anglais)", "linkedin_company_en", f"1_Post_LinkedIn_{_name(company)}_EN"),
             (f"Post {guest} (français)", "linkedin_guest_fr", f"2_Post_LinkedIn_{_name(guest)}_FR"),
             ("Post AI PARTNERS (anglais)", "linkedin_post", "3_Post_LinkedIn_AI_PARTNERS_EN"),
             ("Post Thomas Spitz (français)", "linkedin_thomas_fr", "4_Post_LinkedIn_Thomas_Spitz_FR")]
    have = [(lab, k, f) for lab, k, f in posts if (tc.get(k) or "").strip()]
    pd = g / "4_Posts_de_communication"
    # un seul document avec tous les posts (Arthur, 02/12/2026 : « pas besoin de mettre ici tous les posts, juste le docx »)
    pd.mkdir(parents=True, exist_ok=True)
    if have:
        try:
            from docx import Document
            from docx.shared import Pt
            d = Document()
            d.add_heading("Communication AI Corner", 0)
            d.add_paragraph(f"{company} - {guest}").runs[0].bold = True
            for lab, val in (("Titre", yt), ("Date de sortie", rel.get("date") or "à venir"),
                             ("Lien YouTube", rel.get("youtube") or clips.get("episode_url") or "à venir"),
                             ("Lien Ausha", rel.get("ausha") or "à venir"), ("Lien Spotify", rel.get("spotify") or "à venir")):
                para = d.add_paragraph()
                para.add_run(f"{lab} : ").bold = True
                para.add_run(str(val))
            for lab, k, _f in have:
                d.add_paragraph("-------------------")
                d.add_heading(lab, level=2)
                for block in tc[k].strip().split("\n"):
                    para = d.add_paragraph(block)
                    para.paragraph_format.space_after = Pt(2)
            p = pd / f"Communication_AI_Corner_{num}.docx"
            d.save(p)
            done.append(p)
        except ImportError:
            pass
    missing = [lab for lab, k, _f in posts if (lab, k, _f) not in have]
    rows.append((OK if ep and tz.exists() and n_sh and not missing else WARN, "dossier pour l'invité (6)",
                 f"épisode, teaser, {n_sh} shorts, {len(have)} posts" + (" ; manque : " + ", ".join(missing) if missing else "")))
    return rows


def _slug(s: str, n: int = 50) -> str:
    from .compose import slugify
    return slugify(s, n)


def build(brand, video: Path, work: Path) -> tuple[Path, list[tuple[str, str, str]]]:
    """Construit LIVRABLES/ ; renvoie (dossier, lignes [(statut, livrable, détail)])."""
    home = episode_home(work)
    out = home / "LIVRABLES"
    out.mkdir(exist_ok=True)
    rows: list[tuple[str, str, str]] = []
    done: list[Path] = []
    stem = video.stem
    clips = json.loads((work / "clips.json").read_text(encoding="utf-8")) if (work / "clips.json").exists() else {"clips": []}

    # ---- titre et miniature (validations de l'équipe)
    tv = work / "titres" / "titre_valide.json"
    title = json.loads(tv.read_text(encoding="utf-8")) if tv.exists() else {}
    rows.append((OK if title else WARN, "titre YouTube", title.get("youtube", "pas encore validé (`titles --pick N`)")))
    mc = work / "miniatures" / "miniature_choisie.json"
    thumb = work / "miniatures" / "miniature_finale.jpg"
    thumb_t = thumb.stat().st_mtime if thumb.exists() else 0

    # ---- 1. épisode YouTube
    d1 = out / "1_episode_youtube"
    epi = work / "episode" / f"{stem}_episode.mp4"
    if epi.exists():
        _copy(epi, d1 / epi.name, done)
        st = _qa_status(work / "qa" / "episode.md")
        rows.append((OK if st == "OK" else WARN, "épisode complet", f"{epi.name} — contrôle qualité : {st or 'pas fait'}"))
        # versions par plateforme (…_episode_SPOTIFY.mp4, …_episode_YOUTUBE_1440p.mp4), faites dans travail/episode/ :
        # elles doivent passer par ici, sinon le ménage ci-dessous les efface (04/11/2026)
        for v in sorted(epi.parent.glob(f"{stem}_episode_*.mp4")):
            if "apercu" not in v.stem:
                _copy(v, d1 / v.name, done)
                rows.append((OK, "épisode, version plateforme", v.name))
    else:
        rows.append((MISSING, "épisode complet", "pas encore rendu en 1080p (`episode-render`)"))
    if thumb.exists() and mc.exists():
        _copy(thumb, d1 / "miniature.jpg", done)
        hd = thumb.with_name("miniature_finale_HD.png")
        if hd.exists():
            _copy(hd, d1 / "miniature_HD.png", done)
        rows.append((OK, "miniature", "choisie par l'équipe"))
    else:
        rows.append((MISSING, "miniature", "pas encore choisie (`thumbnail --pick N`)"))
    desc = work / "episode" / "description_youtube.md"
    if desc.exists():
        txt = desc.read_text(encoding="utf-8")
        ok_t = bool(title) and title.get("youtube", "") in txt
        (d1 / "titre_et_description.md").write_text(txt, encoding="utf-8")
        done.append(d1 / "titre_et_description.md")
        rows.append((OK if ok_t else WARN, "titre + description YouTube",
                     "titre validé repris" if ok_t else "la description n'a pas le titre validé : relancer `episode-plan`"))

    # ---- 2. shorts (avec outro) + posts
    d2 = out / "2_shorts"
    for c in clips.get("clips", []):
        n = int(c["index"])
        found = sorted((work / "livrables").glob(f"clip_{n:02d}_*_9x16.mp4")) if (work / "livrables").exists() else []
        mp4 = found[0] if found else work / "livrables" / f"clip_{n:02d}_9x16.mp4"
        label = c.get("hook_title") or c.get("title", "")
        if not mp4.exists():
            rows.append((MISSING, f"short {n}", f"« {label} » : pas encore livré (`render` puis `outro`)"))
            continue
        sd = d2 / f"short_{n}"     # UN sous-dossier par short : la vidéo et ses 3 textes (Arthur, 21/10/2026 : « pour que ce soit structuré »)
        dst = sd / f"short_{n}_{_slug(label, 45)}.mp4"
        _copy(mp4, dst, done)
        st = _qa_status(work / "qa" / f"clip_{n:02d}.md")
        problems = []
        # miniature du short (design E), aussi collée en 1re image de la vidéo par `outro` (Arthur, 19/11/2026)
        cov = work / "miniatures_shorts" / f"short_{n}_miniature.png"
        if cov.exists():
            _copy(cov, sd / f"short_{n}_miniature.png", done)
        else:
            problems.append("pas de miniature de short (`python -m clipper.lab_miniatures_shorts --episode E<n> --final` puis `outro`)")
        if st == "ÉCHEC":
            problems.append("contrôle qualité en ÉCHEC")
        if mp4.stat().st_mtime < thumb_t:
            problems.append("outro faite AVANT le choix de la miniature (`outro --only N`)")
        rows.append((WARN if problems else OK, f"short {n}", f"« {label} » ({st or 'qa ?'})" + (" — " + "; ".join(problems) if problems else "")))
        # trois textes par short (Arthur, 21/10/2026) : LinkedIn FR, LinkedIn EN, Instagram / TikTok / YouTube Shorts FR
        from .posts import check_texts
        # 19/11/2026 : le post français est celui du LinkedIn de THOMAS (« comme si Thomas parlait ») ; les épisodes livrés avant
        # gardent leur ancien « même post en français » (linkedin_post_fr -> linkedin_FR.txt)
        fr = ("linkedin_thomas_fr", "linkedin_thomas_FR") if c.get("linkedin_thomas_fr") or not c.get("linkedin_post_fr") else ("linkedin_post_fr", "linkedin_FR")
        en = "linkedin_EN" if fr[0] == "linkedin_post_fr" else "linkedin_AIPARTNERS_EN"     # noms d'avant gardés pour les épisodes livrés
        names = (fr, ("linkedin_post", en), ("social_post_fr", "instagram_tiktok_youtube_FR"))
        post = next(iter(sorted((work / "posts").glob(f"clip_{n:02d}_*.md"))), None) if (work / "posts").exists() else None
        have = [(k, nm) for k, nm in names if (c.get(k) or "").strip()]
        for k, nm in have:
            f = sd / f"short_{n}_{nm}.txt"
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(c[k].strip() + "\n", encoding="utf-8")
            done.append(f)
        if len(have) == len(names):
            stale = bool(post) and post.stat().st_mtime < mp4.stat().st_mtime - 6 * 3600
            issues = [] if fr[0] == "linkedin_post_fr" else check_texts(c, brand.cfg.get("publication") or {}, str(clips.get("episode_url") or ""))
            rows.append((WARN if stale or issues else OK, f"textes short {n} (LinkedIn de Thomas FR, LinkedIn AI PARTNERS EN, Instagram / TikTok / YouTube Shorts)",
                         "; ".join(issues) if issues else ("écrits avant le dernier montage du short : à relire (`posts --only N --force`)" if stale else "à jour")))
        elif have:
            rows.append((WARN, f"textes short {n}", "il manque des textes (LinkedIn de Thomas, LinkedIn AI PARTNERS ou Instagram / TikTok / YouTube Shorts) : `posts --only N --force`"))
        else:
            rows.append((MISSING, f"textes short {n}", "pas encore rédigés (`posts`)"))

    # ---- 3. carrousel LinkedIn
    d3 = out / "3_carrousel_linkedin"
    car = work / "carrousel"
    final = car / "final"
    style = ((brand.cfg.get("carousel") or {}).get("style") or "")
    src = final if final.exists() and any(final.glob("*.pdf")) else (car / style if style and (car / style).exists() else None)
    if src:
        pdf = next(iter(sorted(src.glob("*.pdf"))))
        _copy(pdf, d3 / "carrousel.pdf", done)
        for p in sorted(src.glob("slide_*.png")):
            _copy(p, d3 / "slides" / p.name, done)
        post = src / "post_linkedin.md" if (src / "post_linkedin.md").exists() else car / "post_linkedin.md"
        if post.exists():
            _copy(post, d3 / "post_linkedin.md", done)
        validated = src == final
        rows.append((OK if validated else WARN, "carrousel LinkedIn",
                     f"style {style or '?'}" + ("" if validated else " — pas encore validé par l'équipe (`carousel --final STYLE`)")))
    else:
        rows.append((MISSING, "carrousel LinkedIn", "pas encore fait (`carousel`)"))

    # ---- 4. newsletter
    d4 = out / "4_newsletter"
    nl = work / "newsletter"
    src = nl / "final" if (nl / "final").exists() else nl
    if (src / "email.html").exists():
        for f in ("email.html", "email.txt", "objet.txt", "apercu.png", "email_a_envoyer.html", "email_hubspot_module.html"):
            g = src / f if (src / f).exists() else nl / f
            if g.exists():
                _copy(g, d4 / f, done)
        for p in sorted((src / "images").glob("*")) if (src / "images").exists() else []:
            _copy(p, d4 / "images" / p.name, done)
        problems = []
        if src != nl / "final":
            problems.append("pas encore validée (`newsletter --final`, après la mise en ligne YouTube)")
        yt = src / "images" / "episode_youtube.jpg"
        if thumb.exists() and yt.exists() and (src / "email.html").stat().st_mtime < thumb_t:
            problems.append("faite AVANT le choix de la miniature : image à refaire (`newsletter --render`, ou `newsletter --force` pour réécrire le texte)")
        rows.append((WARN if problems else OK, "newsletter", "; ".join(problems) or "à jour"))
    else:
        rows.append((MISSING, "newsletter", "pas encore faite (`newsletter`)"))

    # ---- 5. teaser
    t = work / "episode" / f"{stem.split('_')[0]}_teaser_final.mp4"
    if not t.exists():   # E24 (02/12/2026) : seul E23 avait ce fichier, fait à la main ; sinon le teaser rendu par `episode-render`
        t = work / "renders" / "teaser.mp4"
    # teaser HORIZONTAL avec la même couverture que le vertical en 1re image (Arthur, 08/12/2026 : « fais la même cover pour le teaser
    # horizontal ») : `lab_couverture_teaser --horizontal` puis `prepend_cover` sur une copie (le teaser de l'épisode n'est pas touché)
    cov_h = work / "couverture_teaser" / "teaser_couverture_16x9.png"
    if (work / "livrables" / "teaser_16x9.mp4").exists():
        t = work / "livrables" / "teaser_16x9.mp4"
    if t.exists():
        _copy(t, out / "5_teaser" / "teaser.mp4", done)
        if cov_h.exists():
            _copy(cov_h, out / "5_teaser" / "teaser_couverture.png", done)
        rows.append((OK if t.parent.name == "livrables" else WARN, "teaser",
                     "inclus au début de l'épisode ; ici à part, avec sa couverture en 1re image" if t.parent.name == "livrables"
                     else "inclus au début de l'épisode ; ici à part, PAS de couverture (`lab_couverture_teaser --horizontal`)"))
        # ses 3 textes, comme un short (Arthur, 19/11/2026) : écrits par `posts` dans teaser_clip.json
        tj = work / "teaser_clip.json"
        tc = json.loads(tj.read_text(encoding="utf-8")) if tj.exists() else {}
        tnames = (("linkedin_thomas_fr", "linkedin_thomas_FR"), ("linkedin_post", "linkedin_AIPARTNERS_EN"), ("social_post_fr", "instagram_tiktok_youtube_FR"))
        have_t = [(k, nm) for k, nm in tnames if (tc.get(k) or "").strip()]
        for k, nm in have_t:
            f = out / "5_teaser" / f"teaser_{nm}.txt"
            f.write_text(tc[k].strip() + "\n", encoding="utf-8")
            done.append(f)
        rows.append((OK if len(have_t) == 3 else MISSING, "textes du teaser (LinkedIn de Thomas FR, LinkedIn AI PARTNERS EN, Instagram / YouTube)",
                     "à jour" if len(have_t) == 3 else "pas encore rédigés (`posts --force`)"))

    # teaser VERTICAL (Arthur, 08/12/2026 : « un nouveau livrable à chaque fois : le teaser en vertical, avec une couverture en 1re image ») :
    # codes du teaser en 9:16 + outro des shorts + couverture ; mêmes textes que le teaser
    tv = work / "livrables" / "teaser_vertical_9x16.mp4"
    cov = work / "couverture_teaser" / "teaser_vertical_couverture.png"
    if tv.exists():
        _copy(tv, out / "5_teaser" / "teaser_vertical.mp4", done)
        if cov.exists():
            _copy(cov, out / "5_teaser" / "teaser_vertical_couverture.png", done)
        rows.append((OK if cov.exists() else WARN, "teaser vertical (9:16)",
                     "avec l'outro et sa couverture en 1re image" if cov.exists() else "PAS de couverture (`lab_couverture_teaser --final`)"))
    else:
        rows.append((MISSING, "teaser vertical (9:16)", "pas encore fait"))

    # ---- 6. dossier à partager à l'invité pour validation (Arthur, 02/12/2026 : « un 6e dossier avec tous les éléments à envoyer
    # à l'invité pour qu'ils checkent que tout est bon ; classe bien avec des noms de dossier compréhensibles pour l'invité »)
    rows.extend(_guest_folder(work, out, done, clips, title, stem))

    # ---- 7. article de blog GEO, toujours en français ET en anglais (Arthur, 08/12/2026 : « rajoute la création d'article dans le
    # workflow général ; il faut qu'à chaque fois ce soit un article en français et en anglais »)
    art = work / "article"
    langs = [l for l in ("FR", "EN") if (art / f"article_{l}.md").exists()]
    for f in [f"article_{l}.md" for l in langs] + ["paquet_publication.md"]:
        if (art / f).exists():
            _copy(art / f, out / "7_article_blog" / f, done)
    # couverture de chaque langue (Arthur, 09/12/2026 : `python -m clipper.article_cover`, WebP 1920 x 1080)
    covers = sorted((art / "couverture").glob("*-??.webp")) if (art / "couverture").exists() else []
    for f in covers:
        _copy(f, out / "7_article_blog" / f.name, done)
    if langs and len(covers) < 2:
        rows.append((WARN, "couverture de l'article (FR + EN)", "à faire : python -m clipper.article_cover --episode E<n>, puis Webflow"))
    if len(langs) == 2:
        rows.append((OK, "article de blog (FR + EN)", "article_FR.md, article_EN.md et paquet de publication"))
    elif langs:
        rows.append((WARN, "article de blog (FR + EN)", f"il manque la version {'EN' if langs == ['FR'] else 'FR'} : l'article se fait toujours dans les deux langues"))
    else:
        rows.append((MISSING, "article de blog (FR + EN)", "pas encore fait (méthode : MARQUES/<marque>/article.md)"))

    # ---- ménage : ce qui n'est plus un livrable actuel (copies seulement)
    keep = {p.resolve() for p in done}
    for f in sorted(out.rglob("*"), reverse=True):
        if f.is_file() and f.resolve() not in keep and f.name != "LISEZMOI.md":
            f.unlink()
        elif f.is_dir() and not any(f.iterdir()):
            f.rmdir()

    # ---- LISEZMOI
    icon = {OK: "✅", WARN: "⚠️", MISSING: "❌"}
    lines = [f"# {title.get('youtube') or stem} — livrables", "",
             f"Généré le {datetime.now():%d/%m/%Y à %H:%M} par `python -m clipper livraison`. Ce dossier ne contient que des",
             "copies des versions finales : on peut le copier tel quel sur le Drive. À relancer après chaque retouche.", "",
             "| | Livrable | État |", "|---|---|---|"]
    lines += [f"| {icon[s]} | {what} | {detail.replace('|', '¦')} |" for s, what, detail in rows]
    lines += ["", "## Où publier", "",
              "- `1_episode_youtube/` : la vidéo, la miniature et le titre + la description (avec les chapitres) sur YouTube.",
              "- `2_shorts/short_N/` : un dossier par short, avec la vidéo (outro comprise) et ses 3 textes : `linkedin_thomas_FR.txt` pour le",
              "  LinkedIn de Thomas (mentionner l'invité et son entreprise avec @ en publiant), `linkedin_AIPARTNERS_EN.txt` pour la page AI PARTNERS,",
              "  `instagram_tiktok_youtube_FR.txt` pour Instagram, TikTok et YouTube Shorts (à coller tels quels, sans tiret cadratin).",
              "- `3_carrousel_linkedin/` : le PDF en document LinkedIn, avec `post_linkedin.md` (le lien est dans le post).",
              "- `4_newsletter/` : le mail de Thomas (`email.html`, objet dans `objet.txt`) — à envoyer après la mise en ligne.",
              "- `5_teaser/` : le teaser seul (il est déjà au début de l'épisode) et ses 3 textes, comme pour un short.",
              "- `7_article_blog/` : l'article du site en français et en anglais (brouillon déjà dans Webflow) ; image, liens des shorts",
              "  et date à compléter dans Webflow avant de publier."]
    # jamais de tiret cadratin dans un texte écrit pour l'équipe (Arthur, 14/10/2026)
    text = re.sub("\\s*[\u2014\u2013]\\s*", ", ", "\n".join(lines) + "\n")
    (out / "LISEZMOI.md").write_text(text, encoding="utf-8")
    return out, rows
