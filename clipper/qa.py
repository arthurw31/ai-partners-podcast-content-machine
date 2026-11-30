"""Contrôle qualité (« double / triple check ») — rapport lisible avant de montrer une vidéo à Arthur.

Demande d'Arthur (08/10/2026) : « intègre vraiment le workflow en mode double triple check ». Chaque retour des
derniers jours est devenu un contrôle automatique, relancé à chaque étape :
- 1er contrôle (montage, `qa`) : ce qu'on entend à chaque raccord (aucun mot coupé), débuts et fins de passage (jamais
  pendant que la voix continue, une respiration à la fin), sous-titres (aucun mot entendu oublié), composition
  HyperFrames valide, durée, transitions ;
- 2e contrôle (aperçu MP4 / rendu, `qa --render`) : format, cadence, durée = composition, volume -16 LUFS, rendu à
  jour ; planche d'images (accroche, milieu, carte de fin) à REGARDER avant d'envoyer le lien ;
- 3e contrôle : Arthur sur l'aperçu MP4 (rien de final sans sa validation).
Épisode complet (`qa --episode`) : réécoute de chaque raccord DANS le MP4 final, volumes teaser / corps, images.

Statuts : OK / ATTENTION (à signaler à Arthur) / ÉCHEC (à corriger avant de montrer la vidéo).
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

import numpy as np

from .media import FFMPEG, probe

OK, WARN, FAIL = "OK", "ATTENTION", "ÉCHEC"


def loudness(media: Path, ss: float = 0.0, t: float | None = None) -> float | None:
    args = [FFMPEG, "-nostats", "-ss", f"{ss:.3f}"] + (["-t", f"{t:.3f}"] if t else []) + \
        ["-i", str(media), "-vn", "-af", "ebur128", "-f", "null", "-"]
    err = subprocess.run(args, capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    m = re.findall(r"I:\s+(-?[\d.]+) LUFS", err)
    return float(m[-1]) if m else None


def _voice_at(wav: Path, t: float) -> bool:
    """La voix est-elle en cours à l'instant t (énergie > 20 % du niveau de parole de la seconde et demie avant) ?"""
    from .tighten import _rms
    r = _rms(wav, max(0.0, t - 1.5), t + 0.04)
    if len(r) < 10:
        return False
    lvl = float(np.percentile(r, 90))
    return lvl > 0 and float(r[-3:].mean()) > 0.2 * lvl


def _tail_silence(wav: Path, t: float) -> float:
    """Durée de silence juste avant t (fin de voix -> coupe)."""
    from .tighten import _rms
    r = _rms(wav, max(0.0, t - 1.5), t)
    if len(r) < 10:
        return 0.0
    lvl = float(np.percentile(r, 90))
    k = len(r)
    while k > 0 and r[k - 1] < 0.2 * lvl:
        k -= 1
    return (len(r) - k) * 0.02


def _new_sound_before_cut(wav: Path, t: float, look: float = 0.35) -> bool:
    """Un NOUVEAU son démarre juste avant la coupe, après un vrai silence (≥ 0,08 s) : le début de la phrase suivante
    est entendu en fin d'extrait (short 1 E23 : « l'entreprise. ‖ É… »)."""
    from .tighten import _rms
    r = _rms(wav, max(0.0, t - 1.5), t)
    if len(r) < 20:
        return False
    lvl = float(np.percentile(r, 90))
    q = r < 0.2 * lvl
    tail = q[-int(look / 0.02):]
    # dans la fenêtre de fin : silence ≥ 4 trames puis son (pas encore de silence final)
    for k in range(len(tail) - 1):
        if tail[:k + 1][-4:].all() and len(tail[:k + 1]) >= 4 and (~tail[k + 1:]).sum() >= 2:
            return True
    return False


