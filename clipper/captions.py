"""Sous-titres : regroupe les mots en blocs de 1-2 lignes, surligne les mots-clés,
prépare le timing typewriter (caractère par caractère) pour le template.

Sortie (par clip) : liste de groupes
{"id": 3, "start": 4.12, "end": 6.40,
 "lines": [ [ {"text": "JE SUIS LE", "chars": [{"c": "J", "t": 4.12}, …], "hl": false}, … ], […] ]}
Les temps sont relatifs au début du clip.
"""
from __future__ import annotations

import re
import unicodedata

from .config import Cfg


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]", "", s)


def _is_highlight(word: str, keywords: set[str]) -> bool:
    n = _norm(word)
    if not n or len(n) < 2:
        return False
    if n in keywords:
        return True
    # tolérance aux flexions : "galère" ~ "galères"
    # (1 lettre d'écart au plus : « process » ne colore plus « processus », relecture du short 1 E22, 15/10/2026)
    return any(len(k) >= 5 and (n.startswith(k) or k.startswith(n)) and abs(len(n) - len(k)) <= 1 for k in keywords)


def _fill_lines(words: list[dict], max_chars: int, max_lines: int) -> list[list[dict]]:
    """Remplissage ligne par ligne (≥ 3 lignes, sous-titres qui se construisent mot à mot) : on passe à la
    ligne quand la suivante déborderait, ou après une ponctuation si la ligne est déjà aux 2/3 pleine."""
    lines: list[list[dict]] = [[]]
    for w in words:
        cur = lines[-1]
        cur_len = sum(len(x["w"]) for x in cur) + max(0, len(cur) - 1)
        punct = bool(cur) and cur[-1]["w"][-1:] in ",;:.?!" and cur_len >= max_chars * 0.66
        if cur and (cur_len + 1 + len(w["w"]) > max_chars or punct) and len(lines) < max_lines:
            lines.append([w])
        else:
            cur.append(w)
    return [ln for ln in lines if ln]


def _split_lines(words: list[dict], max_chars: int, max_lines: int) -> list[list[dict]]:
    """Coupe une liste de mots en ≤ max_lines lignes équilibrées."""
    text_len = sum(len(w["w"]) for w in words) + len(words) - 1
    if text_len <= max_chars or max_lines == 1 or len(words) == 1:
        return [words]
    if max_lines >= 3:
        return _fill_lines(words, max_chars, max_lines)
    # cherche le point de coupe qui équilibre le mieux les 2 lignes
    best, best_score = 1, 1e9
    for i in range(1, len(words)):
        l1 = sum(len(w["w"]) for w in words[:i]) + i - 1
        l2 = sum(len(w["w"]) for w in words[i:]) + len(words) - i - 1
        score = abs(l1 - l2) + (0 if words[i - 1]["w"][-1:] in ",;:.?!" else 1.5)
        if l1 <= max_chars * 1.15 and l2 <= max_chars * 1.15 and score < best_score:
            best, best_score = i, score
    return [words[:best], words[best:]]


def _speaker_at(turns: list[dict] | None, t: float) -> str | None:
    if not turns:
        return None
    cur = None
    for tr in turns:
        if float(tr["at"]) <= t + 0.05:
            cur = tr.get("speaker")
        else:
            break
    return cur


