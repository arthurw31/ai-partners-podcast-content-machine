"""Double contrôle des sous-titres : chaque mot entendu dans le montage doit être sous-titré.

Retour d'Arthur (08/10/2026, short 1 de E23) : « dans les sous-titres il oublie quelques mots des fois, faudrait une
sorte de boucle de double check ». Deux causes mesurées sur ce short :
- la transcription NORMALE « nettoie » la parole : « c'est », « en fait », « Et », « Donc »… dits mais pas écrits ;
- un mot à cheval sur une coupe (« euh » retiré juste dedans) n'était gardé que s'il tenait entier dans un morceau
  (« redéployer », « humaine » disparaissaient) — corrigé dans `compose` (mot gardé du côté où il est le plus entendu).

Boucle : l'audio du montage (assets/source.mp4, exactement ce qu'on entend) est écouté DEUX fois en verbatim, avec un
découpage différent (le 2e décalé de 0,7 s de silence) ; un mot n'est retenu que si les deux écoutes l'entendent
(Whisper invente parfois un mot sur une seule écoute). Puis alignement avec les sous-titres :
- mot entendu absent des sous-titres -> ajouté à l'instant où on l'entend ;
- passage où l'écoute entend plus de mots -> texte de l'écoute, orthographe des sous-titres gardée pour les mots
  communs (noms propres corrigés par `transcribe.apply_corrections`) ;
- mot sous-titré jamais entendu au tout début / à la toute fin -> retiré (« Et » de la phrase suivante, non entendu) ;
- au milieu, un mot sous-titré non entendu est gardé (l'écoute a pu le rater).
"""
from __future__ import annotations

import difflib
import re
import json
import subprocess
from pathlib import Path

import numpy as np

from .media import FFMPEG
from .transcribe import merge_fragments
from .verify import FILLERS, HALLU, PROMPT, _model, _norm


def _listen(audio: np.ndarray, pad: float, cfg=None) -> list[dict]:
    if pad:
        audio = np.concatenate([np.zeros(int(pad * 16000), np.float32), audio])
    segs, _ = _model(cfg).transcribe(audio, language="fr", word_timestamps=True, initial_prompt=PROMPT,
                                     vad_filter=False, condition_on_previous_text=False, beam_size=5)
    out = []
    for s in segs:
        for w in s.words or []:
            txt = w.word.strip()
            if txt and not HALLU.search(txt):
                out.append({"w": txt, "s": round(max(0.0, w.start - pad), 3), "e": round(max(0.0, w.end - pad), 3),
                            "p": float(w.probability)})
    words = merge_fragments(out)
    # nombres découpés par Whisper (« 3 » « 000 ») -> « 3000 », comme dans la transcription normale (sinon le double
    # contrôle ajoutait un « 3 » devant « 3000 » : « DE 3 3000 agents », teaser E23, 09/10/2026)
    merged: list[dict] = []
    for w in words:
        if merged and re.fullmatch(r"\d{3}[.,]?", w["w"]) and re.fullmatch(r"\d{1,3}", merged[-1]["w"]):
            merged[-1] = dict(merged[-1], w=merged[-1]["w"] + w["w"], e=w["e"])
            continue
        merged.append(dict(w))
    return [dict(w, n=_norm(w["w"])) for w in merged if _norm(w["w"]) and _norm(w["w"]) not in FILLERS]