def contact_sheet(media: Path, times: list[float], out: Path, width: int = 270) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    frames = []
    for i, t in enumerate(times):
        f = out.with_name(f"{out.stem}_{i}.png")
        subprocess.run([FFMPEG, "-v", "error", "-y", "-ss", f"{max(0.0, t):.2f}", "-i", str(media), "-frames:v", "1",
                        "-vf", f"scale={width}:-1", str(f)], check=False)
        if f.exists():
            frames.append(f)
    if frames:
        ins = sum((["-i", str(f)] for f in frames), [])
        subprocess.run([FFMPEG, "-v", "error", "-y", *ins, "-filter_complex", f"hstack={len(frames)}" if len(frames) > 1
                        else "null", str(out)], check=False)
        for f in frames:
            f.unlink(missing_ok=True)
    return out


def listener_runs(clip: dict, proj: Path, media: Path, work: Path) -> list[dict]:
    """`strict.listener_shown` mis en cache (clé = coupes du clip + date du montage) : visage de celui qui écoute à l'image."""
    from .config import Brand
    from .ingest import host_reference
    from .strict import listener_shown
    ep = proj.parent.parent
    dw = ep / "work" / "diarized_words.json"
    if not dw.exists():
        return []
    key = json.dumps([[round(float(x["start"]), 3), round(float(x["end"]), 3)] for x in clip["segments"]]) + f"|{media.stat().st_mtime:.0f}"
    cache = work / f"qa_image_{clip['index']:02d}.json"
    c = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    # plan de l'écoutant VALIDÉ par Arthur (20/10/2026, short 5 E22 : « finis sur "ça te décuple" » malgré 1,4 s de Quentin à
    # l'image, plan du monteur qu'on ne peut pas retirer sans couper la chute) : `listener_ok` = [[début, fin]] en temps source
    ok = [(float(a) - 0.15, float(b) + 0.15) for a, b in (clip.get("listener_ok") or [])]
    keep = lambda rs: [r for r in rs if not any(a <= float(r["abs0"]) and float(r["abs1"]) <= b for a, b in ok)]
    if c.get("key") == key:
        return keep(c.get("all", c["runs"]))
    try:
        brand = Brand(ep.parents[1].name)
    except Exception:  # noqa: BLE001
        return []
    runs = listener_shown(media, clip["segments"], json.loads(dw.read_text(encoding="utf-8")), host_reference(brand),
                          fps=int(brand.cfg.fps))
    cache.write_text(json.dumps({"key": key, "all": runs, "runs": keep(runs)}, ensure_ascii=False), encoding="utf-8")
    return keep(runs)