def group_words(words: list[dict], clip_start: float, clip_end: float, cfg: Cfg, keywords: list[str],
                turns_rel: list[dict] | None = None, breaks: list[float] | None = None) -> list[dict]:
    """`words` : mots avec temps relatifs au clip (s/e) OU absolus (clip_start/clip_end servent alors à recaler).
    `turns_rel` : tours de parole en temps relatifs ([{"at", "speaker"}]) pour les tirets de dialogue."""
    cap = cfg.captions
    # mots-clés : une expression (« 3000 agents », « 50 outils IA ») est découpée en mots ; les petits mots de liaison
    # ne sont jamais colorés (sinon chaque « la » / « de » de l'extrait passerait en couleur)
    small = {"le", "la", "les", "de", "des", "du", "un", "une", "et", "en", "a", "au", "aux", "pas", "plus", "que",
             "qui", "ce", "se", "sa", "son", "ses", "on", "il", "elle", "l", "d", "c", "est", "dans", "pour", "par"}
    kw = set()
    phrases = []   # expressions de plusieurs mots (« muscle de change ») : jamais coupées entre deux blocs
    if cap.get("highlight_keywords", True):
        for k in keywords:
            toks = [_norm(t) for t in re.split(r"[\s'’]+", k) if _norm(t)]
            kw |= {t for t in toks if t not in small and (len(t) >= 3 or t.isdigit())}
            if len(toks) > 1:
                phrases.append(toks)
    max_chars = int(cap.max_chars_per_line)
    max_lines = int(cap.max_lines)
    max_words = int(cap.max_words_per_group)
    budget = max_chars * max_lines
    pause_break = float(cap.pause_break)
    D = clip_end - clip_start

    # mots du clip, temps relatifs
    ws = []
    for w in words:
        if w["e"] <= clip_start or w["s"] >= clip_end:
            continue
        s = max(0.0, w["s"] - clip_start)
        e = min(D, w["e"] - clip_start)
        if e <= s:
            e = s + 0.08
        ws.append({"w": w["w"], "s": round(s, 3), "e": round(e, 3)})

    for w in ws:
        w["spk"] = _speaker_at(turns_rel, w["s"])

    groups: list[list[dict]] = []
    cur: list[dict] = []
    cur_len = 0
    for w in ws:
        gap = (w["s"] - cur[-1]["e"]) if cur else 0.0
        ends_sentence = bool(cur) and cur[-1]["w"][-1:] in ".?!…"
        too_long = cur_len + len(w["w"]) + 1 > budget or len(cur) >= max_words
        if not too_long and cur and max_lines >= 3:
            too_long = len(_fill_lines(cur + [w], max_chars, max_lines + 1)) > max_lines
        speaker_change = bool(cur) and w["spk"] != cur[-1]["spk"]
        # jonction de segments (passage pris ailleurs dans l'épisode) : toujours un nouveau bloc
        # (tolérance des deux côtés : un raccord posé à 0,002 s du début d'un mot coupait AUSSI avant le mot suivant -> bloc
        # d'un seul mot « ET » affiché 0,14 s, short 1 E22, 15/10/2026)
        crosses = bool(cur) and any(cur[-1]["s"] + 0.02 < bk <= w["s"] + 0.02 for bk in (breaks or []))
        if cur and (too_long or gap > pause_break or ends_sentence or speaker_change or crosses):
            groups.append(cur)
            cur, cur_len = [], 0
        cur.append(w)
        cur_len += len(w["w"]) + 1
    if cur:
        groups.append(cur)

    # lisibilité (relecture critique du short 1 E22, 15/10/2026) : un bloc « TU » affiché 0,06 s (coupé par un raccord) était
    # invisible ; « …SI T'AS PAS DE muscle » puis « DE change T'ES MORT » : le mot fort n'était à l'écran que 0,2 s avant le
    # changement de bloc. Règles : (1) un bloc affiché moins de 0,35 s rejoint le suivant ; (2) le dernier mot d'un bloc qui ne
    # resterait pas 0,35 s à l'écran passe au début du bloc suivant (sauf fin de phrase).
    MIN_SHOW = 0.35

    def _fits(ws_: list[dict]) -> bool:   # jamais plus que ce qu'un bloc peut afficher (sinon la fin n'apparaît jamais :
        # bloc de 20 mots « …ELLES SOIENT CRITIQUES POUR TE FAIRE DU feedback » jamais vu, 15/10/2026)
        return (len(ws_) <= max_words and sum(len(x["w"]) + 1 for x in ws_) <= budget
                and (max_lines < 3 or len(_fill_lines(ws_, max_chars, max_lines + 1)) <= max_lines))

    def _rebalance(ws_: list[dict], min_first: int = 1, max_first: int | None = None,
                   last_min: float = MIN_SHOW) -> list[list[dict]] | None:
        """Coupe `ws_` en deux blocs qui tiennent chacun, le 1er affiché ≥ MIN_SHOW et son dernier mot ≥ MIN_SHOW ;
        préfère une coupe après une ponctuation puis la plus équilibrée."""
        best, score = None, 1e9
        for i in range(max(1, min_first), min(len(ws_) - 1, max_first if max_first is not None else len(ws_) - 1) + 1):
            a_, b_ = ws_[:i], ws_[i:]
            if not (_fits(a_) and _fits(b_)) or b_[0]["s"] - a_[0]["s"] < MIN_SHOW or b_[0]["s"] - a_[-1]["s"] < last_min:
                continue
            sc = abs(len(a_) - len(b_)) - (3 if a_[-1]["w"][-1:] in ",;:.?!" else 0)
            if sc < score:
                best, score = [a_, b_], sc
        return best

    k, guard = 0, 0
    while k < len(groups) - 1 and guard < 8 * len(groups) + 20:
        guard += 1
        g, nxt = groups[k], groups[k + 1]
        if nxt[0]["s"] - g[0]["s"] < MIN_SHOW and g[-1]["w"][-1:] in ".?!…" and k > 0:
            # dernier mot d'une phrase resté seul juste avant un raccord ou une pause (« FONT. » 0,29 s, short 3 E23, 03/11/2026) :
            # il ne peut pas rejoindre le bloc d'après (autre passage), il rejoint celui d'avant, qui est la même phrase
            if _fits(groups[k - 1] + g):
                groups[k - 1] = groups[k - 1] + g
                del groups[k]
                continue
            bal = _rebalance(groups[k - 1] + g, last_min=0.2)
            if bal:
                groups[k - 1], groups[k] = bal
                k += 1
                continue
        if nxt[0]["s"] - g[0]["s"] < MIN_SHOW and g[-1]["w"][-1:] not in ".?!…":
            if _fits(g + nxt):
                groups[k + 1] = g + nxt
                del groups[k]
                continue
            if k > 0 and _fits(groups[k - 1] + g):
                groups[k - 1] = groups[k - 1] + g
                del groups[k]
                continue
            bal = _rebalance(g + nxt)
            if bal:                      # trop long pour un seul bloc : les deux blocs sont redécoupés
                groups[k], groups[k + 1] = bal
                k += 1
                continue
            # paroles rapides derrière (19/10/2026, short 5 E22 : « DE ROUTE » seul 0,3 s, puis « et que t'as des process »
            # dit en 0,5 s) : redécoupe avec le bloc PRÉCÉDENT, en tolérant un dernier mot affiché 0,2 s (mot à mot)
            bal = _rebalance(groups[k - 1] + g, last_min=0.2) if k > 0 else None
            # la redécoupe doit CHANGER quelque chose (E24 short 2 : elle redonnait la même coupe « …temps » / « DONC EN FAIT »)
            if bal and bal[1][0] is g[0]:
                bal = None
            if bal:
                groups[k - 1], groups[k] = bal
                k += 1
                continue
            bal = _rebalance(g + nxt, last_min=0.2)
            if bal:
                groups[k], groups[k + 1] = bal
                k += 1
                continue
        # (sauf si le bloc restant ne tiendrait plus 0,35 s : E24 short 2, 01/12/2026, « JE » passé au bloc suivant laissait
        # « DONC EN FAIT » seul 0,28 s, illisible)
        if len(g) >= 3 and nxt[0]["s"] - g[-1]["s"] < MIN_SHOW and g[-1]["w"][-1:] not in ".?!…,"                 and g[-1]["s"] - g[0]["s"] >= MIN_SHOW:
            if _fits([g[-1]] + nxt):
                groups[k + 1] = [g[-1]] + nxt
                groups[k] = g[:-1]
                continue
            bal = _rebalance([g[-1]] + nxt)   # le mot passe devant le bloc suivant, redécoupé en deux s'il déborde
            if bal:
                groups[k:k + 2] = [g[:-1]] + bal
                # le reste est revu (19/10/2026, short 5 E22 : à force de passer les mots un à un au bloc suivant, il restait
                # « DE ROUTE » seul 0,3 s, jamais recontrôlé)
                if len(g) - 1 >= 3:
                    k += 1
                continue
        # (3) une expression-clé à cheval sur deux blocs (« …PAS DE muscle » / « DE change T'ES MORT ») passe entière dans
        # le bloc suivant (relecture critique du short 1 E22, 15/10/2026)
        moved = False
        for ph in phrases:
            for cut in range(1, len(ph)):
                if len(g) > cut and [_norm(x["w"]) for x in g[-cut:]] == ph[:cut] and                         [_norm(x["w"]) for x in nxt[:len(ph) - cut]] == ph[cut:] and _fits(g[-cut:] + nxt):
                    groups[k + 1] = g[-cut:] + nxt
                    groups[k] = g[:-cut]
                    moved = True
                    break
            if moved:
                break
        k += 1

    # dialogue : une réplique très courte (« Ouais. ») rejoint la réplique suivante de l'autre locuteur
    dialogue_flags: list[bool] = [False] * len(groups)
    if cap.get("dialogue_dashes", False) and turns_rel:
        merged: list[list[dict]] = []
        flags: list[bool] = []
        i = 0
        while i < len(groups):
            g = groups[i]
            nxt = groups[i + 1] if i + 1 < len(groups) else None
            short = (g[-1]["e"] - g[0]["s"]) <= 1.6 and len(g) <= 3
            if nxt and short and nxt[0]["spk"] != g[-1]["spk"] and nxt[0]["s"] - g[-1]["e"] < 1.0 \
                    and sum(len(x["w"]) for x in nxt) + len(nxt) <= max_chars * 1.1:
                merged.append(g + nxt)
                flags.append(True)
                i += 2
                continue
            merged.append(g)
            flags.append(False)
            i += 1
        groups, dialogue_flags = merged, flags

    out = []
    min_step = float(cap.typewriter_min_char_step)
    # densité des mots-clés (règle validée : ~1 tous les 6–10 mots ; relecture du short 1 E22, 15/10/2026 : 4 italiques en
    # 6 s, « agent » juste après « agents ») : au moins 5 mots depuis le précédent, sauf suite de la MÊME expression ; un
    # même mot-clé n'est pas recoloré dans les 6 s
    hl_state = {"since": 99, "prev": None, "seen": {}}
    phrase_words = [set(ph) for ph in phrases]

    def _keep_hl(w: dict) -> bool:
        n = _norm(w["w"])
        same_phrase = hl_state["prev"] is not None and hl_state["since"] <= 2 and any(
            n in ws_ and hl_state["prev"] in ws_ for ws_ in phrase_words)
        root = n[:5]
        recent = w["s"] - hl_state["seen"].get(root, -99) < 6.0
        ok = same_phrase or (hl_state["since"] >= 5 and not recent)
        if ok:
            hl_state["since"], hl_state["prev"] = 0, n
            hl_state["seen"][root] = w["s"]
        return ok

    for gi, g in enumerate(groups):
        start = g[0]["s"]
        # le groupe reste affiché jusqu'au suivant (ou fin du clip)
        end = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else min(D, g[-1]["e"] + 1.2)
        end = max(end, start + float(cap.min_group_duration))
        # jamais deux blocs à l'écran en même temps (Arthur, 12/10/2026 : « des sous-titres qui se chevauchent ») : la durée
        # minimale ne déborde JAMAIS sur le bloc suivant (avant : jusqu'à 0,3 s de deux blocs superposés, short 1 E23)
        if gi + 1 < len(groups):
            end = min(end, groups[gi + 1][0]["s"])
        lines = []
        if dialogue_flags[gi]:
            # une ligne par locuteur, chacune préfixée d'un tiret
            split_at = next(k for k in range(1, len(g)) if g[k]["spk"] != g[k - 1]["spk"])
            raw_lines = [g[:split_at], g[split_at:]]
        else:
            raw_lines = _split_lines(g, max_chars, max_lines)
        for li, line in enumerate(raw_lines):
            lw = []
            for wi, w in enumerate(line):
                hl = _is_highlight(w["w"], kw) and _keep_hl(w)
                if not hl:
                    hl_state["since"] += 1
                # casse propre aux mots-clés (captions.keyword_style.uppercase) : style « multi-polices » où le mot-clé
                # est en minuscules italiques au milieu de capitales (ou l'inverse)
                ks = cap.get("keyword_style") or {}
                up = bool(ks["uppercase"]) if hl and "uppercase" in ks else bool(cap.uppercase)
                text = w["w"].upper() if up else w["w"]
                if dialogue_flags[gi] and wi == 0:
                    text = "- " + text
                n = len(text)
                dur = max(w["e"] - w["s"], min_step * n)
                chars = [{"c": ch, "t": round(w["s"] + dur * (i / max(n, 1)), 3)} for i, ch in enumerate(text)]
                lw.append({"text": text, "s": w["s"], "e": w["e"], "hl": hl, "chars": chars})
            lines.append(lw)
        out.append({"id": gi + 1, "start": round(start, 3), "end": round(min(end, D), 3), "lines": lines})
    return out