def heard_words(media: Path, dur: float, cfg=None, cache: Path | None = None) -> list[dict]:
    """Mots entendus par les DEUX écoutes (temps relatifs au montage)."""
    key = f"{Path(media).stat().st_size}:{Path(media).stat().st_mtime_ns}:{dur:.3f}"
    if cache and cache.exists():
        c = json.loads(cache.read_text(encoding="utf-8"))
        if c.get("key") == key:
            return c["words"]
    raw = subprocess.run([FFMPEG, "-v", "error", "-i", str(media), "-t", f"{dur:.3f}", "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "f32le", "-"], capture_output=True).stdout
    audio = np.frombuffer(raw, np.float32)
    a, b = _listen(audio, 0.0, cfg), _listen(audio, 0.7, cfg)
    sm = difflib.SequenceMatcher(None, [w["n"] for w in a], [w["n"] for w in b], autojunk=False)
    both = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            both += a[i1:i2]
        elif op == "replace" and i2 - i1 == j2 - j1:   # même nombre de mots : on garde ceux qui se ressemblent
            both += [x for x, y in zip(a[i1:i2], b[j1:j2])
                     if difflib.SequenceMatcher(None, x["n"], y["n"]).ratio() >= 0.75]
    if cache:
        cache.write_text(json.dumps({"key": key, "words": both}, ensure_ascii=False), encoding="utf-8")
    return both


# petits mots que la transcription normale « nettoie » et que l'écoute peut ajouter ou remplacer sans changer le sens
SMALL = {"c'est", "cest", "c", "est", "en", "fait", "et", "donc", "alors", "bah", "ben", "bon", "ouais", "oui", "mais",
         "puis", "voila", "voilà", "quoi", "euh", "hein", "la", "là", "le", "les", "de", "du", "des", "un", "une", "a", "à",
         "que", "qui", "je", "tu", "on", "il", "elle", "y", "ça", "ca", "pas", "ne", "n", "l", "d", "j", "s", "t", "qu"}


def reconcile(caps: list[dict], heard: list[dict], bounds: list[float] | None = None,
              edge: float = 0.4) -> tuple[list[dict], list[str]]:
    """Sous-titres (mots {w, s, e}) corrigés d'après ce qui est entendu ; renvoie (mots, notes).
    Ordre = celui de l'écoute ; horaires = ceux de l'écoute (mesurés sur le montage lui-même, alors que la
    transcription normale est en avance de ~0,2 s) ; orthographe des sous-titres gardée pour les mots communs.
    `bounds` : débuts/fins des morceaux du montage — un mot sous-titré non entendu tout près d'un raccord (bout de la
    phrase suivante à peine audible) est retiré."""
    if not heard:
        return caps, ["écoute vide : sous-titres inchangés"]
    bounds = bounds or []
    ca = [_norm(w["w"]) for w in caps]
    he = [w["n"] for w in heard]
    t_first, t_last = heard[0]["s"], heard[-1]["e"]
    out, notes = [], []
    timed = lambda c, h: {"w": c["w"], "s": h["s"], "e": h["e"]}
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ca, he, autojunk=False).get_opcodes():
        if op == "equal" or (op == "replace" and i2 - i1 == j2 - j1):
            out += [timed(c, h) for c, h in zip(caps[i1:i2], heard[j1:j2])]
        elif op == "insert":
            add = [{"w": w["w"], "s": w["s"], "e": w["e"]} for w in heard[j1:j2]]
            out += add
            notes.append(f"+ « {' '.join(w['w'] for w in add)} » à {add[0]['s']:.2f} s")
        elif op == "delete":
            for w in caps[i1:i2]:
                if w["s"] < t_first - 0.05 or w["s"] > t_last - 0.05 or any(abs(w["s"] - x) <= edge for x in bounds):
                    notes.append(f"- « {w['w']} » à {w['s']:.2f} s (pas entendu)")
                else:
                    out.append(dict(w))
        else:                                                     # l'écoute entend plus (ou moins) de mots
            block = []
            for h in heard[j1:j2]:
                same = next((c for c in caps[i1:i2] if difflib.SequenceMatcher(None, _norm(c["w"]), h["n"]).ratio() >= 0.8), None)
                block.append({"w": same["w"] if same else h["w"], "s": h["s"], "e": h["e"]})
            # Un mot PORTEUR DE SENS de la transcription que l'écoute n'entend pas (ni rien qui lui ressemble) : c'est l'écoute
            # qui se trompe, pas la transcription (E24, 30/11/2026, teaser : « Une IA, absolument pas » devenu « Il n'y a
            # absolument pas » ; Arthur : « crée un système qui vérifie le sens »). La réécoute peut AJOUTER des petits mots
            # oubliés ou en retirer, jamais remplacer un mot de sens par un autre.
            lost = [c for c in caps[i1:i2] if _norm(c["w"]) not in SMALL and len(_norm(c["w"])) >= 2
                    and not any(h["n"] not in SMALL and difflib.SequenceMatcher(None, _norm(c["w"]), h["n"]).ratio() >= 0.7
                                for h in heard[j1:j2])]
            if lost and i2 > i1 and j2 > j1:
                a_, b_ = heard[j1]["s"], heard[j2 - 1]["e"]
                n_ = i2 - i1
                kept = [{"w": c["w"], "s": round(a_ + (b_ - a_) * k / n_, 3), "e": round(a_ + (b_ - a_) * (k + 1) / n_, 3)}
                        for k, c in enumerate(caps[i1:i2])]
                notes.append(f"= « {' '.join(c['w'] for c in caps[i1:i2])} » gardé (l'écoute entend « "
                             f"{' '.join(x['w'] for x in block)} », mot(s) de sens absent(s) : {' '.join(c['w'] for c in lost)})"
                             f" à {a_:.2f} s")
                out += kept
                continue
            notes.append(f"~ « {' '.join(c['w'] for c in caps[i1:i2])} » -> « {' '.join(x['w'] for x in block)} »"
                         f" à {block[0]['s']:.2f} s")
            out += block
    for k in range(1, len(out)):                                  # horaires croissants (mots gardés sans écoute)
        if out[k]["s"] < out[k - 1]["s"]:
            out[k]["s"] = out[k - 1]["s"]
        out[k]["e"] = max(out[k]["e"], out[k]["s"] + 0.05)
    return out, notes


def realign(caps: list[dict], media: Path, bounds: list[float], tol: float = 0.3) -> tuple[list[dict], list[str]]:
    """Horaires des mots recalés sur le son du montage par alignement CTC (`endpoint.align`), morceau par morceau.
    Depuis les coupes de phrase seulement (Arthur, 19/10/2026), un « euh » court reste dans la phrase : Whisper le rattache
    au mot SUIVANT, qui s'affichait trop tôt (short 1 E22 : « UN » à l'écran 1,5 s avant d'être dit, pendant
    « pousser, euh… un agent »). Un mot n'est déplacé que si l'écart dépasse `tol` (0,3 s : les petits écarts restent ceux de l'écoute) ; morceau ignoré si l'alignement
    ne retrouve pas tous ses mots."""
    try:
        from .endpoint import _ctc, _norm_text, align
        vocab = _ctc()[0].tokenizer.get_vocab()
    except Exception as e:  # noqa: BLE001 — modèle indisponible : horaires de l'écoute gardés
        return caps, [f"recalage CTC impossible ({e})"]
    out, notes = [dict(w) for w in caps], []
    edges = sorted(set([0.0, *bounds]))
    for b0, b1 in zip(edges, edges[1:]):
        idx = [k for k, w in enumerate(out) if b0 - 0.02 <= w["s"] < b1 - 0.02]
        if len(idx) < 2:
            continue
        ntok = [len(_norm_text(out[k]["w"], vocab).split()) for k in idx]
        al = align(media, b0, b1, " ".join(out[k]["w"] for k in idx))
        if len(al) != sum(ntok):
            continue
        pos = 0
        for k, n in zip(idx, ntok):
            if not n:
                continue
            s, e = al[pos]["s"], al[pos + n - 1]["e"]
            pos += n
            # jamais d'inversion de l'ordre des mots (20/10/2026, short 3 E22 : « VRAIE » recalé après « BONNE ») : le mot ne
            # bouge que s'il reste entre ses voisins
            prev_s = out[k - 1]["s"] if k > 0 else -1.0
            next_s = out[k + 1]["s"] if k + 1 < len(out) else 1e9
            if abs(s - out[k]["s"]) > tol and prev_s < s < next_s:
                notes.append(f"@ « {out[k]['w']} » {out[k]['s']:.2f} -> {s:.2f} s (son du montage)")
                out[k]["s"], out[k]["e"] = round(s, 3), round(max(e, s + 0.05), 3)
    return out, notes


def missing(caps: list[dict], heard: list[dict]) -> list[str]:
    """Contrôle final : mots entendus (deux écoutes) toujours absents des sous-titres."""
    ca = [_norm(w["w"]) for w in caps]
    he = [w["n"] for w in heard]
    miss = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ca, he, autojunk=False).get_opcodes():
        if op == "insert" or (op == "replace" and j2 - j1 > i2 - i1):
            # écoute contredite par un mot de sens gardé (règle de `reconcile`, 30/11/2026) : pas un mot oublié
            if op == "replace" and any(_norm(c["w"]) not in SMALL and len(_norm(c["w"])) >= 2 for c in caps[i1:i2]):
                continue
            miss.append(" ".join(w["w"] for w in heard[j1:j2]))
    return miss