def qa_short(clip: dict, proj: Path, wav: Path, cfg, fmt: str = "9x16", render: Path | None = None,
             work: Path | None = None) -> tuple[str, list[str]]:
    """Contrôle d'un short monté (et de son rendu / aperçu si `render`). Renvoie (statut global, lignes du rapport)."""
    from .config import FORMATS
    from .verify import audit, audit_flags, audit_joins
    rows: list[tuple[str, str]] = []
    segs = clip["segments"]
    work = work or proj
    # 1. ce qu'on entend, raccord par raccord
    # écoute mise en cache : le 2e contrôle (après l'aperçu) réutilise celle du 1er si les coupes n'ont pas changé
    key = json.dumps([[round(float(x["start"]), 3), round(float(x["end"]), 3)] for x in segs])
    cache = work / f"qa_audit_{clip['index']:02d}.json"
    c = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    if c.get("key") == key:
        heard = c["heard"]
    else:
        heard = audit(segs, wav, work / f"qa_audit_{clip['index']:02d}.wav", cfg)
        cache.write_text(json.dumps({"key": key, "heard": heard}, ensure_ascii=False), encoding="utf-8")
    bad = audit_joins(heard)
    # double écoute (13/10/2026) : chaque raccord signalé est réécouté SEUL (3 s de part et d'autre) ; la transcription du clip
    # entier varie avec le contexte (short 4 E23 : « cadre ‖ d'un » signalé dans le clip, propre seul). Seuls les raccords
    # signalés par les DEUX écoutes comptent (et sont annulés par la boucle de polish)
    conf = c.get("bad") if c.get("key") == key and "bad" in c else None
    if conf is None:
        conf = []
        for j in bad:
            if j + 1 < len(segs):
                loc = [dict(segs[j], start=max(float(segs[j]["start"]), float(segs[j]["end"]) - 3.0)),
                       dict(segs[j + 1], end=min(float(segs[j + 1]["end"]), float(segs[j + 1]["start"]) + 3.0))]
                if audit_joins(audit(loc, wav, work / "join_check.wav", cfg)):
                    conf.append(j)
        cache.write_text(json.dumps({"key": key, "heard": heard, "bad": conf}, ensure_ascii=False), encoding="utf-8")
    doubt = [j for j in bad if j not in conf]
    rows.append((FAIL if conf else OK, f"raccords à l'écoute : {len(segs) - 1} raccord(s)"
                 + (f", {len(conf)} au milieu d'un mot (confirmé par la réécoute seule)" if conf else ", aucun mot coupé")
                 + (f" ; {len(doubt)} douteux à la 1re écoute, propre(s) à la réécoute seule" if doubt else "")))
    euh = [f for f in audit_flags(heard) if "entendu" in f]
    if euh:
        rows.append((WARN, f"hésitations encore entendues : {len(euh)} ({', '.join(euh[:4])})"))
    # 2. débuts et fins de passage (un « passage » = suite de segments enchaînés sans saut dans l'épisode)
    # fin de passage = le morceau qui porte la citation de fin (`end_text`) ; les morceaux internes (« euh » retirés)
    # ne sont pas des fins de phrase
    ends = [k for k, sg in enumerate(segs) if sg.get("end_text")] or [len(segs) - 1]
    if len(segs) - 1 not in ends:
        ends.append(len(segs) - 1)
    cut_in_voice = [f"{float(segs[k]['end']):.2f}" for k in ends if _voice_at(wav, float(segs[k]["end"]))]
    rows.append((FAIL if cut_in_voice else OK, "fins de passage : " + (f"coupe pendant la voix à {', '.join(cut_in_voice)}"
                                                                        if cut_in_voice else "jamais pendant la voix")))
    nxt = [f"{float(segs[k]['end']):.2f}" for k in ends if _new_sound_before_cut(wav, float(segs[k]["end"]))]
    rows.append((FAIL if nxt else OK, "début de la phrase suivante : " + (f"entendu en fin d'extrait à {', '.join(nxt)}"
                                                                          if nxt else "jamais entendu")))
    long_tail = [f"{float(segs[k]['end']):.2f} ({_tail_silence(wav, float(segs[k]['end'])):.1f} s)" for k in ends
                 if _tail_silence(wav, float(segs[k]["end"])) > 0.6]
    if long_tail:
        rows.append((WARN, f"blanc trop long en fin d'extrait à {', '.join(long_tail)}"))
    tight = [f"{float(segs[k]['end']):.2f}" for k in ends if _tail_silence(wav, float(segs[k]["end"])) < 0.1
             and not _voice_at(wav, float(segs[k]["end"]))]
    last = f"{float(segs[-1]['end']):.2f}"
    try:   # c'est Smart Turn qui tranche : un son juste après peut être l'AUTRE personne (« Ouais »), pas l'orateur qui continue
        from .endpoint import turn_complete
        if last in tight and turn_complete(wav, float(segs[-1]["end"])) >= 0.5:
            rows.append((WARN, f"fin du short à {last} : un autre son suit de près, mais la pensée est finie (Smart Turn)"))
            tight = [t for t in tight if t != last]
    except Exception:  # noqa: BLE001
        pass
    if last in tight:   # fin du short : l'orateur enchaîne sans pause = sa pensée n'est pas finie (Arthur, 11/10/2026 :
        # « tu l'as coupé un peu trop tôt, le mec était en train de parler » — short 1 E23, « …l'entreprise. ‖ Et puis… »)
        rows.append((FAIL, f"fin du short à {last} : l'orateur continue sans pause (< 0,1 s) — prolonger jusqu'à la vraie fin "
                           f"de la pensée (pause ou changement d'orateur) ou finir sur une phrase précédente"))
        tight = [t for t in tight if t != last]
    if tight:
        rows.append((WARN, f"fin serrée (< 0,1 s de respiration, la phrase suivante démarre tout de suite) à {', '.join(tight)}"))
    # 2 bis. contrôle intransigeant des bords de phrase (seuils durs, `strict.py`, 12/10/2026)
    from .strict import caption_problems, edge_problems
    ep_ = edge_problems(segs, wav)
    rows.append((FAIL if ep_ else OK, "bords de phrase (contrôle strict) : " + (
        "; ".join(f"{p['kind']} à {p['t']:.2f} coupée dans la voix ({int(p['ratio'] * 100)} % du niveau)" for p in ep_)
        + " -> `polish` corrige seul (fix_edges)" if ep_ else "toutes les fins retombées dans le silence, tous les débuts partent d'un silence")))
    # 2 bis bis. rythme des raccords internes et fin du short (Arthur, 14/10/2026, short 2 E22 : « les phrases ont tendance à
    # être coupées trop tôt et il y a un bruit de bouche à la fin »)
    from .strict import join_flow_problems, tail_noise
    jf = join_flow_problems(segs, wav)
    hard = [p for p in jf if not p.get("extend") or p.get("hard")]
    soft = [p for p in jf if p.get("extend") and not p.get("hard")]   # longue hésitation retirée, collée au mot (aucun creux) : la coupe reste
    rows.append((FAIL if hard else OK, "raccords internes (rythme) : " + ("; ".join(p["why"] for p in hard[:5]) + " -> `polish` recolle"
                                                                           if hard else "aucune coupe inutile, aucune fin de mot tranchée")))
    if soft:
        rows.append((WARN, "raccords à écouter (hésitation collée au mot retirée, aucun creux pour couper) : "
                     + "; ".join(f"{p['t']:.2f}" for p in soft[:5])))
    # juste milieu du montage (Arthur, 19/10/2026) : une coupe toutes les 6 s au moins en moyenne, sinon « trop saccadé »
    from .strict import cut_rhythm
    tight_, txt_ = cut_rhythm(segs)
    rows.append((WARN if tight_ else OK, "rythme des coupes : " + txt_ + (
        " -> trop saccadé : recoller les coupes faites DANS une phrase" if tight_ else " (juste milieu)")))
    # mots retirés au milieu d'une phrase par une petite coupe (19/10/2026, short 2 E22 : « c'est la » perdu à une reprise)
    try:
        from .strict import words_cut_in_phrase
        dw_ = proj.parent.parent / "work" / "diarized_words.json"
        if dw_.exists():
            wc = words_cut_in_phrase(segs, json.loads(dw_.read_text(encoding="utf-8")), wav)
            rows.append((WARN if wc else OK, "mots dans les phrases : " + ("; ".join(wc[:4]) + " -> à écouter, reprendre au début du mot"
                                                                          if wc else "aucun mot retiré au milieu d'une phrase")))
    except Exception as e:  # noqa: BLE001 — alignement CTC indisponible
        rows.append((WARN, f"mots dans les phrases : contrôle impossible ({e})"))
    tn = tail_noise(wav, float(segs[-1]["end"]))
    rows.append((FAIL if tn else OK, "fin du short : " + (f"bruit de bouche à {tn['noise']:.2f}, après la dernière voix ({tn['voice_end']:.2f})"
                                                          if tn else "rien après la dernière voix (ni claquement ni souffle)")))
    # 2 ter. la pensée est-elle FINIE ? (Smart Turn v3, intonation ; 12/10/2026) — fin du short : ÉCHEC sous 0,5 ;
    # fins internes : ATTENTION (le vote est moins sûr au milieu d'une réponse)
    try:
        from .endpoint import turn_complete
        from .strict import passage_edges
        ends_, _st = passage_edges(segs)
        low = []
        for k in ends_:
            p_ = turn_complete(wav, float(segs[k]["end"]))
            if p_ < 0.5:
                low.append((k, p_))
        last_low = [x for x in low if x[0] == len(segs) - 1]
        rows.append((FAIL if last_low else (WARN if low else OK), "pensée finie (Smart Turn) : " + (
            "; ".join(f"{'FIN DU SHORT' if k == len(segs) - 1 else 'fin interne'} à {float(segs[k]['end']):.2f} : "
                      f"l'orateur continue (probabilité de fin {p_:.2f})" for k, p_ in low) if low
            else "chaque fin de passage sonne comme une fin de pensée")))
    except Exception as e:  # noqa: BLE001
        rows.append((WARN, f"Smart Turn indisponible : {e}"))
    # 3. sous-titres
    cc = proj / "captions_check.txt"
    if cc.exists():
        lines = [x for x in cc.read_text(encoding="utf-8").splitlines() if x.strip()]
        left = [x for x in lines if x.startswith("RESTE")]
        sense = [x for x in lines if x.startswith("SENS :")]
        if any(x.startswith("SENS-INDISPONIBLE") for x in lines):
            rows.append((WARN, "sens des sous-titres : relecteur indisponible (relire le texte affiché)"))
        else:
            rows.append((FAIL if sense else OK, "sens des sous-titres : " + ("; ".join(x[7:] for x in sense) if sense
                         else "chaque phrase affichée dit la même chose que l'épisode")))
        lines = [x for x in lines if not x.startswith("SENS")]
        rows.append((FAIL if left else OK, f"sous-titres : {len(lines) - len(left)} correction(s) d'après l'écoute"
                     + (f", {len(left)} mot(s) entendu(s) non sous-titré(s) : {'; '.join(x[8:] for x in left)}" if left
                        else ", aucun mot entendu oublié")))
    else:
        rows.append((WARN, "sous-titres : double contrôle pas encore fait (relancer build)"))
    # 4. composition
    meta = json.loads((proj / "clip.json").read_text(encoding="utf-8"))
    html = proj / fmt / "index.html"
    src_av = proj / "assets" / "source.mp4"
    if src_av.exists() and meta.get("source"):   # synchro du FICHIER monté (pas du plan) : son à sa place, morceau par morceau
        from .multicam import load_spec
        from .strict import sync_problems
        spec = load_spec(Path(meta["source"]))
        a_src, dly = (Path(spec["audio"]), float(spec.get("audio_delay", 0.0))) if spec and spec.get("audio") else (Path(meta["source"]), 0.0)
        sp = sync_problems(src_av, segs, a_src, dly, int(cfg.fps))
        rows.append((FAIL if sp else OK, "son du montage : " + ("; ".join(sp[:6]) + " (rebuild : build --only N --force)" if sp
                                                            else "chaque morceau exactement à sa place (± 15 ms)")))
        if not spec:   # épisode DÉJÀ MONTÉ : l'image vient du monteur -> qui est à l'image ? (Arthur, 14/10/2026, short 1 E22)
            lr = listener_runs(clip, proj, src_av, work)
            if not lr:
                rows.append((OK, "image : on voit toujours celui qui parle (jamais l'autre qui écoute ou réagit seul à l'écran)"))
            for r_ in lr:
                rows.append((FAIL, f"image : on voit {'Thomas' if r_['shown'] == 'host' else 'l invité'} pendant que "
                                   f"{'l invité' if r_['shown'] == 'host' else 'Thomas'} parle ({r_['t0']:.1f}–{r_['t1']:.1f} s du short, "
                                   f"{r_['abs0']:.2f}–{r_['abs1']:.2f} dans l'épisode) : retirer (couper sur des silences voisins)"))
    if html.exists():
        from .compose import cfg_for_format
        ccap = cfg_for_format(cfg, fmt).captions
        cp = caption_problems(html.read_text(encoding="utf-8"), max_lines=int(ccap.get("max_lines", 3)),
                              max_words=int(ccap.get("max_words_per_group", 11)) + 1)
        rows.append((FAIL if cp else OK, "sous-titres à l'écran : " + ("; ".join(cp[:6]) if cp else
                                                                   "jamais deux blocs ensemble, chaque mot dans son bloc")))
    from .render import lint
    try:
        _ok, findings = lint(proj / fmt)
        n_err = sum(1 for f in findings if f.get("severity") == "error")
    except Exception as e:  # noqa: BLE001
        n_err = -1
        rows.append((WARN, f"lint impossible : {e}"))
    if n_err >= 0:
        rows.append((FAIL if n_err else OK, f"composition HyperFrames : {n_err} erreur(s)"))
    d = float(meta.get("D_speech", clip.get("duration", 0)))
    sel = cfg.get("selection") or {}
    lo, hi = float(sel.get("min_duration", 20)), float(sel.get("max_duration", 45)) + 12
    m_root = re.search(r'id="root"[^>]*data-duration="([\d.]+)"', html.read_text(encoding="utf-8")) if html.exists() else None
    d_fmt = float(m_root.group(1)) if m_root else float(meta.get("D_total", d))   # durée de la composition de CE format
    rows.append((OK if lo - 5 <= d <= hi else WARN, f"durée : {d:.1f} s de parole + {max(0.0, d_fmt - d):.1f} s de fin"))
    n_leak = html.read_text(encoding="utf-8").count('id="leak-') if html.exists() else 0
    rows.append((OK, f"transitions lumineuses : {n_leak} (seulement aux changements de plan, sur {len(meta.get('junctions', []))} raccord(s))"))
    # 5. rendu / aperçu
    if render and render.exists():
        info = probe(render)
        W, H = FORMATS[fmt]
        stale = html.exists() and render.stat().st_mtime < html.stat().st_mtime
        rows.append((FAIL if stale else OK, f"rendu {render.name} : " + ("PLUS ANCIEN que la composition (à refaire)" if stale
                                                                         else "à jour")))
        good_size = (info["width"], info["height"]) == (W, H)
        rows.append((OK if good_size else FAIL, f"format : {info['width']}×{info['height']} (attendu {W}×{H}), {info['fps']:.0f} i/s"))
        m = re.search(r'id="root"[^>]*data-duration="([\d.]+)"', html.read_text(encoding="utf-8")) if html.exists() else None
        comp = float(m.group(1)) if m else float(meta.get("D_total", info["duration"]))   # durée de CE format
        dt = abs(float(info["duration"]) - comp)
        rows.append((OK if dt <= 0.2 else WARN, f"durée du rendu : {info['duration']:.2f} s (composition {comp:.2f} s)"))
        blk = black_runs(render)   # 11/10/2026 : 7 s de noir avant l'outro (carte de fin désactivée mais durée gardée)
        rows.append((FAIL if blk else OK, "écran noir : " + (", ".join(f"{a:.1f}–{b:.1f} s" for a, b in blk) if blk else "aucun")))
        lu = loudness(render, 0, d)
        if lu is not None:
            rows.append((OK if abs(lu + 16) <= 1.5 else WARN, f"volume : {lu:.1f} LUFS (cible -16)"))
        sheet = contact_sheet(render, [min(3.0, d / 4), d * 0.4, d * 0.75, d + 2.0],
                              work / f"qa_images_{clip['index']:02d}.png")
        rows.append((OK, f"planche d'images à regarder : {sheet}"))
        try:   # film des moments à risque : chaque raccord ± 1,5 s + la fin, pour une validation humaine en ~20 s
            from .strict import moments_reel
            from .config import BRANDS_DIR
            font = BRANDS_DIR / "ai-corner" / "assets" / "fonts" / "Metropolis-Bold.ttf"
            reel = moments_reel(render, [float(j) for j in meta.get("junctions", [])], d,
                                work / f"moments_{clip['index']:02d}{'_apercu' if 'apercu' in render.name else ''}.mp4",
                                font=font if font.exists() else None)
            if reel:
                rows.append((OK, f"moments à risque (raccords + fin, à regarder en premier) : {reel}"))
        except Exception as e:  # noqa: BLE001
            rows.append((WARN, f"film des moments à risque impossible : {e}"))
    status = FAIL if any(s == FAIL for s, _ in rows) else WARN if any(s == WARN for s, _ in rows) else OK
    return status, [f"- [{s}] {t}" for s, t in rows] + ["", f"Ce qu'on entend (‖ = raccord) : {heard}"]


