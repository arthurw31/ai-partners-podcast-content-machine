# Architecture technique

Ce document explique **comment le framework fonctionne sous le capot** : quels programmes tournent, dans quel
ordre, quels fichiers ils produisent. Pour **utiliser** l'outil, voir le guide [FRAMEWORK.md](FRAMEWORK.md).

## 1. Les briques

```mermaid
flowchart TB
    subgraph CC["Claude Code (app desktop)"]
        SK["Skill podcast-clips<br/>.claude/skills/podcast-clips/SKILL.md<br/>pilote les étapes, parle à l'utilisateur"]
    end

    subgraph PY["Package Python clipper/ (python -m clipper …)"]
        CLI["cli.py<br/>commandes : run, rushes, fetch, transcribe, titles, propose, select, pick, passages, find, check,<br/>polish (verify, fillers, tighten), qa, build, preview, render, posts, episode-plan, episode-render,<br/>thumbnail, thumbnail-template, outro, carousel, newsletter, review, livraison, new-brand, brands, doctor"]
        CFG["config.py<br/>fusion de la configuration"]
        TR["transcribe.py"]
        SEL["select_clips.py"]
        LLM["llm.py"]
        AN["analysis.py"]
        RF["reframe.py"]
        CAP["captions.py"]
        CO["compose.py + templates/clip.html.j2"]
        MED["media.py"]
        REN["render.py"]
        PO["posts.py"]
        MC["multicam.py<br/>rushs 3 caméras"]
        IG["ingest.py<br/>rushs déposés : rôles, synchro"]
        CHK["verify.py · fillers.py<br/>caption_check.py · qa.py · strict.py · endpoint.py"]
        EPI["episode.py · diarize.py<br/>épisode complet + teaser"]
        TH["thumbnail.py · canva_template.py<br/>miniatures"]
    end

    subgraph EXT["Outils installés sur le PC"]
        WH["faster-whisper<br/>(modèle large-v3-turbo)"]
        CL["commande claude -p<br/>(abonnement Claude Pro)"]
        CV["OpenCV + YuNet<br/>(détection de visages)"]
        FF["FFmpeg"]
        HF["HyperFrames CLI (Node)<br/>+ Chrome headless"]
    end

    SK -->|lance| CLI
    CLI --> CFG
    CLI --> TR & SEL & CO & REN & PO
    TR --> WH
    SEL --> LLM
    PO --> LLM
    LLM --> CL
    CLI --> CHK & EPI & TH & IG
    IG --> CV & FF
    CO --> AN & RF & CAP & MED & MC
    EPI --> FF & HF
    TH --> LLM & CV
    AN --> CV
    AN --> FF
    MED --> FF
    REN --> HF
```