KEYWORDS_PROMPT = """Tu choisis les MOTS-CLÉS mis en valeur dans les sous-titres d'un short vidéo (un mot-clé = écrit dans une
autre police, en couleur). Règles :
- environ un mot-clé tous les 6 à 10 mots, jamais deux à la suite ;
- uniquement des mots porteurs de sens : chiffres (« 3000 agents »), concepts forts, mots inattendus, la conclusion ;
  jamais un petit mot (le, de, et, que, c'est, en fait, donc…) ;
- copie les mots EXACTEMENT comme dans le texte (1 à 3 mots par mot-clé).
Rends UNIQUEMENT un JSON : {"keywords": ["…", "…"]}"""


def pick_keywords(text: str, cfg=None) -> list[str]:
    """Mots-clés d'un short qui n'en a pas (Arthur, 09/10/2026 : variante B — mot-clé en serif italique jaune)."""
    from .llm import ask_json
    model = ((cfg.get("selection") or {}).get("model") if cfg is not None else None) or "claude-sonnet-5"
    try:
        out = ask_json(KEYWORDS_PROMPT, text, model=model)
        kws = [str(k).strip() for k in out.get("keywords", []) if str(k).strip()]
    except Exception:  # noqa: BLE001
        return []
    low = text.lower()
    return [k for k in kws if k.lower() in low]