def black_runs(media: Path, min_len: float = 0.3) -> list[tuple[float, float]]:
    """Passages noirs (≥ `min_len` s) d'une vidéo : [(début, fin)]."""
    r = subprocess.run([FFMPEG, "-v", "info", "-i", str(media), "-vf", f"blackdetect=d={min_len}:pix_th=0.1", "-an",
                        "-f", "null", "-"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]


def _hms(t: float) -> str:
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:04.1f}" if t >= 3600 else f"{int(t // 60)}:{t % 60:04.1f}"


def speaker_visible(shots: list[dict], words: list[dict], at=lambda t: t) -> list[tuple[str, str]]:
    """On voit toujours celui qui parle (Arthur, 09/10/2026) : aucun passage > 0,4 s où l'on entend l'autre pendant un
    gros plan (d'après les tours de parole du montage). `at` convertit un temps des rushs en temps de l'épisode."""
    from .episode import speaker_runs
    bad = [(s, a, b) for s in shots for a, b in speaker_runs(s, words)]
    if not bad:
        return [(OK, f"on voit toujours celui qui parle ({len(shots)} plans)")]
    lst = "; ".join(f"{_hms(at(a))} ({b - a:.1f} s, gros plan {s['cam']})" for s, a, b in bad[:12])
    return [(FAIL, f"orateur hors champ : {len(bad)} passage(s), {sum(b - a for _, a, b in bad):.0f} s — {lst}"
                   f"{' …' if len(bad) > 12 else ''}\n    -> refaire `episode-plan` (enforce_speaker)")]


def voice_matches_shot(shots: list[dict], words: list[dict], wav: Path, at=lambda t: t, win: float = 1.5,
                       hop: float = 0.75, min_run: int = 3, margin: float = 0.05) -> list[tuple[str, str]]:
    """Contrôle INDÉPENDANT des tours de parole : l'empreinte vocale entendue dans chaque gros plan est comparée aux
    deux voix (moyennes des mots les plus sûrs de la diarisation). ≥ `min_run` fenêtres de suite (~2,5 s) plus proches
    de l'autre voix = la diarisation s'est trompée -> ATTENTION avec l'instant, à regarder."""
    from .diarize import embed_windows, load_audio
    audio = load_audio(wav)
    dur = len(audio) / 16000
    cover = np.zeros(int(dur * 100) + 2, bool)
    for w in words:
        cover[int(w["s"] * 100):int(w["e"] * 100) + 1] = True
    spans, owner = [], []
    for k, s in enumerate(shots):
        if s["cam"] not in ("host", "guest"):
            continue
        for t in np.arange(s["start"], s["end"] - win, hop):
            if cover[int(t * 100):int((t + win) * 100)].mean() >= 0.6:
                spans.append((float(t), float(t) + win))
                owner.append(k)
    sure = {"host": [], "guest": []}
    for w in words:
        if w.get("spk") in sure and float(w.get("spk_conf", 0)) >= 0.3 and w["e"] - w["s"] >= 0.25:
            sure[w["spk"]].append((w["s"], w["e"]))
    if not spans or not all(sure.values()):
        return [(WARN, "voix / plan : pas assez de données pour le contrôle à l'oreille")]
    rng = np.random.default_rng(0)
    cent = {}
    for spk, ws in sure.items():
        pick = [ws[i] for i in rng.choice(len(ws), min(400, len(ws)), replace=False)]
        e = embed_windows(audio, [((a + b) / 2 - win / 2, (a + b) / 2 + win / 2) for a, b in pick])
        c = np.nan_to_num(e).mean(0)
        cent[spk] = c / (np.linalg.norm(c) + 1e-9)
    emb = np.nan_to_num(embed_windows(audio, spans))
    flags, run = [], []
    for (a, b), k, e in zip(spans, owner, emb):
        shown = shots[k]["cam"]
        other = "guest" if shown == "host" else "host"
        wrong = float(e @ cent[other]) - float(e @ cent[shown]) > margin
        if wrong and run and run[-1][1] == k and a - run[-1][0][1] < hop + 0.01 + win:
            run[-1] = ((run[-1][0][0], b), k, run[-1][2] + 1)
        elif wrong:
            run.append(((a, b), k, 1))
    flags = [(r, k) for r, k, n in run if n >= min_run]
    if not flags:
        return [(OK, f"voix entendue = personne montrée sur les {len(set(owner))} gros plans (contrôle par empreinte vocale)")]
    lst = "; ".join(f"{_hms(at(a))}–{_hms(at(b))} (on voit {shots[k]['cam']})" for (a, b), k in flags[:12])
    return [(WARN, f"voix / plan à vérifier (l'empreinte vocale entend l'autre personne) : {len(flags)} passage(s) — {lst}")]


def qa_episode(ep: Path, mp4: Path, wav_cfg=None, end_len: float = 8.0, src_wav: Path | None = None) -> tuple[str, list[str]]:
    """Épisode complet : réécoute de chaque raccord dans le MP4 final, volumes teaser / corps, on voit celui qui parle
    (tours de parole + empreinte vocale indépendante, si `src_wav`), images."""
    from .episode import _refine_boundaries, out_time
    from .verify import FILLERS, _norm, verbatim
    rows: list[tuple[str, str]] = []
    edl = json.loads((ep / "work" / "edl.json").read_text(encoding="utf-8"))
    teaser_v = ep / "work" / "episode" / ("teaser_v_apercu.mp4" if "apercu" in mp4.name else "teaser_v.mp4")
    T = float(probe(teaser_v)["duration"]) if teaser_v.exists() else 0.0
    wf = ep / "work" / "diarized_words.json"
    if wf.exists():
        dw = json.loads(wf.read_text(encoding="utf-8"))
        _refine_boundaries(dw)   # comme episode-plan
        at = lambda t: T + (out_time(edl["shots"], t) or 0.0)
        rows += speaker_visible(edl["shots"], dw, at)
        if src_wav is not None and Path(src_wav).exists():
            rows += voice_matches_shot(edl["shots"], dw, Path(src_wav), at)
    total = float(probe(mp4)["duration"])
    wav = ep / "work" / "qa_episode.wav"
    subprocess.run([FFMPEG, "-y", "-v", "error", "-i", str(mp4), "-vn", "-ac", "1", "-ar", "16000", str(wav)], check=True)
    R = edl["ranges"]
    pts = [("teaser -> épisode", T)] if T else []
    for i in range(1, len(R)):
        t = out_time(edl["shots"], R[i][0] + 0.05)
        if t is not None:
            pts.append((f"raccord {i}", T + t - 0.05))
    pts.append(("fin de l'épisode", total - end_len))
    for name, t in pts:
        ws = verbatim(wav, max(0.0, t - 8), min(total, t + 6), wav_cfg)
        near = [w["w"] for w in ws if abs(float(w["s"]) - t) < 1.0 and _norm(w["w"]) in FILLERS]
        txt = " ".join(("‖ " if k and float(ws[k - 1]["s"]) < t <= float(w["s"]) else "") + w["w"] for k, w in enumerate(ws))
        rows.append((WARN if near else OK, f"{name} ({int(t // 60)}:{t % 60:04.1f}) : {'« euh » au raccord' if near else 'propre'}"
                     f"\n    on entend : {txt}"))
        if name == "fin de l'épisode" and _voice_at(wav, t):
            rows.append((FAIL, "fin de l'épisode : coupe pendant la voix"))
    if T:
        lt, lb = loudness(mp4, 0, T), loudness(mp4, T, min(600.0, total - T - end_len))
        if lt is not None and lb is not None:
            rows.append((OK if abs(lt - lb) <= 1.5 else WARN, f"volumes : teaser {lt:.1f} LUFS, épisode {lb:.1f} LUFS"))
    sheet = contact_sheet(mp4, [5, T + 2, T + 600, total - end_len - 3, total - 2], ep / "work" / "qa_episode_images.png")
    rows.append((OK, f"planche d'images à regarder (logo en haut à droite, carte de fin) : {sheet}"))
    status = FAIL if any(s == FAIL for s, _ in rows) else WARN if any(s == WARN for s, _ in rows) else OK
    return status, [f"- [{s}] {t}" for s, t in rows]