| Brique | Rôle |
| --- | --- |
| **Skill** `podcast-clips` | Mode d'emploi lu par Claude Code : enchaîne les commandes, pose les questions, vérifie, livre. Ne contient pas de code. |
| `cli.py` | Point d'entrée `python -m clipper <commande>`. Chaque étape lit et écrit des fichiers dans `EPISODES/<marque>/<épisode>/travail/` (reprise possible à tout moment). |
| `config.py` | Fusionne `config/defaults.yaml` ← `config/presets/<preset>.yaml` ← `MARQUES/<marque>/brand.yaml` ← surcharges par format. |
| `transcribe.py` | Whisper sur CPU : texte mot à mot avec horodatage, découpé en phrases. |
| `select_clips.py` + `llm.py` | Envoie la transcription (phrase par phrase, avec horaires) et `guidelines.md` à Claude ; 3 lectures en parallèle (une par angle) puis un jury. Cale chaque passage sur les mots cités. |
| `analysis.py` | Détecte les changements de plan et les visages (position, taille, qui parle). |
| `reframe.py` | Calcule le plan de caméras vertical : quel cadrage à quel moment (gros plan, écran partagé, punch-in). |
| `captions.py` | Regroupe les mots en blocs de sous-titres (3 lignes, mot à mot). |
| `compose.py` | Assemble les passages, lisse les coupes, recadre avec FFmpeg, écrit la composition HTML HyperFrames (sous-titres, bulle-titre, logos, light leak, carte de fin). |
| `media.py` | Toutes les opérations FFmpeg : découpe, concaténation, recadrage Lanczos, animation de fin. |
| `render.py` | Rendu de la composition en MP4 par HyperFrames (Chrome headless invisible), lint, captures. `preview --mp4` produit l'aperçu brouillon (12 i/s) validé par l'équipe ; `preview --open` lance le Studio pour une retouche fine. |
| `ingest.py` | Commande `rushes` : prend les 3 rushs + le WAV déposés dans `DEPOT/`, écarte un fichier tronqué, reconnaît le plan large (2 visages) et l'animateur (empreinte de visage SFace comparée à `assets/host_face.jpg`), mesure le décalage du micro par corrélation avec le son des caméras, range et renomme d'après l'invité, écrit `multicam.json` (avec le côté de l'animateur dans le plan large). |
| `multicam.py` | Rushs 3 caméras : gros plan de celui qui parle, écran partagé quand l'autre écoute (et seulement s'il est calme), son du micro. |
| `verify.py`, `fillers.py`, `caption_check.py`, `qa.py` | Contrôles « à l'oreille » : vraies fins de phrase, « euh » retirés sans perdre un mot, sous-titres écoutés deux fois, rapport OK / ATTENTION / ÉCHEC avant chaque aperçu et après chaque rendu. |
| `endpoint.py` | Fin de phrase « à l'oreille » : Smart Turn v3 (l'orateur a-t-il fini sa pensée ?) et alignement CTC français (frontières exactes des mots) ; modèles dans `models/hf/`. |
| `logo_tone.py` | Logo AI Partners blanc ou noir : mesure la luminosité de la zone du logo (barre des shorts, coin haut droit du 16:9 et de l'épisode, plan par plan) ; fond clair -> `logo.file_on_light`, sinon `logo.file` (02/11/2026). |
| `livraison.py` | Dossier `LIVRABLES/` de l'épisode : copie les versions finales (épisode, miniature, titre et description, shorts et posts, carrousel validé, newsletter, teaser) avec des noms clairs et écrit `LISEZMOI.md` (état de chaque livrable). À copier tel quel sur le Drive. Dossier `6_pour_validation_invite/` (02/12/2026) : épisode, teaser, shorts et `Communication_AI_Corner_E<n>.docx` (posts de l'entreprise invitée, de l'invité, d'AI PARTNERS et de Thomas), à partager à l'invité. Dossier `7_article_blog/` (08/12/2026) : `article_FR.md`, `article_EN.md`, `paquet_publication.md` (⚠️ s'il manque une langue). |
| `docs/v2/` | Schéma du process (page publiée par GitHub Pages) : `process.js` = seule source (process, étapes, boucles, dépendances), `index.html` = la page (vue d'ensemble, détail de chaque process au clic, schéma complet avec les dépendances), `apercu.png` / `schema_complet.png` = images du README régénérées par `scripts/render_schema.py`, contrôlées par `scripts/check_schema.py`. Ancien schéma Mermaid archivé dans `docs/ancien/`. |
| `n8n/` | Exports des workflows n8n (instance aipartners.app.n8n.cloud) : `newsletter_test.workflow.json` envoie la newsletter publiée par `newsletter --envoi` via Gmail. À réimporter (*Import from File*) puis reconnecter le compte Google. |
| `strict.py` | Contrôle intransigeant : bords de phrase jugés sur le son avec des seuils durs et corrigés seuls (`fix_edges`, boucle de `polish`, 3 tours), sous-titres de la composition (jamais deux blocs ensemble), film des moments à risque (`qa/moments_NN.mp4`). Cas anti-régression : `python scripts/test_qualite.py`. |
| `episode.py`, `diarize.py` | Épisode complet : dérushage par Claude, qui parle (empreintes vocales), liste de plans façon monteur, teaser scripté, chapitres ; corps rendu en FFmpeg, teaser en HyperFrames. |
| `carousel.py` | Commande `carousel` : carrousel LinkedIn tiré de l'épisode (Arthur, 12/10/2026). Claude Opus propose 3 angles (citations retrouvées dans la transcription, orateurs d'après `work/diarized_words.json`) -> l'équipe en choisit un (`--pick N`) -> Claude rédige 6 à 8 slides + le post (brief `MARQUES/<m>/carousel.md`) -> contrôles (citations mot pour mot, chiffres présents, longueurs) -> rendu HTML (polices Metropolis, logos de la charte, photo détourée de l'invité réutilisée des miniatures) par Chrome sans fenêtre -> PNG 1080×1350 + PDF ; slide CTA écrite depuis `carousel.cta` (brand.yaml). 3 styles tant que l'équipe n'a pas choisi (`carousel.style`) ; `--final STYLE` -> `carrousel/final/`. |
| `review.py` | Commande `review` (Arthur, 12/10/2026 : « un regard neuf et plus critique ») : relecture d'un livrable (short, épisode, carrousel, mail) par Claude Opus SANS le contexte du montage, une fois `qa` propre et avant de le montrer à l'équipe. Entrées compactes : planche d'images réduite (JPEG), rapport `qa` (lignes non OK + « ce qu'on entend »), passages exacts de l'épisode autour de chaque preuve, citation et chiffre affichés, section de `config/review_checklist.md`. Chaque défaut doit citer où et quelle règle ; ÉCHEC -> boucle « à corriger », remarques de goût -> l'équipe. Empreinte des entrées : jamais deux relectures d'un livrable inchangé. Rapport `qa/review_<livrable>.md`. |
| `newsletter_templates.py` | Gabarits HTML du mail de Thomas : `classique`, `nuit`, `heros`, `editorial`, `vedette` et les variantes `duo` (**gabarit retenu**, `newsletter.template`), `ronds`, `lettre`, `duo_nuit` (tableaux, styles en ligne, 680 px, cartes du programme en blocs `inline-block` empilées par `.card` sur téléphone, bandeau de plateformes `newsletter.platforms`, logos dans `MARQUES/<marque>/assets/platforms/`, marqueurs `<!--HELLO-->` / `<!--FOOT-->` pour l'envoi), image « héros » rendue par Chrome. `newsletter --render --template all` -> `planche_gabarits.png`. |
| `newsletter_mosaique.py` | Gabarit `mosaique` du mail (02/11/2026) : noir et blanc, une forme blanche à coins arrondis (convexes 30 px, concaves 7 px) qui descend en escalier sur tout le mail ; rendue par Chrome en images (`mosaique_*.png`, 2x, fond noir opaque, texte alternatif complet, < 200 Ko), plateformes en noir et blanc ; textes courts (`hook_court`, `intro_court`, `closing_court`, `program[i].court`, `stat`) sinon début du texte long ; pictogrammes Lucide `assets/icons/` (ISC). `newsletter --render --template mosaique`. |
| Article de blog (sans module) | 6e colonne (Arthur, 08/12/2026) : Claude écrit lui-même, d'après la méthode `MARQUES/<m>/article.md`, le plan (`travail/article/plan.md`, validé par l'équipe) puis l'article en FRANÇAIS et en ANGLAIS (`article_FR.md`, `article_EN.md`), la vérification des faits et `paquet_publication.md` ; brouillon Webflow (EN + variante FR) ; couverture FR + EN par `article_cover.py` (modèle Canva du blog refait dans le dépôt, WebP natif, posée sur le brouillon, 09/12/2026) ; `livraison` -> `LIVRABLES/7_article_blog/`. |
| `newsletter.py` | Commande `newsletter` : le mail podcast de Thomas (idée de Thomas, 08/10/2026 ; modèle : mail « Nostra » d'On Train). Claude Opus l'écrit à la 1re personne (brief `MARQUES/<m>/newsletter.md` : objet, aperçu, phrase-thème, accroche, mot de Thomas, « Au programme » en 4 points d'après les chapitres, mot de fin) avec les preuves de chaque fait ; contrôles (faits retrouvés, chiffres présents, longueurs) ; images (bandeau, photo détourée de l'invité, miniature choisie + bouton lecture) ; `email.html` (tableaux, styles en ligne, 600 px, images `images/…` à téléverser dans l'outil d'envoi), `email.txt`, `objet.txt`, `apercu.png`. `--youtube-url` puis `--final` -> `newsletter/final/` (refusé sans lien YouTube, titre validé et miniature choisie). |
| `short_outro.py` | Commande `outro`, une fois la miniature choisie : rend une seule fois par épisode la carte de fin des shorts (« carte YouTube » : miniature validée, bouton « Regarder l'épisode — lien en description », animation AI Partners), puis la colle à la fin de chaque short rendu (dernière image tenue 0,4 s et fondu, voix jamais raccourcie) -> `livrables/`. Les shorts 9:16 sont montés et rendus SANS carte de fin (`format_overrides.9x16.outro.enabled: false`). Depuis le 02/12/2026 : colle aussi la miniature du short (`travail/miniatures_shorts/short_N_miniature.png`) en 2 premières images (`prepend_cover`) ; bouton lecture de la carte dans le coin. |
| `lab_miniatures_shorts.py` | Miniature de chaque short (design E : thème en capitales, mot-clé en italique jaune, logo de l'invité), à lancer AVANT `outro` : `python -m clipper.lab_miniatures_shorts --episode E<n> --final`. |
| `lab_miniature_centre.py` | Miniature YouTube au modèle « texte au centre » validé le 02/12/2026 (personnes aux bords, titre en colonne, bandeau blanc, sans cubes) ; reprend les détourages et le fond du gabarit de `thumbnail`. À brancher dans `thumbnail`. |
| `titles.py` | Titre de l'épisode (un seul, pour YouTube et la vignette) : Claude écrit ~12 candidats d'après `MARQUES/<m>/titles.md` (relevé des 16 titres publiés), chacun adossé à un passage réel de l'épisode ; contrôles automatiques (longueur, chiffres et noms présents dans la transcription, pas de nom d'invité, pas de copie d'un titre publié ou refusé) ; jury qui garde 5 titres de formules variées, proposés en texte (`--planche` : sur des vignettes, facultatif) ; `--pick N` = validation par l'équipe marketing, avant toute miniature. |
| `thumbnail.py`, `canva_template.py` | Miniatures YouTube : photos où les deux sourient en se regardant (détecteur d'expressions + jury visuel Claude), détourage, composition sur le gabarit Canva importé du PPTX de l'équipe. |
| `posts.py` | Rédige les TROIS textes de chaque short ET du teaser (`teaser_clip.json`, index 99) avec `posts.md` : post LinkedIn de Thomas en français (à la 1re personne de Thomas, `linkedin_thomas_fr`, depuis le 19/11/2026), post LinkedIn d'AI PARTNERS en anglais, texte Instagram / TikTok / YouTube Shorts FR (fin fixe ajoutée par le programme), sans tiret cadratin ; `check_texts` les contrôle. |

## 2. Le parcours d'un épisode, fichier par fichier

```mermaid
flowchart TD
    EP[("EPISODES/marque/épisode/rushs/<br/>rushs 3 caméras + micro (multicam.json)<br/>ou épisode monté .mp4")]

    EP -->|transcribe<br/>faster-whisper| T["transcript.json<br/>mots + horaires"]
    T -->|propose<br/>Claude × 3 angles + jury| CA["candidates.json / .md<br/>~10 passages"]
    CA -->|pick<br/>choix humain| CJ["clips.json<br/>4 shorts : passages, titre, tours de parole"]
    CJ -->|find / check<br/>ajustements à la main| CJ

    CJ -->|polish : tighten, verify, fillers,<br/>réactions vides, mots-clés| B
    subgraph B["build — un dossier par short : clips/clip_NN_titre/"]
        direction TB
        S1["assets/source.mp4<br/>passages découpés et assemblés, plan par plan<br/>dans les rushs (FFmpeg, quasi sans perte)"]
        S2["analysis.json<br/>plans + visages"]
        S3["plan de caméras<br/>(reframe + lissage des coupes)"]
        S4["assets/reframed_9x16.mp4<br/>recadrage vertical FFmpeg Lanczos"]
        S5["assets/outro_9x16.mp4<br/>animation de fin accélérée"]
        S6["9x16/index.html<br/>composition HyperFrames"]
        S1 --> S2 --> S3 --> S4 --> S6
        S5 --> S6
    end

    B -->|qa puis preview --mp4| PV["Aperçu MP4 (apercus/)<br/>+ qa --render (planche d'images)<br/>validation par l'équipe"]
    PV -->|retouche : clips.json puis polish --only N| CJ
    PV -->|validé : render + qa --render<br/>HyperFrames + Chrome| R["renders/clip_NN_titre_9x16.mp4<br/>1080×1920"]
    CJ -->|posts<br/>Claude + posts.md| P["posts/clip_NN_titre.md + teaser.md<br/>3 textes : LinkedIn de Thomas FR, LinkedIn AI PARTNERS EN, Insta / TikTok / YT Shorts FR"]
    R --> OUT["Livraison : 4 MP4 + 12 textes<br/>+ summary.md"]
    P --> OUT
```

L'épisode complet (`episode-plan` → `episode_plan.md` à relire → `episode-render --proxy` → `episode-render`, sorties
dans `episode/`) et les miniatures (`thumbnail` → `miniatures/`) partent de la même transcription : voir le schéma
d'ensemble du [README](../README.md).

Tout est rangé dans `EPISODES/<marque>/<épisode>/travail/` (jamais versionné). Chaque fichier intermédiaire est
lisible et modifiable : on peut corriger `clips.json` à la main puis relancer seulement `build` et `render`
pour le short concerné (`--only N`).

## 3. Ce qui se passe pendant le montage d'un short

```mermaid
sequenceDiagram
    autonumber
    participant SK as Skill (Claude Code)
    participant CO as compose.py
    participant FF as FFmpeg
    participant AN as analysis.py
    participant HF as HyperFrames

    SK->>CO: build --only N
    CO->>FF: découpe chaque passage dans les rushs (gros plan / écran partagé), assemble
    CO->>AN: plans et visages sur l'assemblage
    AN-->>CO: changements de plan, positions des visages
    CO->>CO: plan de caméras + lissage<br/>(fausses coupes fusionnées, aucun zoom pour AI Corner)
    CO->>FF: applique le plan : crop + agrandissement Lanczos → reframed_9x16.mp4
    CO->>FF: animation de fin AI Partners recadrée (carte de fin de 7 s)
    CO->>CO: sous-titres, bulle-titre, barre de logos → index.html
    CO->>HF: lint (contrôle de la composition)
    SK->>HF: qa puis preview --mp4 (aperçu brouillon 12 i/s)
    HF-->>SK: aperçu MP4 validé par l'utilisateur
    SK->>HF: render (une seule fois)
    HF-->>SK: MP4 1080×1920 (CRF 12)
```

## 4. Les garde-fous intégrés

| Règle | Où c'est codé |
| --- | --- |
| Ne jamais couper une pensée : coupes calées sur les premiers / derniers mots cités, marge audio limitée au silence disponible | `select_clips.snap_to_quotes`, `_snap` ; contrôle `clipper check` |
| Pas de saccades : les fausses coupes sont détectées par différence d'image et fusionnées ; raccord entre passages = coupe nette (AI Corner : aucun zoom, `junction_punch: 1.0`) | `compose._smooth_plan`, `_frame_diff`, `_punch_junctions` |
| Netteté : recadrage par FFmpeg depuis la 4K, intermédiaires CRF 10, images PNG, rendu CRF 12 | `media.reframe_video`, `cut_segment`, `config/defaults.yaml` → `render` |
| Posts sans invention : seule la transcription du short est fournie à Claude, consigne de ne rien ajouter | `posts.py` |
| Navigateur bloqué par Windows : repli automatique sur Chrome / Edge installés | `render.fallback_browser` |
| Installation vérifiée | `python -m clipper doctor` |

## 5. Où modifier quoi (pour un développeur)

- **Le look** (bulle, sous-titres, logos, carte de fin) : `clipper/templates/clip.html.j2` + les options de
  `config/presets/aip-short.yaml`. Valider avec `npx hyperframes lint` dans le dossier d'un short.
- **La sélection** : le prompt système dans `select_clips.py`, les angles dans `brand.yaml` → `selection.angles`.
- **Les posts** : le prompt dans `posts.py`, la méthode dans `MARQUES/<marque>/posts.md`.
- **Le cadrage** : `reframe.py` (plan de caméras) et `compose._smooth_plan` (lissage).
- Les règles produit à ne pas casser et les pièges connus sont listés dans [CLAUDE.md](../CLAUDE.md).