SENSE_PROMPT = """Tu relis les SOUS-TITRES d'une vidéo (extrait de podcast en français) avant publication. On te donne :
REFERENCE = la transcription soignée du même passage (fiable sur le sens, elle peut omettre des « euh », « en fait ») ;
SOUS-TITRES = le texte qui sera affiché.
Signale UNIQUEMENT les erreurs qui faussent le sens ou rendent une phrase absurde : mot remplacé par un autre (« Il n'y a »
au lieu de « Une IA »), négation inversée, chiffre ou nom propre différent, mot inventé, phrase incompréhensible.
Ne compte PAS comme erreur : ponctuation, majuscules, « euh » / « en fait » / « donc » ajoutés ou retirés, répétitions
de la parole orale, mots du tout début ou de la toute fin coupés par le montage.
Rends UNIQUEMENT un JSON : {"problems": [{"shown": "texte fautif des sous-titres", "should": "texte juste d'après la
reference", "why": "une phrase"}]} ; liste vide si tout a du sens."""


def sense_check(caps: list[dict], reference: list[dict], cfg=None, cache: Path | None = None) -> list[str]:
    """Contrôle du SENS des sous-titres (Arthur, 30/11/2026 : « crée un système qui vérifie le sens des trucs que tu écris
    pour pas que ça se reproduise ») : un modèle relit le texte affiché à côté de la transcription d'origine et signale ce
    qui fausse le sens. Mis en cache (texte identique = pas de nouvel appel). Renvoie des lignes « SENS : … »."""
    import hashlib
    shown = " ".join(w["w"] for w in caps).strip()
    ref = " ".join(w["w"] for w in reference).strip()
    if not shown:
        return []
    key = hashlib.sha1((shown + "||" + ref).encode("utf-8")).hexdigest()
    if cache and cache.exists():
        c = json.loads(cache.read_text(encoding="utf-8"))
        if c.get("key") == key:
            return c["lines"]
    try:
        from .llm import ask_json
        sel = (cfg.get("selection") if cfg is not None else None) or {}
        data = ask_json(SENSE_PROMPT, f"REFERENCE :\n{ref}\n\nSOUS-TITRES :\n{shown}", model="claude-sonnet-5",
                        backend=sel.get("llm_backend", "auto"), max_tokens=1500)
        lines = [f"SENS : « {x.get('shown', '')} » devrait être « {x.get('should', '')} » ({x.get('why', '')})"
                 for x in data.get("problems", []) if x.get("shown")]
    except Exception as e:  # noqa: BLE001 — sans relecteur, on le dit (ATTENTION dans qa), on ne bloque pas
        return [f"SENS-INDISPONIBLE : {e}"]
    if cache:
        cache.write_text(json.dumps({"key": key, "lines": lines}, ensure_ascii=False), encoding="utf-8")
    return lines
