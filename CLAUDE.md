# AI Partners Podcast Content Machine — guide pour Claude Code

Framework Python qui transforme un épisode de podcast (mp4) en shorts/reels montés
(9:16, 16:9, 1:1) via HyperFrames. Lis [README.md](README.md) pour l'usage complet ;
ce fichier résume ce qu'il faut savoir pour **modifier** le projet sans casser les acquis.

> **Bonnes pratiques validées** (son, coupes, sous-titres, shorts, teaser, épisode, méthode) : [docs/BONNES_PRATIQUES.md](docs/BONNES_PRATIQUES.md)
> — résumé de tous les retours d'Arthur sur E23, à respecter sur chaque nouvel épisode.
>
> **Reprise de session** : l'état du travail en cours (épisode, ce qui est validé, ce qui reste) est dans
> [docs/REPRISE.md](docs/REPRISE.md) — à lire en premier dans une nouvelle session.

## Arborescence (Arthur, 13/10/2026 : « organiser tout depuis la racine… un dossier qui ait toutes les versions finales de
chaque livrable, pour qu'on n'ait plus qu'à le copier dans le Drive »)

```
AI Partners Podcast Content Machine/
├── DEPOT/        ← vous déposez ici les rushs d'un nouveau tournage (3 caméras + son)
├── EPISODES/     ← un dossier par épisode, TOUT dedans
│   └── <marque>/<épisode>/        ex. ai-corner/E23_nicolas-comestaz_coty/
│       ├── LIVRABLES/  ← à copier sur le Drive (`python -m clipper livraison`), rien d'autre
│       ├── rushs/      ← sources : <épisode>.mp4, .wav, .multicam.json, cameras/
│       ├── travail/    ← fichiers du pipeline (transcription, clips, rendus, contrôles, aperçus)
│       └── archives/   ← sauvegardes et anciennes versions (supprimables)
├── MARQUES/      ← la charte de chaque podcast (voir ci-dessous)
├── docs/         ← guides et schéma (publié sur GitHub Pages : le nom doit rester « docs »)
└── moteur technique : clipper/ config/ scripts/ models/ node_modules/ cache/ + CLAUDE.md, README.md, …
```

- Chemins centralisés dans `clipper/config.py` : `BRANDS_DIR` (MARQUES/), `EPISODES_DIR`, `DEPOT_DIR`, `episode_home(travail)`,
  `archives_dir(travail)` ; `cli.resolve_input` cherche `--input` dans `EPISODES/<marque>/*/rushs/` ; `cli.episode_dir` = le
  dossier `travail/` de l'épisode ; `rushes` (ingest) range un nouveau tournage dans `EPISODES/<marque>/<base>/rushs/`
  (caméras dans `cameras/`, `multicam.json` en chemins relatifs « cameras/… »).
- Toute sauvegarde (`clips_before_*.json`, `clips_previous.json`) va dans `archives/` (`--redo` y relit
  `clips_before_tighten.json`). Ancienne version d'un MP4 avant un nouveau rendu : la déplacer dans `archives/`.
- **`livraison`** (`clipper/livraison.py`) : copie les versions finales dans `LIVRABLES/` avec des noms clairs (épisode +
  miniature + titre/description, shorts + posts, carrousel validé, newsletter, teaser) et écrit `LISEZMOI.md` avec l'état
  de chaque livrable (QA, titre et miniature validés, posts / carrousel / newsletter plus récents que ce dont ils dépendent).
  Le pipeline n'écrit jamais dans `LIVRABLES/` ; relancer `livraison` après chaque retouche. **Ne jamais déposer un fichier à
  la main dans `LIVRABLES/`** : `livraison` efface tout ce qu'elle n'a pas copié (04/11/2026 : versions SPOTIFY / YOUTUBE_1440p
  d'E23 effacées). Une version par plateforme de l'épisode se fait dans `travail/episode/<base>_episode_<PLATEFORME>.mp4` ;
  `livraison` la copie dans `1_episode_youtube/`.
- **`LIVRABLES/` = liens durs vers `travail/`, pas des copies** (Arthur, 20/11/2026 : disque plein, « fais bien gaffe de rien supprimer d'important ») : `livraison._copy` fait un lien dur (aucune place en plus ; copie seulement si impossible) et le refait quand une nouvelle version remplace la source. Supprimer un fichier de `LIVRABLES/` ne touche pas `travail/` ; copier `LIVRABLES/` sur le Drive copie bien le contenu. Ménage E23 du même jour : 66 Go de versions obsolètes supprimées (téléchargements tronqués, anciennes versions de `archives/`, morceaux du montage au logo blanc et aperçus), 11,6 Go de copies de `LIVRABLES/` remplacées par des liens ; gardés : rushs, versions finales, morceaux au logo noir (retouche du teaser en ~5 min), JSON / notes / images. Puis (Arthur, 20/11/2026 : « oui tu peux supprimer les rushs Coty ») : les 3 caméras E23 (39 Go) supprimées, restent sur le Dropbox de l'équipe (`python -m clipper fetch "<lien>"` pour les ramener avant toute retouche d'image d'E23) ; WAV du micro et `multicam.json` gardés. Test `test_livraison_fait_des_liens_pas_des_copies`.
- `docs/` reste en minuscules : GitHub Pages publie le schéma depuis ce dossier (seuls `/` ou `/docs` sont possibles).
- Migration du 13/10/2026 (output/ -> EPISODES/…/travail, brands/ -> MARQUES/, depot/ -> DEPOT/) : 4 347 fichiers médias
  vérifiés à l'octet, 28 jonctions `assets/` recréées, chemins absolus ET relatifs des JSON réécrits, tests 14/14 et QA
  identiques avant/après.

## Envoi de la newsletter par n8n + Gmail (Arthur, 13/10/2026 : « on fait juste avec n8n et le mail de Thomas »)

- `python -m clipper newsletter … --envoi` : copie les images dans `docs/newsletters/<E>/` (publiées par GitHub Pages au
  push) et écrit `newsletter/email_a_envoyer.html` + `docs/newsletters/<E>/email.html` avec des liens ABSOLUS `https://…`
  (le destinataire voit les images directement, sans cliquer), « Bonjour {{prenom}}, » et un lien « Se désinscrire »
  ({{lien_desinscription}}). Trafic GitHub Pages négligeable (3 images ≈ 230 Ko ; Gmail met en cache). NE JAMAIS supprimer
  le dossier d'une newsletter envoyée.
- **Lien YouTube = celui de l'ÉPISODE, jamais la playlist** (Arthur, 15/10/2026 : « sur le lien qui envoie vers YouTube, il faut envoyer vers le lien de l'épisode, pas la playlist ; retiens-le comme règle par défaut, et dans le workflow il faudra demander au marketing le lien YouTube ») : sans `--youtube-url`, le mail garde l'emplacement `{{lien_youtube}}` (en-tête, photo, bouton, miniature) ; le workflow n8n a un paramètre `lien_youtube` à faire remplir par le marketing (erreur claire s'il est vide ou si c'est une playlist). La playlist ne sert plus que pour le logo YouTube et le bandeau « Écoutez AI Corner partout ». Aucun prénom dans le mail (« Bonjour {{prenom}} » supprimé, 15/10/2026) ; seules les images qui mènent hors du mail sont des liens (sinon Gmail les ouvre en grand).
- **Icône YouTube du bas = lien de l'épisode** (Arthur, 10/11/2026 : « il faut mettre le lien YT aussi sur l'icône YT tout en bas, retiens-le pour tout le temps ») : `newsletter_templates._platforms` envoie l'icône YouTube vers `c["url"]` (épisode), Spotify / Ausha restent vers l'émission ; le bandeau-titre « Écoutez AI Corner partout » garde la playlist.
- **Pour l'instant RIEN sur n8n** (Arthur, 10/11/2026 : « pour le moment on ne fait rien sur n8n, je donne juste le fichier HTML à ma collègue du marketing qui le met dans HubSpot pour envoyer ») : livrable d'un mail = `newsletter/email_hubspot_module.html` (`newsletter --render --youtube-url <lien épisode>` puis `--envoi`, car `--envoi` s'arrête avant de lire `--youtube-url`), sans envoi test ni workflow n8n sauf demande.
- **Gabarit par défaut = Duo, confirmé par l'équipe** (Arthur, 12/11/2026 : « toute l'équipe préfère celle-là, mets-la à jour avec le nouveau lien YT et on part sur celle-là par défaut ») : après les essais du labo (`clipper/newsletter_lab/`, pistes Article, Nostra, Verbatim, Cinéma, Face à face, Lumière ; journal dans `newsletter_lab/JOURNAL.md`), le mail podcast reste au gabarit `duo` (`newsletter.template: duo`). Les pistes du labo restent de côté, non branchées.
- **Bouton « Regarder l'épisode »** (Arthur, 15/10/2026 : « change l'emoji du bouton, fais-en un aux couleurs d'AI Partners, et retiens-le ») : plus de ▶ ni d'emoji de couleur, mais une pastille « lecture » (rond blanc, triangle bleu #258AF3) dessinée par `newsletter_templates.play_icon` (`images/bouton_play.png`, fond transparent) ; vaut pour tous les gabarits via `button()`. Tout nouveau bouton ou icône du mail reste aux couleurs de la charte.
- **HubSpot (envoi manuel par la marketing, 15/10/2026)** : `newsletter --envoi --youtube-url <lien épisode>` écrit aussi `newsletter/email_hubspot_module.html` (`newsletter.hubspot_module`), à coller dans un module « Modifier HTML » de HubSpot. Pièges du 1er envoi (14/10) : HubSpot REFUSE `html`/`head`/`body`/`<style>` dans un module (donc pas de @media) ; pas de prénom ; le lien de désinscription et l'adresse sont ceux du pied de page standard HubSpot, HORS module ; l'espace réel du module fait ≈ 480 px, donc les 4 cartes sont un vrai tableau 2 × 2 (les blocs côte à côte passaient en une colonne) ; lien = celui de l'épisode. Le fichier n'est écrit que si le lien de l'épisode est connu. Images : GitHub Pages (le dossier `docs/newsletters/<E>/` ne doit jamais être supprimé).
- **Retours de Thomas sur le mail E22 (Slack #marketing, 15/10/2026)** : « enlever ça » (le filet bleu à gauche de la question) -> plus de filet, l'encart clair seul ; « pas d'emoji ici, plutôt des icônes » -> les cartes du programme ont une icône en traits bleu AI Partners (`icon` dans `program[]` : target, cycle, chart, eye-off, users, bulb ; dessinées par `newsletter_templates.draw_icon`, `images/icone_<nom>.png`), plus aucun emoji de couleur dans le corps du mail (ni 👇 ni 📅 ; seul l'objet garde 🎙️) ; « on regarde BCG, McKinsey et Artefact en termes d'image de marque » = rester sobre, de conseil. Les mots anglais du mail : PAS de passe automatique (Arthur, 15/10/2026 : « fais pas le truc anti anglais » ; la marketing, Carol-Ann, les retire elle-même, hors noms de sociétés).
- **Bloc de réservation du mail** (Arthur, 15/10/2026) : bloc clair sous la signature (`newsletter_templates._booking`, textes dans `newsletter.booking` de brand.yaml) avec le bouton en BLEU NUIT comme « Regarder l'épisode » ; une version bleu nuit avec photo de Thomas et promesse plus longue a été essayée puis refusée (« remets comme avant »). Aucun emoji.
- **Boutons en relief discret** (Arthur, 15/10/2026 : « des boutons plus en 3D pour qu'on capte que ce sont des boutons, sans que ça fasse trop ») : `newsletter_templates.solid(bg)` = tranche plus sombre dessous (bordure basse de 4 px, fond assombri à 55 %) + ombre légère ; vaut pour « Regarder l'épisode » et le bouton de réservation (et tout bouton passant par `button()`). Pas de dégradé ni de reflet : Gmail / Outlook / HubSpot ne les gardent pas.
- n8n (instance aipartners.app.n8n.cloud) : workflow « AI Corner — test newsletter (envoi à soi-même) » : paramètres
  (destinataire, prénom, épisode) -> lit `email.html` et `objet.txt` sur GitHub Pages -> remplace les emplacements ->
  Gmail (HTML, nom d'expéditeur « Thomas Spitz », sans mention n8n). Limites Google Workspace ≈ 2 000 mails / jour par
  compte : pour la vraie liste, envoyer par paquets avec pause, contacts qui connaissent AI Partners, désinscription
  respectée (risque principal = réputation du domaine weareaipartners.com, pas le volume).

## Règle de maintenance : le schéma suit le process (Arthur, 09/10/2026 : « mets à jour le schéma d'architecture à chaque fois
qu'on modifie le process » ; précisé le même jour : « le schéma, c'est celui de GitHub, on met à jour que celui-là »)

Le SEUL schéma à tenir à jour est celui de GitHub : la « Vue d'ensemble » du [README](README.md) et sa page interactive
https://arthurw31.github.io/ai-partners-podcast-content-machine/ (GitHub Pages sur `docs/`, qui redirige vers `docs/v2/`).

**Schéma v2** (Arthur, 15/10/2026 : « le schéma du dessus, c'est l'explication globale, et quand on clique sur un framework, par
exemple celui de la création des shorts, on a tout le détail » ; « c'est niquel, remplace l'ancien schéma dans le README ») :
- **Vue d'ensemble** : rushs -> Préparation -> les 5 process côte à côte -> Livraison. Chaque carte dit ce qu'on produit, qui fait
  quoi (nombre d'étapes Claude / de validations de l'équipe), la durée et où on en est. Rien d'autre (Arthur a refusé les
  dépendances affichées sur la vue d'ensemble et dans les détails : « ça complexifie »).
- **Clic sur une carte** = la case s'ouvre (animation depuis la carte) sur le détail du process : les étapes dans l'ordre, colorées
  par acteur ; les **boucles de correction dessinées** (Arthur : « fais apparaître les boucles de rétroaction de manière plus
  visuelle ») : une flèche par boucle, de l'étape de contrôle (◆ point de contrôle, bord épais) vers l'étape où l'on revient, dans
  sa voie à droite, couleur = qui renvoie (rouge = contrôle automatique, violet = relecteur Claude, orange = l'équipe), étiquette
  « ↺ à corriger » ; « OK ✓ » sur la suite normale. Volet de droite : résumé, livrable, durée, état, **points ouverts** (ce qui
  reste à améliorer) ; clic sur une étape : comment ça marche, ce qui est vérifié, pourquoi (retour d'Arthur daté), et un
  « côté technique » (commande, fichiers).
- **Case « Voir le schéma complet »** (`#tout`) : tous les process côte à côte, étape par étape, et les **dépendances en
  pointillés orange** (Arthur : « un énorme diagramme en parallèle avec les lignes en pointillé ; on irait sur ce schéma
  seulement pour voir les dépendances ») : elles passent par les couloirs entre les colonnes, jamais sur une étape ; ◆ sur la
  validation de l'équipe qui débloque, ⏸ sur l'étape débloquée. Colonnes dans l'ordre `FULL_ORDER` de index.html (« Titre puis
  miniature » au milieu, entre les process qu'il débloque).
- Liens directs : `#shorts` (un process), `#shorts:10` (une étape, numérotée à partir de 0), `#tout`.
- Style = codes du v1 : violet Claude, orange équipe, blanc calcul automatique, vert entrées et livrables, police Metropolis
  (`docs/v2/fonts/`). Jamais de tiret cadratin dans les textes.

**Fichiers** : `docs/v2/process.js` = SEULE source du contenu ; `docs/v2/index.html` = la page qui dessine tout depuis process.js
(on n'y touche pas quand le process change) ; `docs/v2/apercu.png` + `schema_complet.png` = images du README (GitHub n'exécute
pas de page dans un README) ; `docs/v2/images.sha256` = empreinte des sources. Ancien schéma Mermaid (`schema.mmd`, `schema.svg`,
page zoomable du 12/10) archivé dans `docs/ancien/`, plus mis à jour.

**Format de process.js** : `processes[]` = { id, num, title, group ("start" | "main" | "end"), pitch (1 phrase pour la carte),
deliverable, duration, status { level "ok" | "wait" | "wip", text }, summary, improve [points ouverts], steps[] } ; chaque étape =
{ actor ("claude" | "equipe" | "auto" | "entree" | "livrable"), title, short, details [], checks [], cmd, files [], duration,
origin (retour d'Arthur daté), loop { to: numéro de l'étape où l'on revient, À PARTIR DE 0, label: "à corriger : …" } }.
`milestones[]` = dépendances : { title, from { proc, step } (une validation de l'équipe), unlocks [{ proc, step, what }] }.

À CHAQUE modification du process (nouvelle commande, étape ajoutée, retirée ou déplacée, nouvelle validation humaine, nouvelle
boucle, nouvelle dépendance, nouveau livrable, retour d'Arthur qui change une étape), dans le MÊME commit :
1. `docs/v2/process.js` : l'étape (acteur, phrase courte, détails, contrôles, commande, fichiers, retour d'Arthur daté), sa boucle,
   ses dépendances ; « status » et « improve » du process si l'état change (ex. « envoi à la liste à construire » -> fait) ;
2. `python scripts/render_schema.py` (Chrome sans fenêtre, ~10 s) puis REGARDER `docs/v2/apercu.png` et `schema_complet.png`
   (et la page : `python -m http.server 8765` dans `docs/`, puis http://127.0.0.1:8765/v2/) ;
3. [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (liste « commandes » du bloc cli.py, tableau des briques, parcours des fichiers) ;
4. `python scripts/check_schema.py` : il échoue si une commande du CLI manque dans ARCHITECTURE, si une étape du process (liste
   `PROCESS` du script) ou une validation humaine (`HUMAN_GATES`) n'est pas citée dans process.js, si process.js est incohérent
   (acteur inconnu, boucle qui ne revient pas en arrière, dépendance vers une étape absente ou qui ne part pas d'une validation de
   l'équipe), si le README n'affiche plus l'image ou si les images sont périmées. Une nouvelle étape du process s'ajoute aussi à
   `PROCESS` dans le script ;
5. pousser sur GitHub (c'est ce que l'équipe lit) après avoir vérifié `git show --stat` (seulement les fichiers de la
   modification, aucun modèle .onnx), puis regarder la page publiée (~1 min après le push).
Puis noter la demande et sa date dans la section concernée de ce fichier.

## Règles du 02/11/2026 (Arthur) : 4 shorts, logo clair / sombre, estimation de durée

- **4 shorts par podcast** (« passer à seulement 4 shorts par podcast ») : `selection.n_clips: 4` dans brand.yaml ; `propose` garde
  ~10 passages, l'équipe en choisit 4 ; livraison = 4 MP4 + 12 textes. README, skill, schéma et ARCHITECTURE à jour. Test `test_quatre_shorts_par_episode`.
- **Logo AI Partners blanc ou noir selon le fond** (« le studio est très lumineux, on voit mal le logo en haut : analyse la couleur
  des rushs en haut, fond plutôt sombre -> logo blanc, sinon logo noir ») : `clipper/logo_tone.py` mesure la luminosité perceptuelle
  de la zone du logo (barre centrée des shorts, coin haut droit du teaser 16:9 et de l'épisode), médiane de quelques images, seuil
  0,5 (`logo.light_threshold`). Fond clair -> `logo.file_on_light` (`aip_logo_black.png`), sinon `logo.file` (blanc). Shorts et teaser :
  une mesure par vidéo dans `compose` (ligne « logo AI Partners : fond … » dans la sortie de `build`) ; épisode : PLAN PAR PLAN dans
  `episode.render_piece` (`episode_logo.file_on_light`, dossier de pièces `_ton` : les anciennes pièces au logo blanc ne sont pas
  réutilisées, donc rendu du corps à refaire en entier). Mesuré sur E23 : fond 0,65 à 0,69 (clair, logo noir), caméra de Thomas 0,48.
  `episode-render --logo noir|blanc|auto` impose le même logo sur tout le corps (E23, 02/11/2026 : « change juste le logo de blanc à noir » : `--logo noir`).
  **Logo de l'invité aussi** (Arthur, 03/11/2026 : « met le logo Coty en bleu comme sur leur site ») : sur fond clair, `compose` prend la variante `assets/guests/<nom>_on_light.svg|png` si elle existe (couleur de la marque relevée sur son site ; Coty = bleu marine `#002554`, le `fill` du logo de l'en-tête de coty.com), sinon le logo normal (blanc).
  Désactivable : `logo.auto_tone: false`. L'outro et la fin de l'épisode (animation sombre) gardent le logo blanc. Test
  `test_logo_noir_sur_fond_clair_blanc_sur_fond_sombre`.
- **Estimation de durée à chaque production** (« à chaque fois que tu produis des choses, dis-moi une estimation de combien de temps ça va
  prendre ») : avant toute commande longue (transcription, `propose`, `polish`, aperçu, rendu, `episode-render`, `thumbnail`, `outro`),
  annoncer en une ligne le temps attendu d'après le tableau de [docs/FRAMEWORK.md](docs/FRAMEWORK.md) / README (ex. « rendu de 4 shorts :
  ≈ 40 min »), puis la durée réelle si elle s'en écarte. Règle de comportement (pas de code) : dans le skill `podcast-clips` et la mémoire.

## Gabarit de mail « mosaïque » (Arthur, 02/11/2026) : ÉCARTÉ par l'équipe le même jour

- **Décision d'Arthur (02/11/2026) : « mon équipe aime pas cette newsletter, mets-la de côté et on repart sur l'ancienne, exactement la même forme et le même copywriting que celle d'E22, mais pour Coty »** : E23 est donc au gabarit **Duo** (`newsletter.template: duo`, inchangé), rédigé comme le mail E22 (bandeau « Nouvel épisode », thème, question d'accroche puis constat, intro en 3 paragraphes, 4 cartes « Au programme » avec icônes, vignette YouTube, mot de Thomas, réservation, plateformes). Cartes du programme de E23 = sujets concrets et actionnables (former à Copilot, choisir Copilot, organiser son équipe IA, valider les cas d'usage). Le gabarit mosaïque reste dans le code (`--template mosaique`) mais n'est plus utilisé ; les notes ci-dessous valent si l'équipe le reprend.
- Module HubSpot : `newsletter --envoi` l'écrit AUSSI quand le lien de l'épisode est inconnu, avec le jeton `LIEN_EPISODE_YOUTUBE` (à remplacer à la main ou via `--youtube-url`).

- Demande : mail « vraiment tech, web3, clean et épuré », noir et blanc, calqué sur une référence (site « Technology that connects » : cartes
  arrondies qui s'emboîtent) ; en-tête et miniature en couleur comme le Duo, puis UNE forme blanche à coins arrondis qui descend du titre
  (grand rectangle) en escalier de carrés reliés (le programme) jusqu'au mot de la fin ; coins concaves FINS (`R_IN` 7 px, convexes 30 px) ;
  bandeau des plateformes en noir et blanc ; pictogrammes libres de droits (Lucide, ISC, `assets/icons/`, un par point, `program[i].glyph`).
  Contenu des 4 cases (Arthur, 02/11/2026) : carré BLANC = le thème + son petit texte (ni horodatage ni pictogramme) ; case NOIRE voisine = l'icône du point, en blanc, centrée ; plus de sphère ni de chiffre. Jonctions fines (`OV` 6 px), coins `R_OUT` 40 / `R_IN` 14. UNE SEULE forme blanche du haut au bas (Arthur, 02/11/2026 : « tout intégré en un seul bloc, englobe la miniature dans le blanc ») : en haut de la forme, grand logo AI PARTNERS (noir) avec « AI Corner » plus petit dessous, et le numéro EP.23 dans un encadré blanc à simple bordure noire (Arthur, 02/11/2026), miniature en couleur posée DANS le blanc (marge de 20 px), titre, escalier, mot de Thomas, puis bandeau « Écoutez AI Corner partout » avec logos YouTube / Spotify / Ausha EN COULEUR (images cliquables) et pied arrondi ; rendu d'un bloc puis coupé en tranches (en-tête, miniature en JPEG, haut, fin, logos, pied).
- `clipper/newsletter_mosaique.py` : `newsletter --render --template mosaique` ; images `mosaique_*.png` rendues par Chrome (un mail ne dessine pas
  de coins concaves), texte alternatif complet, 256 couleurs et miniature en JPEG pour rester sous ~200 Ko ; textes raccourcis dans contenu.json
  (`hook_court`, `intro_court`, `closing_court`, `program[i].court`, `stat`), à défaut le début du texte long. Défaut de la marque inchangé : `duo`.
- **Carrés = sujets ACTIONNABLES** (Arthur, 02/11/2026 : « former les équipes à Copilot c'est concret, le mec qui doit faire ça tombe dessus et va aller voir ; l'IA rejoue le scénario du digital, c'est pas concret ») : titre = ce que le lecteur a à faire ou à décider (« Former ses équipes à Copilot », « Choisir Microsoft Copilot », « Organiser son équipe IA », « Valider les cas d'usage IA »), texte = ce que l'épisode en dit, uniquement des faits dits dans l'épisode ; champs `court_title`, `court`, `court_chapter`, `glyph` de `program[]` (contenu.json), indépendants du `title` / `text` des autres gabarits. Pictogrammes : `users`, `git-compare`, `network`, `shield-check` (Lucide).
- **Lisibilité** (collègue marketing, 02/11/2026 : « difficile à lire » dans le module HubSpot, ≈ 480 px donc texte réduit à ≈ 70 %) : forme blanche presque pleine largeur (`SW` 648, marge noire 16 px), textes ≈ 30 % plus gros (corps 22–23 px, carrés 25 / 18 px, boutons 19 px), gris foncés (aucun gris clair sur blanc), plus d'intro (titre + accroche suffisent), carrés : titre 28 px, texte 21 px, 6 lignes au plus (`BH` 340 ; Arthur, 02/11/2026 : « grossis encore le texte des carrés »). Texte DANS l'image : ne jamais redescendre sous ces tailles ; `apercu_hubspot_480px.png` = simulation du rendu HubSpot.
- Limites connues : texte DANS l'image (réduit sur téléphone : ≈ 0,55x, à tester Gmail / Outlook) ; pas de module HubSpot pour ce gabarit ;
  textes courts à faire relire par Thomas. Test `test_gabarit_mosaique`.

## Point d'entrée utilisateur

Arthur dépose ses fichiers (épisodes, clips de référence, logos, posts) dans `DEPOT/` (non versionné) : les ranger
dans `MARQUES/<marque>/episodes|references|assets|assets/guests/` (voir `DEPOT/README.md`). S'il est vide, regarder
les fichiers récents de `~/Downloads`. Depuis E23, l'équipe livre des **rushs** : 3 caméras 1080p de 13–14 Go
(gros plan invité, plan large, gros plan animateur) + 1 WAV du micro, **déposés dans `DEPOT/`** (Arthur, 09/10/2026 :
« on dépose les rushs MP4 et l'audio dans le dossier depot ») -> `python -m clipper rushes --brand <m> --episode E23
--guest "Prénom Nom" --company X` (voir « Rushs déposés » plus bas). Si des rushs restent sur Dropbox :
`python -m clipper fetch "<lien>"` (jamais via le navigateur : coupure vers 50 min, fichier tronqué gardé sous son nom).

Le skill `.claude/skills/podcast-clips/SKILL.md` décrit le **workflow en 5 étapes** voulu par Arthur (05/10/2026) :
dépôt de l'épisode (4K) → `propose` (~10 passages) → l'humain en choisit 4 + demandes particulières (`pick`,
`find`, `check`) → `build` + **`preview`** (aperçu instantané, retouches par `build --only N`) + `posts` → validation
→ `render` une seule fois → livraison des 4 MP4 et de leurs textes. Ne jamais monter avant le choix humain, ne jamais
rendre avant la validation sur l'aperçu. Schéma : README (seule référence). Délais et « quel fichier modifier » : `docs/FRAMEWORK.md`, sans schéma depuis le
09/10/2026 (Arthur : « ça n'a pas trop de sens de garder ça vu qu'on a déjà le schéma ») ; destiné à l'équipe marketing, qui
installe via « clone … et installe tout ce qu'il faut » dans Claude Code — voir README).

## Installation sur une machine neuve (« installe tout ce qu'il faut »)

1. Cloner le dépôt si ce n'est pas fait, puis lancer le script : Windows `powershell -ExecutionPolicy Bypass -File scripts\setup.ps1`,
   macOS/Linux `bash scripts/setup.sh`. Il installe Python/Node/FFmpeg s'ils manquent (winget / brew), les
   dépendances, crée `.env` et lance `python -m clipper doctor`.
2. Clé Pexels **facultative** (B-roll seulement ; AI Corner n'en utilise pas — le doctor la signale sans bloquer). Si
   une marque a du B-roll : demander la clé (gratuite, pexels.com/api) et la faire coller dans `.env`
   (ne jamais l'écrire dans un fichier versionné ni la demander en clair dans le chat si un gestionnaire
   de secrets est disponible). Sans clé, le B-roll est simplement désactivé (`broll.enabled: false`).
3. La sélection des extraits utilise `claude -p` (l'abonnement Claude Code de l'utilisateur) si aucune
   `ANTHROPIC_API_KEY` n'est définie : vérifier que `claude --version` répond.
4. Relancer `python -m clipper doctor` jusqu'à « Tout est prêt », puis suivre le skill `podcast-clips`.
   Le modèle Whisper (~1,6 Go) se télécharge au premier `transcribe`.

## Commandes

```bash
python -m clipper doctor                # vérifie l'installation
python -m clipper run --brand <slug> --input <fichier-dans-EPISODES/<marque>/<épisode>/rushs/> --guest "…" --company "…" --host-side left|right
python -m clipper transcribe|select|build|posts|render|preview … --brand <slug> --input …   # étapes séparées, cache dans EPISODES/…/travail/
python -m clipper posts --brand <slug> --input … [--episode-url URL] [--guest-role "…"] [--only N] [--force]   # post LinkedIn + description par clip
python -m clipper build|render … --jobs N          # parallélisme (défaut : build.jobs / render.jobs = auto)
python -m clipper propose|pick|find|check … --brand <slug> --input …   # workflow 10 propositions -> 5 choisies (skill)
python -m clipper polish … --only N   # APRÈS pick : tighten -> verify -> fillers -> réactions -> mots-clés -> build -> qa -> aperçu MP4 -> qa
python -m clipper qa … --only N [--render] | --episode   # contrôle qualité (rapport EPISODES/…/travail/qa/), à relancer après tout rendu
python -m clipper fillers … --only N   # retire les « euh » collés aux mots (inclus dans polish)
python -m clipper preview … [--clip all|N] [--stop] [--mp4]   # aperçu (Studio ports 3002+, ou MP4 brouillon --mp4), validé AVANT render
python -m clipper new-brand <slug>   # copie MARQUES/_template
python -m clipper rushes --brand <m> --episode E23 --guest "…" --company "…" [--dry-run] [--host <fichier>]   # rushs de DEPOT/
python -m clipper fetch "<lien Dropbox>" [--dest dossier] [--skip MIC]   # rushs restés sur Dropbox : reprise auto, taille vérifiée
npx hyperframes lint|check|snapshot --at 3,10 --no-end -o <dir>   # dans EPISODES/<marque>/<épisode>/travail/clips/<clip>/<format>/
```

Sous Windows : le package force stdout en UTF-8 (`clipper/__init__.py`) ; dans un script ad hoc,
exporter `PYTHONIOENCODING=utf-8` avant tout `print` contenant des accents ou des flèches.

## Structure

- `MARQUES/<slug>/` : **un dossier par podcasteur/marque** — `brand.yaml` (surcharge de `config/defaults.yaml`),
  `guidelines.md` (brief éditorial injecté tel quel dans le prompt LLM), `posts.md` (brief des posts LinkedIn +
  posts déjà publiés, injecté tel quel dans `clipper/posts.py`), `assets/` (logo, fonts, musique),
  `references/` (clips existants pour caler le style) ; les épisodes sont dans `EPISODES/` (voir « Arborescence »).
- `config/defaults.yaml` : toutes les options, commentées. `config/presets/` : styles de montage.
  Fusion : defaults ← preset ← brand.yaml ← `format_overrides[<format>]`.
- `clipper/` : `transcribe` (faster-whisper) → `select_clips` (Claude) → `analysis` (plans, visages YuNet, locuteur)
  → `reframe` (plan de caméras) → `captions` → `broll` (Pexels) → `compose` (Jinja → HyperFrames) → `posts`
  (Claude : post LinkedIn + description courte par clip, un seul appel pour l'épisode) → `render`.
- `clipper/templates/clip.html.j2` : LA composition HyperFrames. Respecte le contrat du skill `hyperframes-core`
  (voir « Pièges » ci-dessous) ; valider avec `npx hyperframes lint --json` après toute modification.
- `EPISODES/<marque>/<épisode>/travail/` : généré, jamais versionné. `clips.json` est éditable à la main puis `build --only N`.

## Règles produit (demandes explicites d'Arthur — ne pas régresser)

1. **Jamais couper une pensée.** Un extrait commence au début d'une phrase et finit sur une fin de phrase
   complète. Mécanisme : le LLM reçoit le transcript **phrase par phrase avec `[début → fin]`** et doit citer
   `start_text` / `end_text` (mots exacts) ; `select_clips.snap_to_quotes` cale les timecodes sur ces mots,
   prolonge si la fin tombe sur un connecteur, et `_snap` borne la marge audio au silence réellement disponible
   (`tail_silence`) pour ne jamais entendre le début de la phrase suivante. Mieux vaut dépasser `max_duration`
   de quelques secondes (tolérance 12 s) qu'une idée tronquée.
2. **Carte de fin avec CTA** vers l'épisode complet, **actif par défaut sur toutes les marques**
   (`outro.cta` dans defaults.yaml), désactivable par marque via `outro.cta.enabled: false`.
3. Le B-roll ne couvre jamais un visage : `compose._pip_box` cherche un espace libre sur toute la durée de
   l'insert ; sinon l'insert passe en plein écran. En écran partagé, les sous-titres se centrent sur la séparation.
4. Chartes : DLTDC = Montserrat ExtraBold Italic, jaune #FFE14D, typewriter (preset `dynamic`).
   AI Corner = **shorts du monteur AI Partners** (5 shorts de référence dans `MARQUES/ai-corner/references/dust/`,
   demande d'Arthur du 05/10/2026 : « refaire exactement le même montage ») : preset `aip-short` — **barre de
   logos centrée** en haut (`guest_logo.bar`) : logo de l'entreprise invitée (`assets/guests/<entreprise>.svg|png`)
   + logo AI PARTNERS blanc, même hauteur, même ligne, agrandis jusqu'à `bar_max_width` (marges PNG rognées) ; titre-question (`hook_title`) dans une bulle blanche translucide (`hook.style: pill`,
   Fira Sans Condensed Bold, noir) pendant l'accroche (`hook.duration: auto`, 7,5–11,5 s) ; sous-titres blancs
   Arimo Bold (= Arial, embarquée via `fonts.captions_alt`, sinon HyperFrames la remplace par Inter) 68 px + trait
   épaissi 1,6 px + halo sombre marqué (retour de l'équipe, 06/10/2026 : « comme DUST, plus gros, bords ombrés ») sous la bulle, centrés, 1–3 lignes construites mot à mot (`reveal: word`, `reveal_reflow`,
   `word_fade`), même position en écran partagé (`split_center: false`) ; split sans séparateur ; light leak
   aux raccords (`join_transition: leak`) **seulement quand l'angle de caméra change** (Arthur, 08/10/2026 : « les flashs
   lumineux de transition, que quand tu changes d'angle de caméra » : `montage.transition_min_diff` 25, différence
   d'image de part et d'autre du raccord — même caméra 0,5–7, autre caméra ≈ 50 ; même caméra = coupe nette) ; 25–45 s ; pas de B-roll ; + carte de fin de **7 s** (3,5 s jusqu'au 08/10/2026 : « trop rapide, x2 » ; depuis le 09/10 les shorts n'ont plus cette carte intégrée : outro « carte YouTube » ajoutée par `outro`, voir plus bas — la description qui suit vaut pour le teaser) sur l'animation
   officielle AI Partners (`assets/outro_anim.mov`, lignes « montagne » qui se dessinent, recadrée au format et
   accélérée ×1,4 depuis le 08/10 — ×5 sur 2 s puis ×2,9 sur 3,5 s jugés trop rapides : `outro.background: video`, `media.prepare_outro_video`) + logo blanc + CTA **centrés** (`outro.layout: center`, voile radial). Bleu #258AF3,
   **jamais d'italique** — SAUF le mot-clé des sous-titres en serif italique (variante B choisie par l'équipe le 09/10/2026).
   L'ancien style LinkedIn 16:9 (`references/*.mp4`) reste disponible : preset `editorial`.
5. **Clips multi-segments** (`selection.max_segments` > 1) : un clip = accroche + développement + conclusion
   pris à des endroits différents de l'épisode ; `clip["segments"]` (liste ordonnée), `compose` découpe chaque
   segment, les concatène (`media.concat_segments`) et remappe mots/tours de parole/B-roll en temps relatif
   (`abs_to_rel`). `montage.join_transition: cut|flash`.
6. **TROIS textes par short ET pour le teaser** (Arthur, 21/10/2026 : « comme on poste sur plusieurs plateformes » ; revu le 19/11/2026 :
   « pour chaque short et teaser : 1 texte en anglais pour le LinkedIn d'AI Partners, un texte en français pour Insta / YouTube, et un
   texte en français pour le LinkedIn de Thomas, donc comme si Thomas parlait »), `clipper/posts.py`, commande `posts`, lancée par `run`
   (le teaser = `teaser_clip.json`, index 99, mêmes 3 textes, écrits dans ce fichier ; `livraison` les copie dans `5_teaser/`) :
   (1) post LinkedIn de la page AI PARTNERS en ANGLAIS (`linkedin_post`), (2) post LinkedIn de THOMAS en FRANÇAIS (`linkedin_thomas_fr`,
   à la 1re personne de Thomas : accroche, contraste, invité nommé une fois « lors de notre échange », développement, chute, CTA
   « 🎬/🎙️ Retrouvez l'épisode complet ici : <lien> » ; modèle et 5 posts publiés dans `MARQUES/ai-corner/posts.md` ; l'invité et son
   entreprise sont écrits en clair, Thomas les mentionne avec @ en publiant ; il remplace l'ancien `linkedin_post_fr`, « même post en
   français », gardé pour les épisodes déjà livrés), (3) texte INSTAGRAM / TIKTOK / YOUTUBE SHORTS en français (`social_post_fr`) :
   1re ligne = la thèse entre « », paragraphes courts, chute ; aucun emoji, hashtag, lien ni CTA ; le programme ajoute
   LUI-MÊME la fin fixe (présentation d'AI PARTNERS + « Abonnez-vous à la chaîne YouTube AI PARTNERS… notre dernier podcast
   avec <Invité>, <Rôle> chez <Entreprise> » + « Écoutez le podcast complet : <lien YouTube de l'épisode> » en DERNIÈRE ligne,
   cliquable sur YouTube Shorts ; Arthur, 21/10/2026 : « il me faut le lien du podcast YouTube en lien cliquable dans les textes » ;
   `publication.social_fr` de brand.yaml, rôle en français = `--guest-role-fr`, lien = `--episode-url`, mémorisé dans
   `clips.json` (`episode_url`) et repris aux relances ; les deux posts LinkedIn portent le même lien dans leur CTA).
   **JAMAIS de tiret cadratin** dans aucun des trois (`llm._no_dash` + `posts.check_texts`). La chute reformule le clip, elle
   n'invente ni définition ni morale. `check_texts` contrôle : 3 textes présents, tirets, hashtags, langue de chaque texte,
   lien de l'épisode, format du texte réseaux ; `livraison` range chaque short dans son SOUS-DOSSIER `LIVRABLES/2_shorts/short_N/` (Arthur, 21/10/2026 : « pour que ce
   soit structuré ») avec la vidéo et `short_N_linkedin_FR.txt`, `_linkedin_EN.txt`, `_instagram_tiktok_youtube_FR.txt` (à coller tels quels) ; depuis le 19/11/2026 : `short_N_linkedin_thomas_FR.txt`, `short_N_linkedin_AIPARTNERS_EN.txt`, `short_N_instagram_tiktok_youtube_FR.txt`, et `5_teaser/teaser_<…>.txt`. Test `test_textes_de_publication`. Chaque post est rédigé dans le ton de
   `MARQUES/<slug>/posts.md` (règles + posts réellement publiés par la marque, à ne jamais recopier), porte l'idée
   du clip, n'invente rien qui ne soit dans la transcription de l'extrait. AI Corner : **méthode « post d'un short »**
   déduite des 4 posts publiés pour les shorts Dust (accroche-thèse en 1 ligne — citation, constat ou question —,
   contraste, invité « Prénom Nom, Rôle at Entreprise », développement concret, chute en 1 ligne, CTA 🎬/🎙️ + lien) ;
   anglais, voix de la page AI Partners, sans hashtags. Les formats « nouvel épisode / preview » seulement sur demande. Sortie : `EPISODES/…/travail/posts/clip_NN_<titre>.md` + champs
   `linkedin_post` / `linkedin_post_fr` / `social_post_fr` dans `clips.json` (l'ancien `short_description` à hashtags n'existe plus) + `summary.md`.

   **Post LinkedIn AI PARTNERS du TEASER = annonce du nouvel épisode** (Arthur, 02/12/2026 : « pour le post LinkedIn du teaser il faut une forme différente, genre pour Coty c'était comme ça ») : « New AI Corner episode with <Entreprise> is now live 🎙️ », 2–3 phrases de tension, « In this new episode, Thomas Spitz sits down with… », « We cover: » + 6 puces ▪️ (une par grand thème, avec un fait dit dans l'épisode), « The core idea: … », CTA « 👉 Watch the full episode… Links in the comments 👇 » ; ≈ 300 mots ; modèle (Coty) dans `MARQUES/ai-corner/posts.md` § « Post LinkedIn AI PARTNERS du TEASER ». Rédigé à la main pour E24 (les puces couvrent tout l'épisode : `posts` ne voit que la transcription du teaser, à compléter avec les chapitres et la newsletter).

   **Post LinkedIn de THOMAS du TEASER = annonce de l'épisode à la 1re personne** (Arthur, 08/12/2026 : « pour le texte de Thomas Spitz pour les teasers, tu mets sous cette forme, je te donne deux exemples, et retiens dans le framework ») : accroche en deux temps (« Donner accès à l'IA, c'est facile. La faire produire de la valeur, beaucoup moins. »), tension avec un fait de l'épisode, « J'ai eu le plaisir de recevoir <Invité>, <Rôle> chez <Entreprise>, dans le nouvel épisode d'AI Corner, pour… », les thèmes de TOUT l'épisode en une phrase « A, B, C… », « Ce que je retiens de notre échange : … », « Merci <Prénom> pour… ! » (tutoiement), « Épisode complet sur la chaîne YouTube AI PARTNERS, Spotify et Ausha. Liens en commentaire 👇 » SANS URL ; 180 à 250 mots ; modèles (Coty E23, Mendo E22) dans `MARQUES/ai-corner/posts.md` § « Post LinkedIn de Thomas du TEASER ». `posts` donne au modèle les chapitres (`episode/description_youtube.md`) et les 4 points du mail (`newsletter/contenu.json`) pour le teaser (`posts._episode_context`) ; `check_texts` n'exige plus l'URL dans les posts LinkedIn du teaser et vérifie la forme (« plaisir de recevoir », aucune URL). E24 réécrit à la main dans ce format (ancienne version gardée dans `teaser_clip.json` -> `linkedin_thomas_fr_v1`). Test dans `test_textes_de_publication`.

   **Dossier `6_pour_validation_invite/` de LIVRABLES** (Arthur, 02/12/2026 : « un 6e dossier avec tous les éléments à envoyer à l'invité pour qu'ils checkent que tout est bon ; classe bien avec des noms compréhensibles pour l'invité ») : `livraison._guest_folder` y range `1_Episode_complet/` (épisode + miniature), `2_Teaser/`, `3_Shorts/` (vidéos avec outro), `4_Posts_de_communication/` (UN seul `Communication_AI_Corner_E<n>.docx` au format du Google Doc « Communication AI Corner » de l'équipe : titre, date de sortie, liens YouTube / Ausha / Spotify, puis post de l'entreprise invitée EN, post de l'invité FR, post AI PARTNERS EN, post de Thomas FR ; ni .txt par post ni lisez-moi, Arthur, 02/12/2026). Les vidéos sont des liens durs (aucune place en plus). Nouveaux textes du teaser : `linkedin_company_en` et `linkedin_guest_fr` (`posts.TEASER_GUEST_KEYS`, modèles dans `posts.md`) ; date et liens de sortie dans `clips.json` -> `release` {date, youtube, ausha, spotify}. Sur le Drive, l'équipe partage le lien de ce dossier à l'invité.

## Titre de l'épisode : `titles` (Arthur, 09/10/2026 : « l'équipe m'a retourné que les titres n'étaient pas ouf ; réfléchis à un
process pour les rendre mieux, et une étape où quelqu'un du marketing valide un titre parmi 5 propositions »)

- **Cause** : le titre YouTube sortait du prompt de dérushage (`"youtube_title": "<titre YouTube>"`, aucun brief) et la vignette
  avait son propre générateur ; E23 : `IA en entreprise chez Coty : 3000 agents, Microsoft Copilot et la vraie transformation`
  (liste de mots-clés, pas de préfixe) et des vignettes qui énonçaient des faits internes (« Chez Coty il y a 3000 agents »).
- **Un seul générateur** (`clipper/titles.py`, brief `MARQUES/ai-corner/titles.md` = relevé des 16 titres publiés E06–E21,
  captures d'Arthur) : format YouTube `AI Corner E<n> | <titre>` (sans nom d'invité depuis E16) ; vignette = le MÊME titre en 2
  lignes ≤ 34 caractères, bandeau sur la ligne du sujet (2e ligne dans 12 cas sur 16) ; 5 formules (`comment`, `tension`,
  `promesse`, `enjeu`, `constat`) ; le titre pose LA question du spectateur, l'invité est la preuve ; ton sobre.
- **Process** : `python -m clipper titles --brand <m> --input <E>.mp4` (après `transcribe`, en parallèle de `propose`) :
  Claude Opus écrit ~12 candidats avec `evidence` (horodatage + citation EXACTE de l'épisode) -> `check` : 2 lignes ≤ 34
  (échec > 40), titre complet ≤ 80 (échec > 95), chiffres et noms propres présents dans la transcription, citation retrouvée
  d'un seul tenant (`find_evidence`), aucun nom d'invité, aucun mot sensationnel, pas de copie (> 0,85) d'un titre publié ni
  d'un titre refusé (rubrique « À éviter » de titles.md, lue par `refused`) ; ATTENTION : proche (> 0,72), deux-points,
  aucun mot du métier -> jury (Claude, sans transcription) : 5 titres, ≥ 4 formules, une phrase d'explication pour
  l'équipe -> `titres/propositions.md` (les 5 titres en TEXTE, justification, passage à l'horodatage, contrôles) et
  `propositions.json`. Planche des titres posés sur des vignettes : facultative (`titles --planche`), plus dans le process.
- **Enchaînement voulu par Arthur (09/10/2026)** : « Claude propose 5 titres en textuel, l'équipe en choisit un, et ensuite
  seulement Claude crée les miniatures avec le bon titre » : l'agent propose 5 titres -> l'équipe marketing en choisit un -> Claude
  fait les miniatures avec ce titre, en planche numérotée -> l'équipe choisit sa miniature préférée (`thumbnail --pick N` ->
  `miniatures/miniature_finale.jpg` + `_HD.png` + `miniature_choisie.json`) = le livrable à téléverser sur YouTube.
- **Validation par l'équipe marketing** : `titles --pick N [--lines "l1 | *l2"] [--youtube "…"] [--by Prénom] [--note "…"]` ->
  `titres/titre_valide.json` (avec les propositions écartées et la remarque : matière pour compléter titles.md) ; la
  description YouTube (`episode_title`, `episode-plan`) reprend ce titre ; **`thumbnail` refuse de tourner sans titre
  validé** (`--title "l1 | l2"` pour passer outre) et ne génère plus de titres : ses variantes ne diffèrent que par les photos.
- Les contrôles attrapent les règles dures, pas le style : « Pourquoi Coty a / 10 fois le même agent ? » (refusé) est bloqué
  seulement parce qu'il figure dans « À éviter ». Le style repose sur le brief, le jury et la validation humaine.
- `titles --import-file x.json` : titres déjà écrits (même format que `candidates`) contrôlés et présentés sans appeler
  Claude (limite d'abonnement atteinte le 09/10 : propositions E23 écrites dans la session à partir de la transcription).
- Chaque remarque de l'équipe sur un titre -> ligne dans « À éviter » ou règle dans titles.md (puis noter ici).

## Carrousels LinkedIn : `carousel` (Arthur, 12/10/2026 : « créer des carrousels LinkedIn à partir des podcasts, pour donner de
la valeur à la commu qui nous suit, et sur la dernière slide un call to action pour inciter les gens à bosser avec nous »)

- Choix d'Arthur : Claude propose l'angle (3 propositions, l'équipe choisit), en FRANÇAIS, CTA « réserver un échange »
  (`carousel.cta` de brand.yaml, URL `weareaipartners.com` À CONFIRMER), 3 styles testés sur E23 puis l'équipe garde le sien.
- Références : dossier Drive « Design » de l'équipe marketing (charte AI Partners, modèles Canva « Use case Carousel » —
  couverture bleue avec le « A » en verre, slides navy à cartes blanches, CTA final — et « Carousel GEO », 1200×1500).
- `clipper/carousel.py` + brief `MARQUES/ai-corner/carousel.md` (injecté tel quel) : `carousel` -> 3 angles (`angles.md`,
  citations retrouvées par `titles.find_evidence`, orateurs d'après `work/diarized_words.json`) -> `--pick N [--note]` ->
  Claude Opus rédige 6–8 slides (cover, intro, point, stat, quote, recap) + le post -> `check_slides` (citation affichée
  retrouvée ≥ 90 % mot pour mot, chiffres présents dans la transcription, titre ≤ 60 car., texte ≤ 35 mots) -> rendu :
  UNE page HTML (toutes les slides empilées, Metropolis, logo SVG recoloré, `outro_bg.png` = motif montagne, photo
  détourée de l'invité reprise des miniatures) -> Chrome `--screenshot` (fenêtre 1080 × 1350·n, `--virtual-time-budget`
  pour les polices) -> découpe en PNG -> PDF. `--render` refait le rendu depuis `contenu.json` ; `--final STYLE` ->
  `carrousel/final/`. Styles : `usecase` (A), `lignes` (B), `portrait` (C), `mix`.
- **Choix d'Arthur sur E23 (12/10/2026)** : style `mix` = couverture du C (photo détourée de l'invité sur dégradé bleu,
  titre à gauche, encart logo + invité) + slides du A (navy, cartes blanches) — `carousel.style: mix`, seul style rendu
  désormais. Couverture : la promesse claire (« Coty : la méthode en [[5 étapes]] pour adopter l'IA »), PAS une
  accroche choc (proposées : « 3 000 agents IA. Dont 10 qui font la même chose. »… -> « en vrai le titre de base était
  bien »). CTA : « Vos équipes testent l'IA. Et après ? » / « Passons de l'expérimentation à l'impact : 30 minutes pour
  en parler. » (`carousel.cta`).
- **Lien de réservation = dans le post, pas dans le PDF** (Arthur, 12/10/2026 : « mets le lien dans le post », agenda
  Google de Thomas) : LinkedIn affiche les pages d'un carrousel (document PDF) comme des images, aucun lien n'y est
  cliquable. La dernière slide dit « Réserver un échange » + « Lien dans le post 👇 » (`cta.note`) ; `post_text` ajoute
  `cta.post_line` avec `cta.booking_url` à la fin du post rédigé par Claude (3 à 5 lignes qui présentent le carrousel) ;
  sortie `carrousel/post_linkedin.md` ; contrôle : post vide = ÉCHEC, post sans lien = ATTENTION.
- **FORMAT STANDARD DU CARROUSEL DE PODCAST (Arthur, 16/11/2026 : « l'équipe a bien aimé cette version, donc à partir de maintenant jusqu'à nouvel ordre, quand je te demanderai de faire un carrousel de podcast tu feras dans ce style et cette forme-là, analyse comment tu as fait pour définir les règles et bonnes pratiques »)** : le carrousel E23 Coty est le modèle de tous les suivants. Règles, historique des retours et bonnes pratiques : [docs/CARROUSEL_STANDARD.md](docs/CARROUSEL_STANDARD.md) ; brief injecté dans Claude : `MARQUES/ai-corner/carousel.md` ; `SLIDES_PROMPT` (carousel.py) décrit la structure et reçoit la newsletter, les pictogrammes et logos disponibles ; `check_slides` contrôle le format (pas de récap, « À retenir », schéma valide, icônes et logos existants, citation entière, libellé de la citation) ; CTA = titre YouTube validé par défaut ; le post reçoit automatiquement « 🎙️ L'épisode complet : <lien> » puis la réservation ; référence : `MARQUES/ai-corner/references/carrousel_E23/`. Test `test_format_standard_du_carrousel`.
- **Un carrousel de podcast parle du CONTENU de l'épisode, jamais de la machine** (Arthur, 16/11/2026 : « il faut parler du podcast de Coty, ça n'a rien à voir avec le montage Claude, reprends les éléments de contenu du podcast, ceux de la newsletter par exemple, et fais le carrousel avec ») : un essai « comment on a automatisé le podcast avec Claude » a été refusé. Source = `newsletter/contenu.json` (thème, accroche, 4 points du programme, chiffre) + ses `evidence` ; une slide par point (titre = le point, corps = ce que l'épisode en dit, citation exacte), un chiffre, une citation forte, puis le CTA. Les contrôles de `check_slides` restent actifs (citations retrouvées dans la transcription, chiffres présents). Le CTA peut être surchargé par carrousel (`"cta": {"episode": "…titre validé…"}`), `"decor": false` retire le grand « A » en filigrane, une slide `quote` accepte un `"label"` de contexte ; `"source": "framework"` (contrôles d'évidence sautés) existe mais ne sert que pour un sujet hors épisode. `--slides-file x.json` rend un contenu écrit à la main. `portraits()` reprend les photos déjà détourées sans relire les rushs. Ancienne version (12/10, numérotée E22) et essai « machine » archivés dans `archives/carrousel_v1_12-10/`.
- **Fond bleu foncé partout, plus de bleu clair** (Arthur, 16/11/2026 : « pour la première page et la dernière, mets le fond bleu foncé comme sur les autres, on n'utilise plus le bleu clair dans notre charte graphique ») : dans le style `mix`, la couverture et la slide finale ont le même dégradé bleu nuit que les slides intérieures (`MIX_COVER` : `.slide.cover, .slide.cta`), mot en évidence sur fond bleu `#258AF3`. Vaut pour tous les carrousels suivants.
- **Améliorations du carrousel E23 (Arthur, 16/11/2026 : « applique tous les points », sauf le récapitulatif)** : la slide « contexte » (qui redisait le titre) est remplacée par le chiffre en accroche (slide 2, `stat` centrée) ; chaque point a un « À RETENIR » (champ `takeaway`, une phrase tirée de ce que dit l'invité, dans la carte blanche sous un filet ; le numéro carré disparaît alors, « Idée n » le porte) ; les citations sous les points sont des phrases COMPLÈTES et fortes (avec `[…]` pour couper), plus des fragments ; la dernière slide montre la MINIATURE choisie avec le titre de l'épisode (`miniatures/miniature_finale.jpg`, `cta.thumbnail: false` pour la retirer) ; libellé du chiffre simple (« 3 000+ agents IA chez Coty »). Pas de slide récapitulatif (refusé).
- **Carrousel visuel : un schéma par point** (Arthur, 16/11/2026 : « imager schématiquement, mets aussi des logos Copilot, le but c'est que ce soit très visuel pour le lecteur ») : champ `visual` d'une slide `point` / `stat` (`carousel._visual_html`) : `flow` (étapes reliées par des flèches, pictogrammes Lucide : `nodes` [{icon, label, sub, logo}]), `stairs` (marches de plus en plus hautes, ex. l'écosystème Copilot Chat -> Licence -> Studio -> Azure Foundry), `hub` (équipe centrale et relais, Hub & Spoke), `agents` (rangée de robots, chiffre-clé) ; une slide `quote` accepte `"icon"`. Pictogrammes = `assets/icons/lucide_<nom>.svg` (ISC) ou `EXTRA_ICONS` (monitor, bot) ; un schéma ne montre QUE ce que l'épisode dit (rien d'inventé : pas de nom de fonction non cité). Logos de marque (Copilot, Azure…) : jamais tracés à la main, seulement les fichiers déposés dans `assets/logos/<nom>.svg|png` (champ `logo` d'un nœud ou d'une marche ; source et date dans `assets/logos/SOURCES.md`), à ne télécharger qu'avec l'accord d'Arthur. Logos de la slide « Choisir Microsoft Copilot » (une pastille blanche par marche, 16/11/2026, sources dans `assets/logos/SOURCES.md`) : Copilot (Wikimedia Commons ; Simple Icons ne l'a pas) pour Copilot Chat et la licence, Copilot Studio (pack officiel « Power Platform icons »), Azure AI Foundry (pack officiel « Azure Architecture Icons »). Logo Copilot : sur la slide « Choisir Microsoft Copilot », pas sur la slide des 3 000 agents (l'épisode ne dit pas que ce sont des agents Copilot : ne pas suggérer ce que l'invité n'a pas dit). Pièges : une classe CSS de slide ne doit jamais porter le nom d'un composant (`vis` écrasait la hauteur de la slide -> `hasvis`).
- **Le moins possible de bleu clair, textes aérés** (Arthur, 16/11/2026 : « mets le moins possible le bleu clair, et ajuste les textes dans les cadres, des fois c'est un peu trop serré ») : dans le style `mix`, plus de `#258AF3` ni de bleus pastel : accents en bleu nuit `#24317F` (mots clés des cartes en gras, « À RETENIR », citations, chiffre), blanc pour les mots clés sur fond sombre (titres, couverture et CTA : mot en évidence en pavé blanc à texte nuit), gris-blanc translucide pour le secondaire (« Idée n », numéros de page), marches du schéma en dégradé de bleus nuit, pastilles grises-bleutées `#ECEEF8`. Les logos de marque gardent leurs couleurs. Respiration : marges des cartes à schéma agrandies (`.slide.hasvis`), corps 36 px, boîte de citation plus haute, vide entre le schéma et le texte.
- **Majuscule en tête de toute citation affichée** (Arthur, 16/11/2026 : « sur les citations, mets une majuscule au début de la phrase ») : `carousel._cap` met en majuscule la première lettre des citations des slides (encadré sous le texte, slide `quote`), même quand la citation commence en milieu de phrase de l'épisode.
- **Carrousel traduit en anglais** (Arthur, 30/11/2026 : « traduis en anglais le dernier carrousel de Coty ») : `"lang": "en"` dans le contenu -> textes fixes du gabarit en anglais (`carousel.LABELS` : SWIPE, Idea n, Takeaway, Watch on YouTube…) ; les textes de la slide finale (titre, bouton, mention du lien, épisode « (in French) ») sont donnés dans le `cta` du contenu, puisque `carousel.cta` de brand.yaml est en français. E23 : `carrousel/contenu_en.json`, rendu dans `carrousel/en/` (`render(..., out_root=…/en)`), livrable `carrousel/en/final/` (PDF + post anglais) ; la version française n'est pas touchée. Les citations traduites ne passent plus par `check_slides` (elles ne sont plus mot pour mot dans la transcription) : à relire.
- Pièges du rendu (09–12/10) : un titre aligné en bas par flexbox déborde VERS LE HAUT sans que `scrollHeight` le voie
  -> le texte est dans un `<span>` mesuré par le script d'ajustement (`FIT_JS`, police réduite jusqu'à 50 %, cadre
  rouge `.overflow` si ça ne tient toujours pas) ; un élément en `position: absolute` (motif, photo) passe DEVANT le texte
  -> `:where(.slide > *) { position: relative; z-index: 2 }` ; jamais le même nom de classe pour une slide et un élément
  (`.recap` écrasait la slide récapitulatif à 760 px de haut).

## Miniatures des shorts (Arthur, 19/11/2026 : « par défaut la plateforme prend la première image du short comme miniature, c'est mauvais des fois »)

- Essai `clipper/lab_miniatures_shorts.py` (pas encore branché sur le pipeline) : `python -m clipper.lab_miniatures_shorts --final` -> `travail/miniatures_shorts/short_N_miniature.png` (1080 × 1920) + `planche_miniatures.jpg`. Design **E retenu** : image du short floutée, voile sombre, logo AI Partners en haut, thème du short en capitales Metropolis Bold avec le mot-clé en Lora italique jaune (style des sous-titres), en bas « EXTRAIT DU PODCAST AI CORNER AVEC » + logo de l'entreprise invitée. Texte gardé dans la zone sûre centrale (grille Instagram recadrée en 3:4, boutons TikTok en bas à droite).
- **À faire pour tous les prochains podcasts** (Arthur, 19/11/2026 : « retiens pour les prochains podcasts de faire ce format-là et de l'intégrer directement en première image des shorts ; pas besoin de le faire maintenant ») : chaque short livré a sa miniature au design E ET cette miniature collée en toute première image de la vidéo (2 images à 24 i/s, son décalé d'autant) avant la livraison, puisque les plateformes prennent la 1re image par défaut ; `short_N_miniature.png` livrée aussi dans `LIVRABLES/2_shorts/short_N/`. À brancher dans le pipeline au prochain épisode (étape `outro`, qui fabrique déjà `livrables/`, puis `livraison`) ; mot-clé jaune = mot-clé du clip présent dans le titre, le plus à droite (à égalité, le plus court).
- **BRANCHÉ le 02/12/2026 (E24, Arthur : « t'as bien mis l'image en premier frame de chaque short ? », oubli corrigé)** : `python -m clipper.lab_miniatures_shorts --episode E<n> --final` (cas général : un short par clip, fond = image du rendu sans outro, mot-clé jaune = `thumb_keyword` du clip sinon mot-clé du clip présent en MOT ENTIER dans le titre, le plus à droite ; guillemets et « : ? ! » avec espace insécable) -> `travail/miniatures_shorts/short_N_miniature.png` ; puis `outro` colle automatiquement cette miniature en 2 premières images de chaque short (`short_outro.prepend_cover`, son décalé d'autant) et le signale dans son rapport (« PAS de miniature en 1re image » sinon) ; `livraison` copie `short_N_miniature.png` dans `2_shorts/short_N/` et signale un short sans miniature. ORDRE pour chaque épisode : miniatures de shorts AVANT `outro`.
- **Logo de l'invité TOUJOURS dans la couleur officielle de son site** (Arthur, 19/11/2026 : « à chaque fois, il faut que tu mettes le logo dans la couleur officielle de leur website ») : variante `assets/guests/<nom>_on_light.svg|png` (couleur relevée sur le site de l'entreprise, ex. Coty bleu marine `#002554`), posée sur une pastille blanche pour rester lisible ; à créer pour chaque nouvel invité. Vaut pour tout visuel où paraît le logo de l'invité.

## Article de blog GEO, toujours en FRANÇAIS ET en ANGLAIS (Arthur, 08/12/2026 : « rajoute la création d'article dans le workflow général, et on supprimera ensuite le skill pour ne pas faire un doublon. Il faut qu'à chaque fois, ce soit un article en français et en anglais »)

- 6e colonne du process (skill `podcast-clips`, § « Article de blog GEO » ; schéma `docs/v2/process.js`, process `article`). Méthode = copie
  du skill `podcast-to-article:podcast-transcript-article` (à supprimer par Arthur) dans `MARQUES/ai-corner/article.md`, avec les règles du
  dépôt en tête ; modèles `MARQUES/ai-corner/references/article_E23_coty.md` (publié) et E24 (`EPISODES/ai-corner/E24_shana-inch_elevenlabs/travail/article/`).
- Pas de commande du CLI : Claude écrit dans `travail/article/` : `plan.md` (mots-clés, carte des thèmes, 7 H2 en questions, échanges Thomas /
  invité, FAQ) -> **validation de l'équipe** -> `article_FR.md` + `article_EN.md` (chacun écrit dans sa langue, même structure) + vérification des
  faits (transcription = seule source) -> `paquet_publication.md` -> brouillon Webflow (collection Blog `69dd73b0c6885044642d76a0`, EN en langue
  principale, variante FR `6a1bafec5999bd42268aed01`, `isDraft: true`, jamais publié par Claude) -> l'équipe ajoute image, liens des shorts, date,
  accord de l'invité sur ses chiffres, et publie.
- `livraison` copie les deux articles et le paquet dans `LIVRABLES/7_article_blog/` ; une seule langue = ⚠️ dans `LISEZMOI.md`.
- **Couverture de l'article FR ET EN, posée sur Webflow** (Arthur, 09/12/2026 : « je veux bien que tu crées à chaque fois l'image et que tu la mettes sur Webflow ; refais ce modèle depuis le dépôt » ; consigne de Mohamed : modèle Canva « AI PARTNERS - ARTICLE TEMPLATE », titre de l'article, vérifier qu'il tient, 1920 × 1080, WebP, `main-image-image-field` avec le titre en texte alternatif, statut brouillon inchangé, site jamais publié) : `python -m clipper.article_cover --episode E<n>` (~30 s). Le modèle est refait dans le dépôt, sans Canva : fond `MARQUES/ai-corner/assets/article/fond_couverture_article.png` reconstitué à partir des 34 couvertures déjà publiées (médiane image par image, le titre changeant de l'une à l'autre), titre Inter (`assets/fonts/Inter-VF.ttf`, OFL) graisse 680, espacement -0,025 em, corps 110 px au plus, interligne 0,97, centre du bloc à y = 521 : calé au pixel près sur la couverture Coty (bloc 144-1781 × 427-636 contre 141-1782 × 427-634). Titre = H1 sans l'année, ou ligne « | Titre de couverture | fr | en | » du paquet ; 3 lignes au plus, sinon refusé ; contrôle qu'aucun pixel du titre ne sort de sa zone. Écrit DIRECTEMENT en WebP (`travail/article/couverture/<slug>-fr.webp`, `-en.webp`, comme sur le blog), plus de JPG ni de conversion CloudConvert / Zapier. Webflow : asset téléversé (site `69d53d7c1e7873f5826e25e7`, pas l'identifiant du CDN), champ de chaque langue, texte alternatif « <titre> - AI Partners » (`couverture/alt.txt`). `livraison` copie les deux WebP dans `7_article_blog/` (⚠️ s'il en manque). E24 posé le 09/12/2026. Test `test_couverture_d_article_fr_et_en`.

## Mail podcast de Thomas : `newsletter` (idée de Thomas, 08/10/2026 ; Arthur, 12/10/2026 : « rajoute un 5e workflow, une
newsletter dans ce style-là : un mail qui part direct de la part du founder »)

- Thomas : « la NL part d'AI Partners mais le mail podcast part de moi ; ça valoriserait bien le podcast ». Modèle : mail
  « Nostra #3 » d'On Train (Mailjet) : bandeau, photo + nom de l'invité + phrase-thème, accroche, « j'ai le plaisir
  d'accueillir… », bouton « Écouter l'épisode », « Au programme de cet épisode » (4 points en gras), miniature YouTube.
- Choix d'Arthur : mail MIS EN PAGE, vouvoiement, contenu de base (invité + programme + YouTube), outil d'envoi pas encore
  choisi -> HTML d'e-mail universel (tableaux, styles en ligne, 600 px, Helvetica/Arial : aucune police web dans un mail)
  + `images/` à téléverser dans l'outil (un mail ne peut pas contenir d'images locales) + `email.txt` + `objet.txt`.
- `clipper/newsletter.py` + brief `MARQUES/ai-corner/newsletter.md` + section `newsletter:` de brand.yaml. Entrées : la
  transcription (qui parle), les chapitres (`episode/description_youtube.md`), le titre validé et la miniature choisie
  (provisoires sinon : signalé), la photo détourée de l'invité (`carousel.portraits`). Bandeau rendu par Chrome
  (`outro_bg.png` en `mix-blend-mode: screen` : son fond est noir). `--final` exige lien YouTube + titre + miniature.

- **Gabarits du mail** (Arthur, 14/10/2026 : « améliorer le template des mails, plus dans la charte, plus de bleu foncé, propose-moi
  plusieurs templates ») : `clipper/newsletter_templates.py` — `classique` (l'ancien), `nuit` (tout en bleu nuit), `heros`
  (grande image bleue + photo de l'invité, comme la couverture des carrousels), `editorial` (titre XL, bande bleu foncé du
  bouton, programme numéroté), `vedette` (miniature YouTube en tête, programme en 4 cartes). `newsletter --render --template
  all` les rend tous avec le contenu réel (`apercu_<nom>.png`, `planche_gabarits.png`, sans toucher à `email.html`) ;
  `--template <nom> --render` en fixe un ; `newsletter.template` de brand.yaml = défaut. Contraintes e-mail : tableaux, styles
  en ligne, `bgcolor`, 600 px, Helvetica/Arial pour le TEXTE (Metropolis seulement dans les images : bandeau, héros), pas
  d'italique ; marqueurs `<!--HELLO-->` et `<!--FOOT-->` remplacés à l'envoi par `send_ready` (« Bonjour {{prenom}} », « Se
  désinscrire ») : tout nouveau gabarit les garde ; `send_ready` ne publie que les images utilisées par le gabarit choisi.
  **Thomas en haut** (Arthur, 14/10/2026 : « comme le mail part de Thomas, les gens vont lire s'ils voient Thomas au début ; il faut le
  mettre en haut aussi, avec l'invité ») : variantes du style `vedette` — `duo` (image Thomas + invité face à face), `ronds`
  (deux photos rondes puis miniature), `lettre` (le mail s'ouvre sur Thomas et son mot), `duo_nuit` ; `--template variantes` ->
  `planche_variantes.png`. Photos : `carousel.portraits` (cutouts `host` / `guest`, Thomas regarde à droite, l'invité à gauche).
  **Largeur 680 px** (Arthur, 14/10/2026 : « élargir un peu l'affichage » après le test Gmail) pour tous les gabarits de `newsletter_templates.py` (images sources de 1200 px, `max-width:100%` : le téléphone n'est pas touché ; l'estimation de hauteur des cartes en dépend). **D1 « Duo » retenu** (Arthur, 14/10/2026 : « on part sur la D1 ») : `newsletter.template: duo` ; en-tête agrandi « AI Corner by [logo AI Partners] » (`entete.png`), bandeau du bas « Écoutez AI Corner sur votre plateforme préférée » avec logos cliquables YouTube / Spotify / Ausha (`newsletter.platforms` de brand.yaml : liens vers l'ÉMISSION, jamais vers un épisode, pour ne pas avoir à les redonner : la page de l'émission montre le dernier épisode en tête ; le bouton principal garde le lien YouTube exact de l'épisode). Logos officiels dans `assets/platforms/` (YouTube et Spotify = Simple Icons `<nom>.svg`, Ausha = `ausha_favicon.png` du site), rendus en simples logos en couleur sur tuile blanche, SANS texte (Arthur, 14/10/2026 : « les gens reconnaissent les logos ») ; Ausha = `ausha.svg` redessiné à la main (le favicon du site est flou) ; image du haut = la miniature du bas SANS bouton play (`miniature_sans_play.jpg`) ; cartes du programme = cellules d'une même ligne (hauteur égale partout : ne pas remettre de tableau dans la cellule). **Lien YouTube = la playlist de l'émission par défaut** (Arthur, 14/10/2026 : « pour YouTube, le lien vers la playlist, comme ça on n'a pas à donner le lien de l'épisode à chaque fois ») : bouton, miniature et `email.txt` l'utilisent tant que `--youtube-url` n'est pas donné ; `--final` ne l'exige plus.

- **Pièges du mail** (14/10/2026) : sur téléphone, des cellules `<td>` passées en `display:block` débordaient du cadre et gardaient
  leur hauteur fixe -> les cartes du programme sont des `<div style="display:inline-block">` (classe `.card` : bloc pleine largeur,
  hauteur auto, sous 600 px) ; `.col` a `box-sizing:border-box`. Hauteur commune des 4 cartes = estimation du texte le plus long
  (`border-box`, rembourrage compris). Aperçu local d'un fichier HTML dans le navigateur de l'app : les requêtes @media ne
  s'appliquent PAS (page « data: ») ; tester la version publiée sur GitHub Pages avec la fenêtre mobile (375 px). Un connecteur n8n
  qui renvoie « erreur » peut quand même avoir lancé l'envoi : relire les exécutions avant de relancer. Épisode déjà publié
  (E22 Mendo, 14/10/2026) : `newsletter --number E22 --guest … --company … --role …` + miniature de l'équipe déjà en place.

## Relecture critique sans contexte : `review` (Arthur, 12/10/2026 : « un sous-agent qui n'a pas le contexte de la
conversation principale, pour un regard neuf et plus critique ; un modèle assez performant » puis « attention à la
consommation de tokens »)

- `qa` (code) MESURE ; `review` (Claude Opus, `review.model`) JUGE ce qui demande un œil, juste avant de montrer un livrable
  à l'équipe : sens, cadrage, lisibilité, fidélité à l'épisode, règles validées (`config/review_checklist.md`, une section
  par type : seule la section utile est envoyée). Il ne voit ni n'entend la vidéo : planche d'images, « ce qu'on entend »,
  rapport `qa`, passages exacts de l'épisode. Défaut sans « où » ni règle = écarté ; ÉCHEC -> boucle « à corriger ».
- Test sur le carrousel E23 : sans les passages de l'épisode, le relecteur prenait des citations vérifiées et des faits dits
  ailleurs (« 3 000 agents » à 34:04, « contrat avec Microsoft ») pour des inventions -> `_passages` fournit l'extrait exact
  autour de chaque preuve, citation, chiffre et expression entre « ». Défauts réels trouvés : « 1 000 licences » au lieu de
  « près de 1 000 », « GLISSEZ » illisible sur la chemise blanche, « 5 étapes dans l'ordre » alors que l'invité décrit des
  chantiers en parallèle, « marché par marché » non dit.
- **Coût des appels à `claude -p`** (12/10/2026) : une relecture a chargé ~670 000 tokens (6,8 $) et épuisé la limite de
  l'abonnement — le CLI embarquait les serveurs MCP, plugins, skills et le prompt système de Claude Code de l'utilisateur.
  `llm._ask_claude_cli` lance désormais `claude -p` avec `--strict-mcp-config --mcp-config {"mcpServers":{}}
  --disable-slash-commands --setting-sources local --system-prompt-file` (notre consigne comme prompt système) ; chaque appel
  affiche ses tokens et son coût et les ajoute à `cache/llm_usage.csv` (alerte > 150 000 tokens d'entrée).

## Outro des shorts : `outro` (Arthur, 09/10/2026 : « pour les shorts, mettre en outro la première des 4 outros en motion design,
call to action avec la miniature ; on peut monter les shorts en parallèle, mais pour créer l'outro et la rajouter à la fin des
shorts il faut que la miniature soit validée »)

- Design = **variante A** du test du 09/10 (`EPISODES/…/travail/motion_design/outro_short/`, 4 variantes A–D faites par une autre
  session) : animation AI Partners, logo, « L'ÉPISODE COMPLET », la miniature en carte YouTube (bouton lecture, barre de
  progression), flèche, bouton « Regarder l'épisode — lien en description » ; 7 s, 1080×1920, 30 i/s. Le test utilisait
  une ancienne miniature : `clipper/short_outro.py` prend la miniature CHOISIE (`miniatures/miniature_finale.jpg`). **Pas de
  durée d'épisode** sur la carte (Arthur, 09/10/2026 : « enlève la durée, c'est pas important, ça enlève une dépendance ») :
  l'outro ne dépend que de la miniature, pas du montage de l'épisode.
- **Dépendances** : les shorts 9:16 se montent, se valident et se rendent SANS carte de fin (`format_overrides.9x16.outro.
  enabled: false` ; le teaser 16:9 garde sa fin logo). `python -m clipper outro --brand <m> --input <E>.mp4 [--only N]`
  refuse tant que `thumbnail --pick` n'a pas eu lieu ; sinon il rend l'outro UNE fois (HyperFrames, ~2 min 40, refaite si la
  miniature ou le texte changent) et la colle à chaque short rendu -> `livrables/clip_NN_…_9x16.mp4` (dernière image
  tenue 0,4 s pendant le fondu : la voix n'est jamais raccourcie ; ré-encodage H.264 CRF 14, ~1 min par short). Un short rendu
  avec l'ancienne carte de fin intégrée (`id="outro"` dans sa composition) est signalé « À REFAIRE » (`build --only N --force`
  puis `render --only N`) au lieu de recevoir deux cartes de fin. Réglages : section `short_outro:` de brand.yaml.
- Livrer les shorts depuis `livrables/` (et non `renders/`, qui n'a pas de carte de fin).
- **Format d'image des livrables = H.264 `yuv420p`** (Arthur, 11/10/2026 : « ils ne se lisent pas », erreur 0x80004005 du Lecteur
  multimédia Windows) : le `xfade` de `append` sortait en `yuv444p` (High 4:4:4), illisible dans le lecteur Windows, les téléphones
  et les réseaux sociaux. Corrigé (`format=yuv420p` après le xfade + `-pix_fmt yuv420p -profile:v high`) et `outro` vérifie le
  format de chaque fichier (ÉCHEC sinon). Tout nouveau MP4 livré doit passer `ffprobe` : `pix_fmt=yuv420p`.
- **Jamais d'écran noir entre le short et l'outro** (Arthur, 11/10/2026 : « juste après, tu as mis un écran noir et après
  l'animation de fin ») : un format sans carte de fin (`outro.enabled: false`) gardait sa durée (7 s de noir à la fin du rendu) ->
  `compose` arrête la composition avec la parole ; l'animation commence par ~0,6 s de noir -> `append` saute ce début ; `qa
  --render` (`black_runs`) et `outro` signalent ÉCHEC dès 0,2–0,3 s de noir.
- **Fin du short = fin de la PENSÉE** (même retour : « tu l'as coupé un peu trop tôt, le mec était en train de parler ») : short 1
  E23 finissait sur « …de l'entreprise. » alors que l'invité enchaînait sans pause (« Et puis cette transformation… ») ; `qa` :
  fin du short suivie de la voix en < 0,1 s = ÉCHEC (avant : ATTENTION). Correction : prolonger jusqu'à une vraie pause ou un
  changement d'orateur (E23 : « …cette dimension process dans l'entreprise. », puis Thomas) et, si c'est trop long, retirer une
  phrase du milieu qui se raccorde naturellement (E23 : « Et je pense que ça va prendre un peu de temps… » retirée, 54 s).
- **Miniature provisoire** (Arthur, 11/10/2026 : « fais-moi 2 shorts en 1080p… et l'outro avec la miniature », sans choix d'équipe
  encore) : `outro --thumb <image>` rend l'outro avec cette image dans `outro_short/outro_9x16_provisoire.mp4` et colle les
  shorts dans `livrables_provisoires/` ; `livrables/` et le choix officiel (`thumbnail --pick`) ne sont jamais touchés. Dès
  la miniature choisie : `outro` sans option refait les livrables pour de bon.

## Teaser VERTICAL : nouveau livrable à chaque épisode (Arthur, 08/12/2026 : « une version du teaser en format vertical, comme les shorts, avec une couverture en première image pour qu'on le voie sur Insta ou YouTube »)

- Montage aux CODES DU TEASER en 9:16 (une 1re version au style des shorts a été refusée : « que c'est pas un short et que c'est un teaser ; sous-titres, structure, musique de fond, reprends vraiment les codes du teaser ») : `teaser_brand` + formats 9x16 (sous-titres géants 80 px, 13 caractères par ligne, alignés à gauche, 2e ligne décalée ; logo AI Partners en haut à droite ; musique ; zooms ; carte de l'invité), mêmes extraits que le teaser 16:9, plan large -> écran partagé (jamais pendant la carte de l'invité, sinon son nom tombe sur l'animateur). Fin = outro des shorts. E24 : script d'essai (clip 97, `renders/teaser_vertical_9x16.mp4`, puis `livrables/teaser_vertical_9x16.mp4` avec outro et couverture) ; pas encore une commande du CLI.
- Couverture : `clipper/lab_couverture_teaser.py --final D3` -> `travail/couverture_teaser/teaser_vertical_couverture.png` (invité en haut, animateur en bas, photos recadrées serré d'après le détourage, bandeau bleu nuit au milieu : « TEASER » écrit simplement en jaune espacé, sans encadré (« l'encadré jaune, ça va pas »), titre de la miniature YouTube, « Nouvel épisode avec <logo> » ; logo AI Partners dans un bandeau en haut, JAMAIS sur une tête). Collée en 2 premières images (`short_outro.prepend_cover`).
- `livraison` : `5_teaser/teaser_vertical.mp4` + `teaser_vertical_couverture.png` et `6_pour_validation_invite/2_Teaser/` ; textes = ceux du teaser.
- **Même couverture pour le teaser HORIZONTAL** (Arthur, 08/12/2026 : « fais la même cover pour le teaser horizontal ») : `lab_couverture_teaser --horizontal` -> `couverture_teaser/teaser_couverture_16x9.png` (1920 × 1080 : l'invité à gauche, Thomas à droite, bandeaux serrés pris dans la hauteur entière de la caméra, bandeau bleu nuit au milieu avec logo, « TEASER », titre, « Nouvel épisode avec <logo> ») ; collée en 2 premières images d'une COPIE du teaser (`travail/livrables/teaser_16x9.mp4`, `prepend_cover`) : le teaser au début de l'épisode reste sans. `livraison` prend cette copie pour `5_teaser/teaser.mp4` (+ `teaser_couverture.png`) et le dossier de l'invité.
- **RÈGLE : deux personnes côte à côte se REGARDENT** (Arthur, 08/12/2026 : « inverse les deux interlocuteurs pour qu'ils se regardent, retiens ça comme règle » ; la 1re version mettait Shana à gauche et Thomas à droite, chacun tourné vers l'extérieur) : sur toute image où l'animateur et l'invité sont côte à côte (couvertures, miniatures, visuels), celui dont la tête est tournée vers la droite de l'image va à GAUCHE. `lab_couverture_teaser.design_h` le décide seul d'après le sens de la tête (`thumbnail.score_frame`, `yaw` YuNet > 0 = tourné vers la droite ; E24 : Thomas +0,44, Shana -0,31) ; jamais un côté fixe animateur / invité.

## Miniature YouTube : NOUVEAU MODÈLE « texte au centre » (Arthur et Thomas, 02/12/2026 : « retiens pour la prochaine fois de faire sur ce modèle »)

- Validé sur E24 (`EPISODES/ai-corner/E24_shana-inch_elevenlabs/travail/miniatures_centre/proposition_finale.jpg`), inspiré de la mise
  en page des grands podcasts d'interview, aux couleurs AI Partners : fond habituel du gabarit Canva (studio bleu + 2 cadres flous) ;
  animateur au bord gauche, invité au bord droit (photos détourées), qui s'estompent vers le centre ; titre en COLONNE ÉTROITE ET
  HAUTE au milieu (Metropolis ExtraBold, casse normale, 3 à 4 lignes courtes, le plus gros possible) ; une ligne sur un BANDEAU
  BLANC à texte bleu nuit `#24317F` (qui englobe aussi les jambages : « q », « p ») ; en bas « AI PARTNERS × <logo invité> » ;
  PAS de cubes 3D (Thomas : « garder les deux petits carrés arrondis si on a les logos en bas ? maybe not »), PAS d'étiquette
  « AI CORNER ». Code : `clipper/lab_miniature_centre.py` (`STYLE = {"hl": "blanc", "tiles": False, "badge": False}`), pas encore
  branché dans `thumbnail` : à intégrer au prochain épisode (planche de propositions puis `--pick`).
- Photo de l'invité : un instant EXACT peut être imposé (`thumbnail --guest-frame 1294.7` extrait cette image même hors de la
  grille de 3 s ; E24 : la photo du début du teaser, choisie par l'équipe).
- **Texte de la miniature ≠ titre YouTube** (Thomas, 02/12/2026 : « en titre je dirais "IA ou humain : qui doit décrocher", et
  parler du service client dans le titre de la vidéo ») : la miniature porte une question COURTE et lisible ; le titre YouTube
  garde le sujet complet (E24 : « AI Corner E24 | IA ou humain, qui doit décrocher au service client ? »). Le contrôle « vignette =
  le même titre en 2 lignes » de `titles` ne vaut plus pour ce modèle.

## Miniatures YouTube : `thumbnail` (demande d'Arthur, 09/10/2026 : « automatise la création de miniatures, même style que les nôtres »)

- Références : `MARQUES/ai-corner/references/thumbnails/` (+ README d'analyse). Gabarit : animateur à gauche / invité à
  droite détourés depuis LEUR caméra, studio flouté recoloré bleu, 2 icônes d'app 3D au centre (AI Partners / entreprise
  invitée `assets/guests/<entreprise>.svg|png`), titre 2 lignes Metropolis ExtraBold, une ligne sur bandeau bleu arrondi
  (le titre vient de `titles` : voir la section précédente ; depuis le 09/10 ombre douce sous la ligne hors bandeau,
  `title.shadow` dans template.json, 0 pour la retirer).
- `python -m clipper thumbnail --brand ai-corner --input E23_nicolas-comestaz_coty.mp4 [--n 4] [--title "l1 | *l2"]
  [--host-frame s] [--guest-frame s]` -> `EPISODES/…/travail/miniatures/` (`variante_N.jpg` 1280×720, `_HD.png`, `planche.jpg`,
  `titres.md`). Invité/entreprise lus dans clips.json. ~5 min (détourage ≈ 45 s par photo, CPU).
- `clipper/thumbnail.py` : images clés toutes les 8 s -> note YuNet (netteté, regard vers le centre, sourire) ->
  **jury visuel** (Claude regarde les planches `work/thumbnail/candidats_*.jpg` : `llm.ask_json(images=…)`, le CLI lit les
  images avec l'outil Read) -> détourage BiRefNet-portrait en onnxruntime direct (`models/birefnet_portrait.onnx`, ~1 Go ;
  **`rembg` inutilisable** : il importe numba, DLL bloquée par le contrôle des applications, comme `resvg-py`) -> logos
  SVG rendus par Chrome headless -> composition PIL (réglages : `STYLE`, surchargeables par `thumbnail.style` dans brand.yaml).
- Retour d'Arthur (09/10/2026) : « le logo de chaque invité un peu caché derrière la tête et l'épaule, plus en 3D,
  tournés l'un vers l'autre comme les deux invités qui se regardent » -> calques fond -> icônes -> personnes ; `tile_x`
  place chaque icône d'après le détourage (`tile_overlap` 0,16 de sa largeur cachée) ; `tile_3d` = vraie perspective
  (rotation `yaw` ±36°, `tile_pitch` 10°, épaisseur `tile_depth` 0,2, focale 1,7× le côté), tranche visible côté
  extérieur, logo décalé de 6 % vers le côté visible.
- 2e retour (09/10/2026) : « encore plus en 3D, presque deux cubes » + « le bleu doit vraiment entourer le texte blanc,
  un peu short en bas » -> face avant tournée modérément (±26°, pitch 6°) et épaisseur de cube extrudée vers le BAS
  et l'EXTÉRIEUR (`tile_depth` 0,22 : le dessous reste visible même si le côté passe derrière la personne ; une
  perspective forte déformait l'icône en losange) ; bandeau calé sur l'encre réelle du texte (jambages g/q compris),
  marge égale tout autour.
- **Gabarit Canva** (09/10/2026 : l'équipe marketing fait les miniatures sur Canva, export PPTX + PNG dans
  `references/thumbnails/canva/`) : `python -m clipper thumbnail-template --brand ai-corner --pptx … --png …`
  (`clipper/canva_template.py`) range les VRAIS calques dans `assets/thumbnail/` (fond studio bleu, 2 cadres flous,
  cubes vides animateur/invité, logo AI Partners, bandeau) + `template.json` (boîtes en px à 96 ppp = EMU/9525,
  rotations, miroir `flipH` — Thomas est retourné vers l'invité —, police Montserrat Bold 125 px sur le bandeau /
  ExtraBold 108 px hors bandeau, lignes de base et visages mesurés sur le PNG). Dès que `template.json` existe,
  `thumbnail` compose dessus (`compose_template`) : nos photos détourées posées d'après les visages du design (pas
  de découpe aux formes Canva : elles coupaient une épaule), logo de l'invité dans la boîte du logo (87 % de large).
  Ordre des 10 calques attendu (design dupliqué) ; un autre design = refaire l'import. Contrôle : la reconstruction
  du design d'origine depuis le gabarit diffère de son PNG de 3/255 en moyenne.
- Choix des photos (Arthur, 09/10/2026 : « il faut que les deux se regardent avec une expression souriante ») :
  images toutes les **3 s** (à 8 s, aucune image de Thomas souriant), expression mesurée par **FER+** (ONNX,
  `models/emotion_ferplus.onnx`, probabilité « joie » : souriant 1,0 / neutre 0,0 — l'ancien indice largeur de bouche
  prenait une bouche ouverte en pleine phrase pour un sourire), classement = joie d'abord + regard vers le centre ;
  planches recadrées sur les VISAGES (16 candidats, 4×4) ; jury `JURY_PROMPT` : vrai sourire tourné vers l'autre.
  E23 : Thomas 40:06, Nicolas 48:33. Si `claude -p` est indisponible (limite hebdo atteinte le 09/10), l'agent regarde
  les planches et écrit lui-même `work/thumbnail/jury_v2.json` ({"host": [n°…], "guest": [n°…]}).
- `cv2.imread` ne lit pas les chemins accentués (« Création… ») : `score_frame` lit avec `np.fromfile` + `imdecode`.
- Nommage des épisodes : **d'après l'INVITÉ**, `E<n>_<prenom-nom-invite>_<entreprise>` (E20 `thierry-champeroux_maif`,
  E22 `quentin-amaudry_mendo`, E23 `nicolas-comestaz_coty`) — jamais d'après Thomas Spitz, l'animateur (CEO AI
  Partners, présent dans tous les épisodes). E23 était nommé « thomas-spitz » : renommé le 09/10/2026 (demande
  d'Arthur, « pour être cohérent avec ce qu'on faisait avant ») — sources, dossier `EPISODES/…/travail/e23-nicolas-comestaz-coty`,
  fichiers et chemins dans les JSON ; jonctions `assets/` des projets recréées (cible absolue).
- **Renumérotation du 15/10/2026** (Arthur : « le podcast de Mendo c'est le n° 22, pas 21, donc décale les numéros ») :
  Mendo E21 -> **E22**, Coty E22 -> **E23** (E20 MAIF inchangé ; le vrai E21 publié, « Combien vous coûte vraiment votre
  IA ? », reste dans titles.md). Dossiers, noms de fichiers, textes et chemins des JSON (dates des fichiers gardées : le
  pipeline juge « à jour » d'après elles), jonctions `assets/`, `docs/newsletters/E22|E23`, et toutes les notes du dépôt
  (code, docs, mémoire) : une mention « E22 » datée d'avant le 15/10 parle désormais de Coty sous le nom E23. Le numéro
  vient du nom de fichier (`titles.episode_number`) : renommer le dossier suffit pour les titres « AI Corner E<n> | … ».
  Un dossier ouvert dans l'Explorateur (LIVRABLES) bloque le renommage (« Accès refusé ») : le faire fermer.

## Rushs déposés : `rushes` (Arthur, 09/10/2026 : « on dépose les rushs MP4 et l'audio dans le dossier depot »)

- `clipper/ingest.py` : 3 vidéos + 1 audio lisibles dans `DEPOT/` (un fichier tronqué — `ffprobe` en échec — est
  ignoré et signalé : les anciens téléchargements partiels d'E23 de 9,3 Go y sont encore). Plan large = la caméra qui
  montre 2 visages ; animateur = gros plan dont l'empreinte de visage (SFace, ONNX, `models/face_recognition_sface.onnx`,
  alignement sur les 5 repères YuNet) ressemble le plus à `assets/host_face.jpg` (Thomas : 0,80 contre 0,20 pour
  l'invité sur E23) ; sans photo de référence : couleurs comparées au plan large + `framing.host_side`.
- **Le côté de l'animateur change d'un épisode à l'autre** (E22 à droite, E23 à GAUCHE alors que brand.yaml dit
  `host_side: right`) : `rushes` le mesure dans le plan large et l'écrit dans `multicam.json` (`host_side`) -> passer
  `--host-side` en conséquence.
- Décalage du micro : corrélation (FFT) du son témoin du plan large avec le WAV, 90 s à ~10 min ; convention de
  `multicam.json` : son caméra(t) = micro(t - `audio_delay`). E23 mesuré à **-0,037 / -0,042 s** sur les 3 caméras et à
  3 moments, alors que le fichier E23 contient +0,037 (signe probablement inversé à la mesure manuelle du 06/10 : le
  son des rendus E23 serait ~74 ms en retard sur l'image) — extraits de test `apercus/test_synchro_{A_actuel,B_mesure}.mp4`,
  à trancher par Arthur avant de corriger E23.
- **E24 (tournage du 18/11/2026, Shana Inch, ElevenLabs ; studio Creatory)** : rushs livrés dans un ZIP + sous-dossier « Caméras
  (audio à ne pas exploiter) » -> sortir les MP4 au niveau des WAV avant `rushes` (il ne lit pas les sous-dossiers). Nouveautés :
  (1) **caméras MUETTES** : `audio_delay` ne peut pas se mesurer par le son (`rushes` l'annonce) ; mesuré sur les LÈVRES (mouvement
  de la bouche de chaque gros plan contre l'énergie de chaque micro, contraste invitée − animateur, 2 fenêtres de 4 min : -1,04 /
  -1,12 s, pas de dérive) -> le micro a été RECALÉ une fois pour toutes (+1,08 s de silence en tête, `adelay`, 24 bits gardés),
  `audio_delay: 0`, originaux dans `archives/micro_original/` ; extraits de contrôle `travail/apercus/test_synchro_*.mp4` ;
  (2) **deux micros séparés** (Track1 = Thomas, Track2 = Shana) + un mixage stéréo (= son principal) : rangés en
  `<base>_micro_thomas.wav` / `_micro_shana.wav`, déclarés dans `multicam.json` (`"mics": {"host": …, "guest": …}`) :
  `diarize.refine_with_mics` (appelé par `episode-plan`) donne chaque mot à celui dont le micro est plus fort de > 6 dB, l'empreinte
  vocale ne décide plus qu'en cas de doute (E24 : 97 % des mots décidés par les micros, 134 corrigés ; `qa --episode` signalait
  2 changements de parole détectés 2 à 2,7 s trop tôt, plan sur Thomas pendant que Shana finissait) ; empreintes seules gardées dans
  `archives/diarized_words_empreintes.json`. Pas encore exploité : les « hmm » de l'un par-dessus la voix de l'autre ;
  (3) **25 i/s** au lieu de 24 : `rushes` écrit `fps` dans `multicam.json`, `cli.resolve_input` l'applique à la marque (shorts, teaser,
  épisode) via `CLIPPER_EPISODE_FPS` (suivi par les processus fils de `build`) ; (4) `transcribe` lit le micro de `multicam.json`
  (avant : le son de la vidéo) et décode le WAV en numpy (PyAV de faster-whisper bloqué par le contrôle des applications Windows).
  Nom de famille absent de l'épisode : donné par Arthur (LinkedIn). Ne jamais lancer un calcul sur un rush pendant `rushes` :
  un fichier ouvert fait échouer le déplacement (copie de 15 Go restée en double, supprimée après comparaison).
- Rangement (depuis le 13/10/2026) : `EPISODES/<marque>/<E>_<invité>_<entreprise>/rushs/cameras/{invite_<prénom>,large,animateur_<prénom>}.mp4`,
  `rushs/<E>_<invité>_<entreprise>.wav`,
  `<base>.mp4` = lien dur vers le plan large, `<base>.multicam.json` ; planche `rushs/rushes_<E>.jpg` à REGARDER
  (`--host <morceau de nom>` corrige l'animateur). Fichiers déplacés, jamais copiés. `--dry-run` : identifie sans déplacer.

## Rushs multicam (E23, 06/10/2026 : l'équipe livre 3 caméras + 1 WAV au lieu de l'épisode monté)

- `clipper/multicam.py` : si `EPISODES/<marque>/<épisode>/rushs/<ep>.multicam.json` existe, `compose` découpe chaque passage avec
  `cut_multicam` (gros plan de la personne qui parle, d'après les `turns` de clips.json — la vérité du pipeline ; coupe
  0,15 s avant la prise de parole, plans ≥ 2 s) au lieu de `cut_segment`. `<ep>.mp4` = lien dur vers le plan large
  (probe/analyse), `cams` = {host, guest, wide}, audio = WAV du micro (`audio_delay` mesuré par corrélation : 0,037 s).
  Les caméras sont déjà synchronisées entre elles (même durée à l'image près).
- Le signal bouche des gros plans (`multicam.speaker_turns`) est trop bruité sur 52 min (net pour l'invité, faux
  pour l'animateur) : ne pas s'en servir seul ; les `turns` relus font foi. Le micro est mono (L = R) : pas de
  séparation des voix par canal.
- Rendu 1080p seulement (rushs 1080p) ; coût ≈ 3 min de découpe par minute de short (3 flux H.264 lus).

## Épisode complet depuis les rushs (demande d'Arthur, 07/10/2026 : « monte le podcast en entier + le teaser »)

`python -m clipper episode-plan …` puis `episode-render … --proxy` (aperçu 540p, ~15 min) -> validation -> `episode-render`
(1080p). Fichiers : `clipper/episode.py`, `clipper/diarize.py`, section `teaser:` de brand.yaml. Sorties :
`EPISODES/<marque>/<épisode>/travail/episode_plan.md` (à relire : coupes, teaser, % de plans), `episode/<ep>_episode[_apercu].mp4`,
`episode/description_youtube.md` (titre + chapitres aux temps du montage).
- Style mesuré sur les montages du monteur (E20 MAIF, E22 Mendo — même studio que E23) : plan médian ≈ 10 s ;
  gros plans 76 %, large 14 %, écran partagé (2 gros plans côte à côte, animateur du côté où il est dans le large) 10 % ;
  sur la personne qui parle 97 % du temps ; respiration large/split (~7 s) toutes les 12–19 s dans les longues
  réponses. `build_edl` reproduit ces proportions (E23 : 74/13/13 %, médiane 9 s).
- **On voit TOUJOURS celui qui parle** (Arthur, 09/10/2026 : « des fois l'invité parle et la caméra est centrée sur
  Thomas, et inversement — quand une personne parle, soit un plan avec que lui, soit un plan avec les deux, mais il
  faut qu'on voie toujours celui qui parle ») : `episode.enforce_speaker` (fin de `build_edl`) — dans un gros plan,
  toute réplique de l'autre de plus de 0,4 s (`speaker_runs`) devient son gros plan (≥ 2,5 s) ou un écran partagé
  (≥ 2 s) ; gros plan restant < 2 s -> écran partagé ; répété 3 fois (ping-pong rapide). Les plans de **réaction**
  sur l'écoutant seul sont **supprimés** (`reaction_rate: 0`) : ils montraient l'autre 1,5 s en pleine phrase.
  E23 avant : 41 passages, 54 s hors champ (réactions, « bonjour Thomas », « Pardon », ping-pong 21:48 « Qui est
  globale ? » / « Qui est globale. Ok. » fondu dans un seul plan par le nettoyage des plans < 2 s) ; après : 0.
  `qa --episode` le contrôle deux fois : `speaker_visible` (tours de parole, ÉCHEC) et `voice_matches_shot`
  (empreinte vocale WeSpeaker de chaque gros plan comparée aux deux voix, INDÉPENDANT de la diarisation -> ATTENTION
  avec l'instant, à regarder : c'est lui qui attrape une erreur de « qui parle »).
- Dérushage par le LLM (`PLAN_PROMPT`) : dernière prise de l'intro, au revoir, coupes hors antenne / question reposée
  (citations calées sur les mots) ; jonction de dérushage = changement de plan forcé (jamais de jump cut).
- Qui parle : `diarize` = empreintes vocales WeSpeaker ResNet34 (ONNX, `models/`, téléchargé au 1er usage) + k-moyennes
  à 2 voix, nommées par l'intro de l'animateur ; ~2 min pour 52 min, exact sur les échanges questions/réponses.
  Pas de sherpa-onnx (DLL bloquée par le contrôle des applications Windows) ni speechbrain (pas de torchaudio pour
  torch 2.14). Changements d'orateur recalés sur le plus grand silence voisin (`_refine_boundaries`).
- Rendu du corps : un morceau H.264 par plan (`-frames:v` exact, 24 i/s, `-video_track_timescale 12288`), concat sans
  réencodage ; audio = micro sur les mêmes images (aucune dérive) ; volume normalisé sur tout l'épisode (-16 LUFS :
  E23, le micro de l'invité baisse de 2,5 dB entre 26 et 41 min). Teaser = clip HyperFrames 16:9 (sous-titres de la
  charte) via `teaser_brand` ; fin = animation AI Partners + logo (4 s), comme E20.
- Retours d'Arthur sur le 1er montage (07/10/2026) : « teaser plus dynamique, enlever les euh, qu'on voie les deux
  interlocuteurs, des passages impactants » -> `make_teaser` (TEASER_PROMPT, appel dédié avec Opus :
  `episode.teaser_model`) : 6–9 extraits de 2,5–8 s, alternance animateur/invité, début et fin de phrase ;
  `teaser_clip` : `tighten` serré + réaction de 1 s de l'autre (`clip["cams"]`, lu par `cut_multicam`, `force`).
  2e retour : « phrases un peu plus longues, que chacun parle, des plans des 3 caméras » -> 5–7 extraits de 5–12 s
  en alternance ; dans chaque extrait, tour à tour un plan large de 2 s ou la réaction de l'autre (1,2 s).
  « Logo plus gros en haut à droite » -> `episode_logo` (0,20 de la largeur, comme E20 ≈ 0,22) dans chaque plan
  du corps + même réglage pour le teaser (`teaser.format_overrides.16x9.logo`).
- Raccords de dérushage (retour d'Arthur, 08/10/2026 : « vérifie bien plusieurs fois qu'il n'y a pas de problème de
  coupure, de euh laissé au montage ») : `episode.clean_join_starts` (appelé par `episode-plan` après `keep_ranges`)
  — reprise dans un son -> reculée au creux qui le précède ; voix entre la reprise et le 1er mot de la transcription
  NORMALE (qui omet toujours les hésitations) = hésitation -> reprise 0,28 s avant l'attaque de ce mot (signal le plus
  fiable : le verbatim, lui, entend ou non le « euh » selon la fenêtre) ; « euh » / mot répété en tête (écouté 2 fois, contextes
  différents : le verbatim varie) -> blocs de voix sautés, coupe au point le plus silencieux ; blanc > 1,2 s au
  raccord -> reprise 0,28 s avant la voix. E23 : « Euh, pour, pour finir » -> « Pour finir » (2924,50) ; 3 s de blanc
  après la question reposée + « Euh… ben, je… » non transcrit -> reprise sur « Je pense » (2469,95), 1,1 s de pause.
  Le contrôle final se fait sur le MP4 rendu (audio extrait, réécoute de chaque raccord) : c'est lui qui a trouvé ce
  « ben, je… ». Avant tout rendu final : réécouter chaque raccord (`verify.audit`, 10 s de
  part et d'autre). Les « euh » DANS les réponses restent (montage du monteur : conversation naturelle).
- Fin de l'épisode : `episode_end.duration` (brand.yaml), 8 s depuis le 08/10/2026 (équipe : « trop rapide, x2 sur la
  longueur de l'animation ») ; même retour pour les shorts : `outro.duration` 3,5 -> 7 s. `end_card` lit le logo PNG
  avec `-loop 1` (sinon une seule image, transparente avant le fondu : logo invisible — bug présent jusqu'au 08/10).
- **Contrôle qualité de l'aperçu** (Arthur, 09/10/2026 : « entre l'aperçu 540p et la validation de l'équipe, une phase de QA
  qui vérifie que c'est bien monté, et retouche, exactement comme pour les shorts ») : `episode-render` enchaîne
  `qa_episode` sur le MP4 qu'il vient de produire (sauf `--minutes`) -> `qa/episode_apercu.md` (aperçu) ou `qa/episode.md`
  (final) : raccords réécoutés, celui qui parle à l'image (tours de parole + empreinte vocale), volumes, images. ÉCHEC ou
  ATTENTION à regarder -> Claude retouche (`episode_plan.json`, coupes, teaser), refait l'aperçu et le contrôle, et ne montre
  l'aperçu à l'équipe qu'ensuite. Le titre de la description YouTube = le titre validé (`episode_title`), aussi au rendu.
- L'épisode entier n'est PAS rendu par HyperFrames (≈ 12× la durée = 9–10 h) : corps en FFmpeg, teaser en
  HyperFrames. Toujours montrer l'aperçu (Studio pour le teaser : `preview --clip 99 --formats 16x9`, 540p pour le
  corps) et attendre la confirmation d'Arthur avant tout MP4 final.
- **Spotify for Creators** (équipe marketing, 03/11/2026 : « cette vidéo ne peut pas être publiée : les informations sur les couleurs changent pendant votre vidéo ») : specs sur https://support.spotify.com/us/creators/article/video-specs/ (MP4 H.264, 1080p, AAC, ni liste d'édition ni piste en trop, durées audio et vidéo égales, 1re image à 50 ms de 0, couleurs constantes). Cause trouvée sur E23 : les plans en écran partagé (`hstack`) sortaient SANS primaires ni transfert (99 images clés sur 1 541), les autres en Rec. 709 -> `episode.COLOR_TAGS` sur tous les encodages (test `test_etiquettes_de_couleur_episode`). Réparation d'un fichier déjà rendu SANS recompression (30 s) : `ffmpeg -t <durée vidéo> -i F -t <durée vidéo - 0,02> -i F -map 0:v:0 -map 1:a:0 -c copy -bsf:v h264_metadata=video_full_range_flag=0:colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 -use_editlist 0 -movflags +faststart+negative_cts_offsets SPOTIFY.mp4`, puis contrôle des images clés (`ffprobe -skip_frame nokey -show_entries frame=color_primaries,color_transfer`).
- **YouTube : 240p au clic sur ordinateur -> version 1440p** (E23, 03–04/11/2026 ; Arthur : « ça marche, retiens de faire ça dans le
  framework ») : avec le fichier 1080p, YouTube ne fabrique le codec VP9 que pour les petites qualités tant que la vidéo a peu de vues
  (9 copies sur 18) ; Chrome sur ordinateur lit le VP9 en priorité et démarrait en 240p (le téléphone, en H.264, était en HD ; E22 du
  monteur, avec des milliers de vues, avait déjà tout). Ni le profil H.264, ni le débit, ni les étiquettes de couleur n'y changeaient
  rien (essais v2 / v3 du 03/11). Le même épisode agrandi en **1440p** reçoit le VP9 de toutes les qualités dès la mise en ligne et
  démarre en HD. `episode-render` (final) écrit donc `episode/<base>_episode_YOUTUBE_1440p.mp4` (Lanczos, x264 veryfast CRF 18, AAC
  320k, Rec. 709 ; ≈ 0,8× la durée de l'épisode, 3 Go pour 47 min) et `<base>_episode_SPOTIFY.mp4` (copie sans réencodage, 30 s) :
  `episode.platform_versions`, refaites si l'épisode est plus récent ; `livraison` les copie dans `1_episode_youtube/`. **Le fichier
  à mettre sur YouTube = la version 1440p.** Test `test_versions_youtube_1440p_et_spotify`.
- E22 n'a ni teaser ni logo incrusté ; E20 a un teaser (~55 s, 4–5 phrases de l'invité) + sting logo : c'est ce
  modèle qui est reproduit.

## Shorts multicam : gros plan + écran partagé (retour de l'équipe via Arthur, 07/10/2026)

« Plus avec les 3 angles : le gros plan la plupart du temps sur celui qui parle, mais aussi de temps en temps l'angle avec
les deux personnes (comme les shorts du monteur : un en haut, un en bas) pour montrer que l'autre écoute. »
- `multicam.short_cams` génère les plans d'un short (`clip["cams"]` si fourni à la main) : gros plan de celui qui parle,
  écran partagé de 2,4–3,2 s toutes les ~6,5–9,5 s (`brand.yaml: multicam.split_every / split_len / first_after`),
  jamais avant la fin de l'accroche (la bulle-titre cacherait le visage du bas), posé sur une pause entre deux mots,
  de préférence juste après un raccord (le split masque le jump cut).
- `cut_multicam` compose un flux « split » = les deux gros plans côte à côte (960 px de large chacun, centrés sur le
  visage, pixels natifs) ; `compose` force alors `framing.wide_shot_mode: split`, `split_half: true`
  (`reframe.half_crop` : le crop reste DANS la moitié de chaque personne) et `min_face_motion: 0`. Invité en haut,
  animateur en bas (`host_side: left`). Limite : la tête de celui du haut touche la barre de logos (le gros plan
  n'a pas de marge au-dessus) — comme sur les shorts de référence.
- Écran partagé seulement si celui qui écoute est CALME à l'image (Arthur, 09/10/2026 : « enlève le passage où Thomas
  se gratte l'oreille ») : `multicam.listener_motion` (différence d'image max à 6 i/s dans sa caméra) ≤
  `multicam.max_listener_motion` (3,0 ; immobile 0,6–1,9, se gratter l'oreille 6,95) ; sinon `short_cams` essaie plus
  loin, et pas d'écran partagé s'il ne se calme jamais.
- Le plan large des rushs n'est PAS utilisé en vertical (recadré, on ne verrait qu'une personne).
- Pour un short existant : `build --only N --force` (le cache de découpe dépend des plans).

## Teaser façon « Dans la tête d'un CEO » (08/10/2026) — `docs/TEASER_FRAMEWORK.md`

- Script (`TEASER_PROMPT`, rôles these → developpement → pingpong → reaction → histoire → conviction → chute, mots-clés
  par extrait), coupes toutes les ~2 s (gros plan / large / réaction, `teaser_clip`), sous-titres géants Metropolis
  ExtraBold blanc + mots-clés #258AF3 (section `teaser:` de brand.yaml), fin = **animation AI Partners + logo** (7 s, comme les
  shorts — règle permanente d'Arthur, 09/10/2026, retour de Mohamed ; avant : carte floutée + invité + entreprise).
- **Teaser écrit à la main : `"locked": true` dans `teaser_plan.json`** (E24, 30/11/2026 : deux teasers automatiques ratés, l'un
  ouvrait sur la conclusion d'une idée, l'autre finissait en suspens et l'ordre éditorial avait écarté les bons échanges) : les
  bornes données sont gardées telles quelles (ni `_extract`, ni `snap_extract`, ni `trim_edges`, ni `tighten`, ni limite de durée par
  rôle) et l'ordre du script est conservé (pas d'`editorial_order`). Bornes à poser sur les SILENCES du micro (énergie par tranches de
  20 ms), pas sur les horodatages de Whisper (« 50 % » situé 0,6 s trop tard sur E24) ; puis relire « ce qu'on entend » dans
  `episode_plan.md`. Les règles de `snap_extract` refusent un ping-pong où la réplique de l'autre suit sans pause (« un an et demi tu
  dis ? » / « on était à une valo de 11 milliards… ») : c'est le cas où écrire le teaser à la main.
- Mots-clés en expressions (« 3000 agents ») : `captions.group_words` les découpe en mots (petits mots exclus).
- Exigences : thèse sans hésitation, ping-pong indissociable (question + SA réponse), chute ≤ 6 s ; extraits
  écartés -> réserve courte et propre ; puis `editorial_order` (LLM, `EDITOR_PROMPT`) recompose l'ordre final à
  partir des seuls extraits VÉRIFIÉS (texte réellement entendu) : Q/R cohérentes, aucune redite, fin forte. Sans ça,
  E23 avait un ping-pong absurde (« top-down ? » / « 3 000 agents ») et une redite ouverture/fin.
- Hésitations : `verify._isolated_hole` — on ne retire un « euh »/« enfin » que s'il forme un bloc de voix entouré
  de vrais silences dans le son ; sinon il reste (E23 : couper sur les horodatages avait emporté « plus de »).
  Raccord signalé au milieu d'un mot par l'écoute (`audit_joins`) -> retrait annulé, réécoute.
- Dynamique dosée : `montage.dynamic_fx` (compose) — zoom lent alterné 6 % sur chaque plan + `fx_in: zoomblur`
  (filtre flou + luminosité, 0,32 s, template) sur 1 changement d'extrait sur 3 (`fx_every`). Sous-titres : ombre
  en DÉGRADÉ (retour d'Arthur, 08/10/2026 : « fais un effet plus dégradé sur l'ombre autour ») — 6 couches de flou
  croissant (2 → 90 px) et d'opacité décroissante, contour fin (`stroke_width: 3`, noir 40 %), plus d'ombre portée
  nette ni de contour épais ; garder ce principe pour tout réglage de contraste des sous-titres.

## Workflow « double / triple check » (demande d'Arthur, 08/10/2026 : « intègre vraiment le workflow en mode double
triple check, optimise-le pour la rapidité sans réduire la qualité »)

- Chemin normal d'un short après `pick` : **`polish --only N`** = `tighten` -> `verify --fix` -> `fillers` -> `build`
  (sous-titres contrôlés à l'écoute) -> **`qa`** (1er contrôle) -> aperçu MP4 -> **`qa --render`** (2e contrôle +
  planche d'images à REGARDER) -> liens à Arthur (3e contrôle, humain) -> `render` -> `qa --render` sur le final.
  Épisode complet : `qa --episode` (réécoute de chaque raccord dans le MP4 final, volumes, images).
- `clipper/qa.py` : statuts OK / ATTENTION / ÉCHEC ; un ÉCHEC arrête `polish` avant l'aperçu (`--anyway` pour forcer).
  **Boucle « à corriger »** (Arthur, 09/10/2026, comme pour l'épisode complet) : tant qu'un rapport `qa` ou une planche montre
  un défaut, Claude retouche (`clips.json`, config) et relance `polish --only N` ; seuls les shorts propres vont en validation.
  Contrôles : raccords à l'écoute (mot coupé), fin pendant la voix (`_voice_at`), **début de la phrase suivante entendu
  en fin d'extrait** (`_new_sound_before_cut`), respiration de fin, sous-titres (`captions_check.txt`), lint, durée,
  transitions ; rendu : à jour, format, durée, -16 LUFS ±1,5, planche d'images.
- Rapidité sans perte : un seul processus (Whisper chargé une fois), étapes déjà faites sautées (`clip["checks"]`,
  posé aussi par `tighten` / `verify --fix` / `fillers` lancés seuls ; `--redo` repart de `clips_before_tighten.json`),
  `fillers` valide toutes les coupes d'un passage en UNE transcription (une par une seulement si un mot manque —
  Whisper traite toujours des blocs de 30 s, des fenêtres plus courtes ne coûtent pas moins), 2 aperçus MP4 en
  parallèle. Whisper utilise déjà 4 threads = 4 cœurs physiques : rien à gagner de ce côté.
- `pad_end` corrigé le 08/10 (trouvé par `qa`) : si la coupe tombe déjà dans un vrai silence (≥ 0,08 s), la phrase est
  finie et on ne dépasse JAMAIS le son suivant (short 1 E23 : « l'entreprise. ‖ É(t) » entendu) ; un silence plus court
  est une occlusion dans un mot (« bien-t-ôt », 0,06 s) -> on va jusqu'à la vraie fin de la voix. Teaser E23 : 5 fins
  reculées de 0,1–0,35 s ; épisode : fins de partie 2406,19 -> 2405,99 et 2819,02 -> 2818,67 (début du hors antenne).

## Boucle de vérification intransigeante : `strict.py` (Arthur, 12/10/2026 : « il y a parfois des petits accrocs quand
même, des sous-titres qui se chevauchent ou des phrases coupées légèrement trop tôt — il faudrait vraiment une boucle de
vérification intransigeante qui règle ces problèmes »)

- **Sous-titres superposés** : cause = `captions.group_words` prolongeait un bloc court à `min_group_duration` (0,5 s) PAR-DESSUS
  le bloc suivant (E23 : 3 chevauchements de 0,12–0,3 s dans le short 1, 2 dans le short 2) -> la durée minimale ne déborde
  plus jamais ; `strict.caption_problems` lit la COMPOSITION (blocs `cap-N`, `data-start` / `data-duration`, mots `data-t`) :
  deux blocs à l'écran ensemble (≥ 1 image) ou mot prévu hors de son bloc = ÉCHEC dans `qa`.
- **Fins coupées « un peu trop tôt »** : `qa._voice_at` tolérait une voix qui s'éteint à 10–20 % (dernière syllabe audible).
  `strict.edge_problems` juge chaque bord de PHRASE (segments `end_text` / `start_text`, premier et dernier) sur le micro :
  fin du short = voix < 10 % du niveau de parole pendant 0,12 s ; fin interne (une autre phrase suit) = < 15 % sur 0,04 s ;
  début = départ d'un silence (< 12 % sur 0,06 s). Les bords de retrait de « euh » (coupés au point le plus calme) restent
  contrôlés à l'écoute (`audit_joins`), pas par ces seuils.
- **Correction automatique** `strict.fix_edges` : fin prolongée (≤ 0,6 s) jusqu'au vrai silence + un souffle de 0,06 s SEULEMENT
  tant que le silence dure, jamais dans un nouveau son (vrai silence ≥ 0,06 s puis son > 30 % = mot suivant ; une occlusion
  AVANT la coupe — « productivi-t-é », 0,04 s à 6 % — ne compte pas), sinon recul dans le dernier silence ; début avancé sur
  une traîne qui s'éteint (« Et donc » à 2228,82, traîne d'hésitation à 2228,67) ou reculé (≤ 0,4 s). Chaque correction est
  REVÉRIFIÉE : si le bord reste mauvais, retour à l'original et ÉCHEC. `polish` boucle : qa -> fix_edges -> build -> qa, 3 tours
  au plus ; ce qui reste en ÉCHEC n'a ni aperçu ni rendu (`--anyway` pour forcer).
- **Film des moments à risque** : `qa --render` écrit `qa/moments_NN[_apercu].mp4` (chaque raccord ± 1,5 s, fin - 2,5 / + 1 s,
  instant écrit en haut) : ~20 s à regarder en premier, à donner à Arthur avec le short.
- **Son du montage reconstruit en UN passage** (12/10/2026, 2e retour d'Arthur : « encore des phrases coupées trop tôt ») —
  la vraie cause était dans l'ASSEMBLAGE, pas dans les coupes : chaque morceau avait son propre son AAC (préchauffage ~21 ms)
  recollé sans réencodage -> le son prenait ~25 ms de retard PAR RACCORD (short 2 E23 : +149 ms au 10e morceau) ; la
  composition s'arrêtant à l'heure prévue, la fin de la dernière phrase était tronquée, et sous-titres / lèvres se décalaient.
  En plus, `loudnorm` était appliqué morceau par morceau (gain dynamique qui étouffe attaques et fins sur 0,5–5 s). Désormais
  (`compose` + `media.rebuild_audio`) : durées arrondies à l'IMAGE SUPÉRIEURE (`ceil(d × fps − 1e-3)` : sans la tolérance,
  6,266667 s × 30 = 188,00001 -> 189 images), morceaux vidéo SANS son (`video_only`, `-frames:v N`), son pris à l'échantillon
  près dans le micro (`atrim`), fondus de 6 ms aux raccords, un seul `loudnorm` sur le clip. `qa` mesure la synchro du
  FICHIER (`strict.sync_problems`, corrélation normalisée de 0,5 s au milieu de chaque morceau, ÉCHEC au-delà de ± 15 ms ;
  simule un écart de 50 ms -> trouvé à la ms près). La QA réécoutait jusque-là un son reconstruit d'après le PLAN : elle
  ne pouvait pas voir ce défaut.
- **« Euh » collés coupés en pleine voix** : 9 retraits sur 18 (short 1), 7 sur 10 (short 2) tranchaient la fin du mot (voix à
  26–89 % au point de coupe : « job principal‖euh »). `strict.refine_joins` (étape `joins` de `polish`) recale la fin au
  début de la voyelle TENUE (flux spectral bas sur 3 trames de 10 ms) et le début du morceau suivant juste avant l'attaque
  du mot (0,04–0,13 s) ; `qa` signale un « euh » redevenu audible.
- **Installés le 12/10/2026** (Arthur : « installe-les si c'est pertinent et que ça peut tourner sur mon PC sans le faire
  laguer ») — `clipper/endpoint.py`, modèles dans `models/hf/` (non versionnés, téléchargés au 1er usage, ~1,2 Go) :
  **Smart Turn v3.2** (`turn_complete(wav, t)`, ~20 ms, 2 threads) : calibré sur E23 — fins validées 0,96–0,99, « …de
  l'entreprise. ‖ Et puis » (l'invité continuait) 0,23, « parce qu'encore » 0,01 ; aveugle à une syllabe coupée
  (« productivi-té » 0,99 : c'est le rôle du contrôle d'énergie) et trompé par une virgule (0,95) -> `qa` : fin du short
  < 0,5 = ÉCHEC, fin interne < 0,5 = ATTENTION. **Alignement CTC** (`align(wav, a, b, texte)`, wav2vec2 français, Viterbi
  numpy, ~1 s par fenêtre après ~15 s de chargement) : frontières exactes des mots. Étape `ctc` de `polish`
  (`strict.ctc_hesitations`) : le VERBATIM (hésitations comprises, il garde « en fait », « c'est » que la transcription
  normale omet) est aligné ; toute voix sans mot ≥ 0,35 s entre deux mots est retirée (« euh » collés dont `fillers` avait
  annulé la coupe, « hmm » d'acquiescement de l'animateur — Arthur, 12/10/2026 : « on entend plusieurs fois Thomas
  acquiescer en faisant hmm, ça n'apporte rien, ça ne fait pas pro »). E23 : short 2 « …beauté, euh, à nos consommateurs »
  (1,13 s), « …en fait, euh, et de vendre » (1,23 s). Si l'acquiescement est PAR-DESSUS la voix de l'invité (micro mono),
  il ne peut pas être retiré par une coupe. Boucle de `polish` : **6 tours** (3 avant ; Arthur : « augmente le nombre pour
  que le short soit parfait »).
- Short 1 E23 vers 34 s (Arthur, 12/10/2026 : « encore un bug ») : « Et puis, euh, cette transformation, elle… humaine, elle
  doit » mal nettoyé (« euh » resté, 4 coupes en 2,5 s, « humaine » étiré + 2 s de blanc) -> refait d'après l'alignement :
  « Et puis ‖ cette transformation ‖ humaine, elle doit… » (morceaux 2345,08–2346,05 / 2347,64–2348,62 / 2350,50–…).
- Shorts 3–5 E23 (12–13/10/2026) — règles ajoutées : **répétitions** (« qu'il faut avoir, qu'il faut avoir ») retirées
  par l'étape `ctc` (groupe de 1 à 4 mots dit deux fois de suite : 1re occurrence coupée) ; **double écoute des raccords** :
  un raccord signalé « dans un mot » par la réécoute du clip entier est réécouté SEUL (± 3 s) ; seul un raccord signalé par
  les DEUX écoutes est un ÉCHEC et est annulé par la boucle (la réécoute du clip entier varie avec le contexte : elle avait
  fait annuler « dans le cadre ‖ d'un précédent poste », propre seule) ; **fin suivie de près par un autre son** (« Ouais »
  de Thomas 0,08 s après « …en bon escient. ») : règle des raccords internes + Smart Turn arbitre (pensée finie = ATTENTION,
  pas ÉCHEC) ; **début au creux** entre un « euh » collé et le mot (« euh, ‖ là où », 22 %, aucun silence) : accepté
  (`strict._valley`). Fin dans une phrase enchaînée sans pause (« …ces réunions. ‖ Donc j'ai toujours… ») : prolonger
  jusqu'à la vraie pause (short 4 : « …la data, c'était une forme de pouvoir. »). Garder le PC éveillé pendant les longs
  traitements (`request_keep_awake`) : une mise en veille avait interrompu la chaîne la nuit du 12/10.
  Volume : `rebuild_audio` fait un `loudnorm` en DEUX passages (mesure puis correction linéaire) — en un passage, le short 5
  (19 s) sortait à -17,6 LUFS ; ne jamais lancer deux chaînes `polish`/`render` sur les mêmes shorts en même temps.
- E22 (épisode déjà monté, 1080p, 14/10/2026) : la transcription du 05/10 a des horodatages décalés de 0,3 à 0,5 s par
  rapport au son -> les coupes faites à la main se placent sur l'ÉNERGIE du micro (`work/audio16k.wav`, creux réels), pas sur
  les mots de Whisper. Une phrase dite dans un blanc et absente de la transcription normale (« C'était le début, en fait »,
  short 1, 1202,86–1203,85) n'est retirée ni par `ctc` (le verbatim l'aligne comme du texte) ni par `fillers` : la lire dans
  « Ce qu'on entend » du rapport et couper à la main. Après une retouche de `segments` : `build --only N --force` (sinon le
  contrôle de synchro compare un ancien son : « son différent de la source »).
- **Retours d'Arthur sur les shorts E22 (14/10/2026)** — « Thomas coupe la parole à l'invité, il faut pas ; ça sert à rien de
  mettre l'image et le son de Thomas qui acquiesce » ; « les phrases ont tendance à être coupées trop tôt et il y a un bruit de
  bouche à la fin » ; « fais plus de boucles de vérification QA » ; « fais preuve de bon sens » :
  - **Qui est à l'image** (épisode DÉJÀ MONTÉ : l'image vient du monteur, qui insère des plans de 1,5 s sur Thomas qui écoute) :
    `strict.listener_shown` reconnaît le visage seul à l'écran (SFace vs `assets/host_face.jpg`, toutes les 0,25 s) et le
    compare à qui parle (`work/diarized_words.json`) -> `qa` ÉCHEC « on voit Thomas pendant que l'invité parle » (cache
    `qa/qa_image_NN.json`). Correction automatique seulement au bord d'un morceau ; au milieu, Claude recoupe À LA MAIN sur des
    silences voisins (mots alignés + énergie), quitte à retirer la phrase entière : jamais trancher une phrase de l'invité.
    E22 : plans de Thomas 1201,625 / 1216,625 / 1230,625 / 1482,625 (+1,5 s), retirés.
  - **Rythme des raccords internes** (`strict.join_flow_problems` / `fix_join_flow`, étape de `polish` + chaque tour de boucle +
    `qa`) : retrait < 0,35 s en pleine voix = recollé (« il y ‖ a », 0,14 s) ; fin de morceau en pleine voix sans « euh » tenu
    derrière = fin de mot tranchée -> retrait court (< 0,5 s) recollé, retrait long (vraie hésitation, « ok ‖ bah… si », 1,47 s)
    JAMAIS remis : la fin est prolongée jusqu'au creux qui finit le mot (sinon ATTENTION « à écouter »). `ctc` : retrait réel
    ≥ 0,35 s (0,26 s passaient). `fillers` prenait les voyelles allongées de Quentin pour des « euh ».
  - **Bruit de bouche** après la dernière voix (`strict.tail_noise` : son bref ≤ 0,08 s isolé dans la traîne) -> fin avancée
    (`fix_tail_noise`), `qa` ÉCHEC sinon. E22 short 2 : claquement à 1503,58.
  - Boucle de `polish` : **10 tours** (6 avant). Une réaction de l'invité (« ok, fine ») n'est pas une réaction vide : la garder.
  - Aperçu avec l'outro pour la validation : `short_outro.append(apercu, outro_short/outro_9x16.mp4, …_avec_outro_apercu.mp4)`.
- **Retours de Thomas sur le short 1 E22 (15/10/2026)** (« c'est important de bien les mapper, c'est toute la différence de
  le faire avec un pro ») et d'Arthur (« enlève le plan avec Thomas à la fin, ça n'apporte rien ») :
  1. « Le bandeau est un peu en overlap de son menton, à descendre » -> `compose._face_bottom` mesure le bas des visages dans
     la vidéo recadrée pendant l'accroche ; bulle-titre ET sous-titres descendent d'autant (`hook.face_margin` 0,025 H,
     plafond `hook.max_caption_y` 0,80 H). Vaut pour tous les shorts.
  2. « À 0:07 le mot "métiers" est complètement croppé » : la coupe avait été posée sur le changement de plan (Thomas à
     l'image), dans un micro-creux du mot. Règle : un mot n'est JAMAIS tronqué pour une raison d'image ; on recoupe sur une
     vraie fin de mot plus tôt (« …déployer des agents. ‖ Mais t'inquiète… »). `strict.join_flow_problems` contrôle aussi les
     fins de morceau avant un SAUT de passage (> 3 s) : voix au point de coupe ou juste après -> ÉCHEC (`hard`), fin prolongée
     jusqu'à la fin du mot si possible.
  3. « On peut arrêter à "t'es mort" » : le short finit sur la CHUTE, rien après (règle dans `guidelines.md` pour la
     sélection et dans `config/review_checklist.md`).
  4. Dernière image : elle reste figée ~0,4 s pendant le fondu vers l'outro ; le montage passait sur Thomas 0,02 s avant
     la fin -> `listener_shown` contrôle la DERNIÈRE image contre l'auteur de la dernière phrase (pas celui qui va parler
     ensuite) et `fix_listener_shown` coupe juste avant le plan. Durées des morceaux comptées à l'image près, comme `compose`.
  Chaque retour (Arthur, Thomas, l'équipe) = règle généralisée + test dans `scripts/test_qualite.py` + note ici.
- **Retours d'Arthur du 15/10/2026 (suite, shorts E22)** :
  1. « Le bandeau blanc du début overlap encore le menton » : `compose._face_bottom` ne mesurait que 8 images ; la tête qui
     s'abaisse entre deux mesures passait sous la bulle (mesuré 1038 px, réel 1074). Désormais une image toutes les 0,2 s sur
     toute la durée de la bulle, marge `hook.face_margin` 0,03 H ; vérifié sur E22 : 59 à 63 px entre le bas du visage et la bulle.
  2. « Le tout début du short 2 est saccadé » : les rushs et montages sont en **24 i/s**, les shorts étaient en 30 : une image
     sur 5 doublée (zéros réguliers dans la différence d'images), à-coups sur les mouvements de tête, amplifiés dans l'aperçu
     12 i/s (cadence irrégulière 2-3-2-3). **Les shorts sont désormais en 24 i/s** (`fps: 24` dans brand.yaml, = teaser et
     épisode ; l'aperçu 12 i/s en est exactement la moitié) ; `short_outro` rend l'outro à la même cadence (`fps` de la marque,
     inclus dans l'empreinte) et `append` garde celle du short (jamais de reconversion 24 -> 30). Changer de cadence = refaire
     l'outro (`outro --force`) et `build --force`.
  3. Bug révélé par le passage à 24 i/s : un raccord posé à 2 ms du début d'un mot coupait aussi avant le mot suivant (bloc
     « ET » seul, 0,14 s) -> `captions.group_words` : tolérance des deux côtés du raccord (test dédié).
  4. Liens donnés à Arthur : toujours depuis la RACINE du projet (`EPISODES/…`), jamais relatifs à un sous-dossier : mon dossier de
     travail avait changé et les liens ne s'ouvraient pas ; donner aussi le chemin Windows complet du dossier.
  5. Une autre session renumérote les épisodes pendant qu'on travaille (Mendo E21 -> E22, Coty E22 -> E23) : relire `ls EPISODES/…`
     avant de donner un chemin, ne jamais le recopier d'un message précédent.
- **Coupes de phrase seulement** (Arthur, 19/10/2026, comparatif du short 1 E22 en 3 versions, 6 coupes / 3 coupes / aucune :
  « les cuts du premier ne sont pas assez fluides, ça fait trop saccadé, il faudrait un entre-deux » puis, sur la version à
  3 coupes : « c'est mieux, ça saccade moins sans être trop long, généralise la règle ») : chaque retrait d'un « euh » DANS
  une phrase fait sauter la tête sur la même caméra et casse l'intonation. Désormais on coupe entre deux phrases ou pour
  retirer des mots (réplique de l'autre, répétition, phrase hors sujet, plan de celui qui écoute) ; dans une phrase, seules
  les hésitations ≥ 1,6 s sont retirées (`montage.long_hesitation`, 0 = ancien comportement). `strict.merge_phrase_cuts`
  (étape « phrase » de `polish`, après `ctc`) recolle tout retrait < 1,6 s qui ne contient aucun mot de la transcription
  normale (mots recalés par CTC), ou un seul petit mot de faux départ (« procurement, euh, sur ‖ la moitié »), sauf s'il est
  répété juste après. E22 : short 1 de 6 à 3 coupes (25 -> 28 s), short 2 de 6 à 2 coupes. Test `test_coupes_de_phrase_seulement`.
  Versions comparées : `EPISODES/ai-corner/E22_quentin-amaudry_mendo/travail/comparatif/`.
  Conséquences trouvées par la relecture le même jour : (1) un « euh » gardé est rattaché par Whisper au mot SUIVANT, qui
  s'affichait trop tôt (« UN » 1,5 s avant d'être dit) -> `caption_check.realign` recale chaque mot sur le son du montage (CTC)
  quand l'écart dépasse 0,3 s ; (2) une reprise posée 0,4 s trop tard avait retiré « c'est la » (short 2 : « …à une
  entreprise. ‖ réalité de ce qui… ») sans qu'aucun contrôle le voie -> `strict.words_cut_in_phrase`, ligne « mots dans les
  phrases » de `qa` (ATTENTION). Tests `test_sous_titre_recale_apres_une_hesitation_gardee`, `test_mots_retires_au_milieu_d_une_phrase`.
  **Validé comme référence** (Arthur, 19/10/2026, sur les finaux E22 : « comme ça c'est parfait, c'est le juste milieu entre
  trop de montage et pas assez, c'est bien fluide, formalise ce qui fait que c'est bien monté ») : les 6 règles sont dans
  [docs/BONNES_PRATIQUES.md](docs/BONNES_PRATIQUES.md) § « Le juste milieu du montage » ; `qa` mesure le rythme
  (`strict.cut_rhythm` : une coupe toutes les 6 s au plus en moyenne, sinon ATTENTION « trop saccadé ») ; brief de sélection
  (`guidelines.md`) et checklist du relecteur mis à jour. Test `test_rythme_des_coupes_juste_milieu`.
- **Shorts 3 à 5 E22 (19–20/10/2026), passages découpés à la main** — ce que la chaîne automatique abîmait, corrigé :
  1. `ctc` prenait de vrais mots pour des hésitations (« se ‖ poser », « étaient ‖ sur un repo », « tu testes ») et `verify`
     recalait des coupes à la main sur la fin de phrase PRÉCÉDENTE (perdu : « la souveraineté technologique », « deux, des
     process ») -> `strict._lost_words` : un retrait court qui emporte de vrais mots de la même personne, sans répétition, est
     recollé ; passages coupés à la main = `checks` posés (« manuel ») pour ne pas repasser tighten / verify / fillers / ctc.
  2. Coupe VOULUE (réaction de l'autre absente de la transcription : « Exactement », « C'est vrai ») : `keep_cut: true` sur le
     morceau ; ni `merge_phrase_cuts`, ni `fix_join_flow`, ni la boucle (raccord « dans un mot ») ne la recollent.
  3. Épisode déjà monté : une retouche de `segments` gardait l'ANCIENNE découpe (`source.mp4`) sans `--force` -> empreinte des
     passages `assets/source.stamp` (comme `source.multicam.stamp`).
  4. Plan qui ANTICIPE la réponse (le monteur passe sur Thomas ≤ 0,5 s avant son premier mot) : accepté par `listener_shown`
     (`strict.ANTICIP`) ; le relecteur le signale quand même : à valider par Arthur.
  5. Bulle-titre de 3 lignes (> 46 caractères) : les sous-titres passaient dessus pendant toute l'accroche -> `compose` descend
     les sous-titres d'une ligne par ligne en plus (~23 caractères par ligne, lignes équilibrées).
  6. Sous-titres : `caption_fixes` par clip ({"mots entendus": "mots justes"}, appliqué aux sous-titres ET à l'écoute) pour un
     mot que Whisper ne comprend jamais (« là tu fais × IA » entendu « foi et aïe ») ; ponctuation seule (« ? ») collée au mot
     d'avant ; `group_words` revoit le reste d'un bloc dont les mots sont passés un à un au suivant (« DE ROUTE » seul 0,3 s).
  7. Un plan du monteur sur l'écoutant au milieu de la CHUTE ne se coupe pas (short 5 : Quentin 1,4 s pendant « …ça te
     décuple ») : finir avant, sur une fin de phrase, et le dire à Arthur.
  Tests : `test_mot_perdu_dans_une_coupe_courte_remis`, `test_plan_qui_anticipe_la_reponse_accepte`, `test_coupe_voulue_jamais_recollee`.
  8. Retours d'Arthur (20/10/2026) : short 5 « finis sur "ça te décuple" » (plan de Quentin accepté) -> `listener_ok` du clip
     ([[début, fin]] en temps source) : plans de l'écoutant VALIDÉS, ignorés par `qa.listener_runs` et la boucle ; short 3 « à
     17–18 s une coupure bizarre, un changement de plan inutile » : la coupe d'un « Exactement » tombait 0,1 s après un
     changement de plan du monteur et laissait UNE image de l'autre plan -> coupe retirée. Règle : ne jamais poser une coupe à
     moins de ~0,5 s d'un changement de plan de la source (fragment de plan visible) ; mieux vaut garder une réaction discrète.
  9. Fins prolongées à la demande d'Arthur (20/10/2026 : « continue le short après "ça te décuple", j'ai l'impression qu'il
     n'avait pas fini » ; short 3 « on dirait qu'il n'a pas fini de développer son idée », « mais pas un short trop long ») :
     la fin d'une idée = jusqu'à ce que l'orateur passe la parole ou change de sujet, pas la première phrase forte. Le relecteur,
     lui, préfère la chute la plus forte : en cas de désaccord, c'est l'avis d'Arthur qui compte. Si le monteur passe sur
     l'écoutant pendant les tout derniers mots : `freeze_from` du clip (temps source) = l'image est FIGÉE sur celui qui parle à
     partir de cet instant, le son continue (`compose`, empreinte de découpe comprise). Sous-titres : `caption_check.realign`
     ne déplace jamais un mot au-delà de ses voisins (« BONNE VRAIE » inversés), instants des mots strictement croissants.
- **Relecture « bon sens » en fin de `polish`** (Arthur, 15/10/2026 : « rajouter une couche agent par-dessus qui juge avec bon
  sens la vidéo entière » -> « oui fais ça ») : `cli._polish_review` lance `review` (Claude Opus SANS contexte) sur chaque short
  après le contrôle des aperçus ; il reçoit des planches SERRÉES de tout le short (`review.dense_sheets` : une image / 0,5 s
  avec l'instant, dernière image marquée FIN), un gros plan de l'accroche, « ce qu'on entend », qui parle, ce que l'épisode
  dit juste avant et juste après, et la section `short` de `config/review_checklist.md` (tous les retours validés).
  `--no-review` pour s'en passer. ~15 k tokens d'entrée, ~0,3 $ par short. Test à l'aveugle sur l'ancienne version du short 1
  E22 : il a retrouvé SEUL les 3 retours de Thomas (fin après la chute, dernière image sur Thomas, bulle sur le menton) +
  « Attends, là » en ouverture, « …qu'un seul » sans complément, un « TU » invisible. Ses défauts sont TRIÉS par Claude
  (bon sens) : corriger ce qui est prouvé, remonter le goût à l'équipe ; une accroche validée par l'équipe ne se change pas
  sans elle. Sous-titres (trouvé par lui) : bloc affiché < 0,35 s fusionné avec le suivant, dernier mot d'un bloc qui ne
  resterait pas 0,35 s à l'écran passé au bloc suivant (`captions.group_words`).
- Pistes restantes de la recherche (si des défauts restent) : **Smart Turn v3** (pipecat-ai, BSD-2, ONNX
  8 Mo, français, ~12–100 ms CPU) = probabilité que l'orateur ait FINI sa phrase, d'après la prosodie, à chaque fin
  d'extrait ; **alignement forcé CTC** (wav2vec2 français `bofenghuang/asr-wav2vec2-ctc-french`, Apache-2.0, Viterbi en numpy,
  sans torchaudio) pour la fin exacte du dernier phonème ; énergie 2–8 kHz pour les fins en /s/ /ʃ/. À éviter : WhisperX et
  stable-ts (torchaudio), ctc-forced-aligner (modèle MMS non commercial), CrisperWhisper (poids non commerciaux), détecteur de
  tours LiveKit (licence liée à LiveKit).
- **Anti-régression** : `python scripts/test_qualite.py` (sans pytest, ~1 min) — chaque défaut trouvé devient un test (date +
  phrase d'Arthur). À lancer après toute modification de `captions.py`, `strict.py`, `verify.py`, `fillers.py`, `qa.py`.

## Motion design discret du teaser (test du 09/10/2026 : « ajoute du motion design aux couleurs d'AI Partners, quelque
chose de subtil, que ça ne fasse pas trop »)

- Section `motion:` (defaults : désactivée ; `teaser.motion` d'AI Corner : activée), `compose._motion_ctx` + template :
  1. carte invité à 0,6 s pendant 3,2 s, **du côté de l'invité dans le plan large** (`framing.host_side` -> côté
     opposé) : nom en capitales Metropolis Bold, filet bleu #258AF3 qui se trace, rôle en Metropolis Regular
     (`clip["guest_role"]` dans teaser_clip.json) ;
  2. chiffre-clé qui se compte (0 -> valeur en 0,9 s) en haut à droite sous le logo, au moment où le mot est entendu
     (`clip["stats"]` : [{match, value, prefix, label}], ex. « PLUS DE / 3 000 / AGENTS IA ») ;
  3. sons Pixabay (`assets/sfx/`, licence dans CREDITS.md) : whoosh court sous chaque zoom-flou (gain 0,25 ≈ -31 dB),
     fin d'une montée (riser) sur les 2,4 s avant la carte de fin (0,15 ≈ -30 dB) — ≈ 13 dB sous les voix.
- **Décision d'Arthur (09/10/2026, après le test) : « on va garder que la guest card »** -> `stats` et `sfx` désactivés
  dans `teaser.motion` (code conservé, réactivable) ; seule la carte invité reste. Noté dans docs/TEASER_FRAMEWORK.md.
- Jamais : glitch, citation plein écran, mur de logos, plus d'un élément graphique en plus des sous-titres et du logo.
- Nombres découpés par Whisper (« 3 » « 000 ») recollés dans `caption_check._listen` (sinon « DE 3 3000 agents »).

## Aperçus en MP4 (retour d'Arthur, 08/10/2026 : « les aperçus dans HyperFrames buguent à chaque fois »)

Le Studio HyperFrames ne suffit pas pour valider : donner à Arthur un MP4 brouillon à ouvrir dans son lecteur
(`preview --mp4 --clip N` -> `EPISODES/…/travail/apercus/clip_NN_…_<fmt>_apercu.mp4` ; épisode : `episode-render --proxy`, avec
`--minutes 2` pour juger teaser + raccord + volumes). Le lien Studio peut être donné en plus. Lien cliquable vers le
fichier dans la réponse. Toujours un aperçu avant le rendu final.
- Vitesse (Arthur : « fais le genre en 240p pour que ce soit rapide sur la phase d'itération ») : HyperFrames ne rend
  jamais plus petit que la composition (`--resolution` ne fait qu'agrandir) et réduire après coup ne gagne rien ; le
  coût est par image -> aperçu à 12 i/s (`preview --mp4 --fps 12`, défaut) en brouillon : short de 49 s en 2 min 30.

## Fins d'extraits : jamais pendant que quelqu'un parle + respiration (retour d'Arthur, 08/10/2026)

« Faut jamais que tu coupes avant que quelqu'un ait fini sa phrase, laisse même un mini temps à la fin pour que ça ne
fasse pas effet coupé — et ça vaut pour toutes les formes de vidéo : teaser, short, podcast entier. »
- `verify.pad_end(wav, t)` : la voix est finie au premier silence ≥ 0,12 s (< 20 % du niveau de parole — le souffle
  du micro de l'invité monte à ~10 %) ; fin = cet instant + 0,35 s, sans jamais atteindre la voix suivante (- 0,08 s) ;
  ne raccourcit jamais ; voix qui continue > 1,2 s = phrase pas finie -> inchangé.
- Blanc trop long en fin d'extrait (Arthur, 09/10/2026 : « après "top-down avec du leadership" il y a un petit blanc
  qui n'est pas ouf » — 1,4 s) : `verify.trim_tail` ramène tout silence > 0,5 s après la dernière voix à 0,35 s
  (`episode-plan` sur chaque fin d'extrait du teaser) ; `qa` signale un blanc de fin > 0,6 s.
- Appelé partout : `trim_edges` (fin de chaque short et de chaque extrait du teaser), `episode.clean_join_starts`
  (fin de chaque partie du montage complet et fin de l'épisode).
- Cas E23 : teaser « …en productivité » coupé sur la dernière syllabe (« -té » jusqu'à 1294,94, coupe à 1294,85) ;
  fin de l'épisode coupée dans « À bien-tôt » (3058,97 -> 3059,42).

## Volume et musique du teaser (retour d'Arthur, 08/10/2026)

- « Le teaser avait un volume trop fort par rapport au reste » : teaser rendu à -17 LUFS, micro brut du corps à -37.
  `episode.assemble` normalise désormais CHAQUE partie séparément à -16 LUFS avant de les enchaîner.
- Musique d'ambiance sous le teaser : `teaser.audio.music` (brand.yaml, fichier dans `assets/music/`), « vraiment en
  léger, qu'on entende surtout les invités » : `music_volume: 0.08` pour une piste à -16 LUFS (≈ -22 dB sous les
  voix) ; elle s'éteint pendant la carte de fin. E23 : « Driving Momentum ».
- Teaser et corps sont rendus SÉPARÉMENT (`renders/teaser.mp4` ; morceaux du corps en cache dans
  `work/episode/pieces_*`) : une retouche du teaser = nouveau rendu du teaser (~10 min) + réassemblage (~5 min,
  sans réencoder le corps). Supprimer/renommer `renders/teaser.mp4` pour forcer son nouveau rendu.

## Contrôle « à l'oreille » : `verify` (retour d'Arthur, 07/10/2026 : « des euh qui restent, des phrases coupées trop
tôt, un bégaiement au début — rajoute une vérification »)

- La transcription normale nettoie le texte : « euh », bégaiements, mots coupés y sont invisibles. `clipper/verify.py`
  retranscrit chaque passage en VERBATIM (Whisper + `initial_prompt` plein d'hésitations, 0,4 s avant / 0,6 s après)
  et repère : fillers (`FILLERS`), « enfin » entre virgules (`HEDGES`), mots répétés, mot à cheval sur le début ou
  la fin. Sur E23 il a retrouvé exactement ce qu'Arthur avait entendu.
- Correction (`fix_segment`, `check_and_fix`, 2 passes) : coupes posées au point le plus SILENCIEUX du micro
  (`_quiet`) — les horodatages verbatim d'un « euh » bougent de ±0,1 s d'une passe à l'autre ; voisins pris dans
  l'ordre des mots (un « euh » mal horodaté avait emporté « refonte ») ; morceaux d'un même passage jamais chevauchants.
- Garde-fou : un passage qui garde un mot coupé (« euh » collé aux mots, aucun silence) -> short : coupe d'origine
  (`on_fail="restore"`) ; teaser : extrait retiré et remplacé par la réserve du LLM (`backup`), enchaînement final en
  alternance animateur / invité (`teaser_clip`).
- Shorts : `python -m clipper verify … --fix` après `tighten`, avant `build`. Coût ≈ 1,5× la durée contrôlée (CPU).
- `trim_edges` (3e retour, 07/10/2026 : « il commence sur la fin d'un mot, coupe la demi-seconde du début ») : un bord
  qui démarre par ≥ 0,2 s sans parole soutenue (blanc, souffle, fin de mot trop faible pour le seuil mais audible) est
  recalé 0,1 s avant la parole (fin : 0,15 s après) — mesuré sur l'énergie du micro, appliqué après les 2 passes.
- Fins de phrase (4e retour, 07/10/2026 : « des fois ça coupe avant qu'il ait terminé sa phrase ») : 2 extraits du
  teaser finissaient sur une virgule (« …de loin le leader, ‖ en tout cas, nous… »). Le verbatim seul NE SUFFIT PAS
  pour décider où une phrase finit : sa ponctuation et ses « euh » changent d'une transcription à l'autre (« venir. »
  puis « venir, et »). Méthode retenue (`verify.is_boundary` / `sentence_bounds` / `snap_extract`) : une frontière =
  ponctuation finale dans la transcription NORMALE (stable) + vraie pause mesurée dans le son (`pause_after` ≥ 0,25 s,
  silence = < 25 % du niveau de parole voisin, fenêtre élargie car les horodatages normaux sont décalés de 0,2–0,3 s)
  + mot suivant qui ne prolonge pas (et/donc/parce que… si pause < 0,5 s) ; changement d'orateur = frontière dès
  0,08 s de blanc. Extrait prolongé jusqu'à la prochaine frontière (≤ 8 s) ou ramené à la précédente, sinon écarté
  (teaser) / coupe d'origine (short). Cas de référence E23 : « venir ‖ et » non, « leader ‖ En tout cas » non,
  « l'autre ‖ Donc » oui, « productivité ‖ Le » oui, « réinternaliser ‖ Mais » oui, « consommateurs ‖ (1,6 s) donc » oui.
  Le verbatim (une seule transcription par extrait) ne sert qu'à retirer les « euh » à l'intérieur.
- Écoute finale (`verify.audit`) : l'audio est assemblé exactement comme au montage puis retranscrit d'un bloc ->
  « ce qu'on entend », ‖ à chaque raccord (`teaser_audit.txt`, `episode_plan.md`, sortie de `verify`) ; `audit_flags`
  signale un « euh » entendu ou un raccord au milieu d'un mot. C'est ce texte qu'on montre à Arthur.
- Whisper hallucine « Sous-titrage ST' 501 » sur le silence de fin : filtré (`HALLU`).

## « Euh » collés aux mots : `fillers` (retour d'Arthur, 08/10/2026, short 1 E23 : « faut que tu enlèves les euhhh,
l'invité le fait beaucoup donc c'est pas assez dynamique »)

- Ni `tighten` (trous entre mots) ni `verify` (verbatim) ne les voyaient : Whisper rattache le « euh » au mot voisin,
  qui dure alors anormalement longtemps (« humaine » 3,2 s, « qu'il » 1,7 s) et le verbatim ne l'écrit pas.
- `clipper/fillers.py` : un « euh » = VOYELLE TENUE (voix au spectre stable ≥ 0,2 s, flux spectral < 40e centile du
  passage). Chaque coupe (bords au point le plus silencieux à ±0,06 s) est VALIDÉE par la transcription normale du
  passage coupé : un mot dit une seule fois ne doit jamais disparaître (un mot répété peut perdre une occurrence) ;
  puis écoute (`audit`) : raccord au milieu d'un mot -> coupe annulée. Hésitation en début de passage : on démarre
  après ; deux « euh » collés : une seule coupe. Morceaux gardés ≥ 0,25 s.
- Commande : `python -m clipper fillers --only N` (sauvegarde `clips_before_fillers.json`), après `verify --fix`,
  avant `build`. Short 1 E23 : 41,8 -> 37,1 s, 4,7 s d'hésitations retirées, tous les mots gardés.

## Sous-titres « variante B » + réactions vides (retours d'Arthur, 09/10/2026)

- « On a choisi la variante B : bold capitals, mot-clé en serif italique minuscule jaune ; adoucis un peu la partie
  bold capital pour que ce soit plus fluide. » -> section `captions:` de brand.yaml (shorts ET teaser) : Metropolis
  **Bold** 700 (pas ExtraBold), capitales, `letter_spacing 0.025em`, aucun trait, ombre en dégradé, fondu mot à mot
  (`reveal: word`, 0,14–0,16 s) ; mot-clé = `fonts.keyword` Lora Italic 600, minuscules, ×1,14, #F2E86D
  (`captions.keyword_style`, appliqué par le template + `captions.py` pour la casse). Remplace le style DUST (Arimo)
  et le bleu des mots-clés du teaser. Variantes testées : `apercus/E23_teaser_sous-titres_{A,B,actuel}_apercu.mp4`.
- Mots-clés des shorts : choisis par le LLM s'il n'y en a pas (`captions.auto_keywords`, `caption_check.pick_keywords`,
  appelé par `polish`) : ~1 tous les 6–10 mots, mots porteurs de sens, copiés exactement.
- « Thomas dit "super intéressant", il faudrait pas ça, ça n'apporte rien » -> **jamais de réaction vide** (liste
  `fillers.REACTIONS` : super intéressant, ah ouais, exactement, d'accord, c'est clair…) : `fillers.drop_reactions`
  retire une réaction prononcée seule entre deux pauses (shorts : étape de `polish` ; teaser : `episode-plan`, et
  extrait entier retiré) ; `TEASER_PROMPT` l'interdit (le rôle « reaction » doit relancer avec du fond). E23 : le
  « Super intéressant. » du teaser (13:10) retiré.

## Sous-titres : double contrôle à l'écoute (retour d'Arthur, 08/10/2026 : « dans les sous-titres il oublie quelques
mots des fois, faudrait une sorte de boucle de double check »)

- Causes mesurées (short 1 E23) : la transcription NORMALE « nettoie » (« c'est », « en fait » ×3, « Et », « Donc »
  dits mais pas écrits) ; un mot à cheval sur une coupe n'était gardé que s'il tenait entier dans un morceau
  (« redéployer », « humaine » perdus après `fillers`) ; à l'inverse un bout de la phrase suivante (« Et puis ») non
  entendu était sous-titré.
- `compose` : mot gardé dans le morceau où on l'entend le plus ; puis `clipper/caption_check.py` (`captions.double_check`,
  défaut true) : l'audio du montage (assets/source.mp4) est écouté 2 fois en verbatim (2e écoute décalée de 0,7 s) ;
  seuls les mots entendus les DEUX fois comptent. Alignement : mot entendu absent -> ajouté ; ordre et horaires = ceux
  de l'écoute (la transcription normale est en avance de ~0,2 s) ; orthographe des sous-titres gardée pour les mots
  communs (noms propres) ; mot sous-titré non entendu au début, à la fin ou à ±0,4 s d'un raccord -> retiré. Contrôle
  final `missing` : rapport `clips/<clip>/captions_check.txt` (+ ajouts, - retraits, RESTE = écart non résolu).
- Coût ≈ 2 écoutes de la durée du clip (~1 min pour 40 s), mises en cache (`heard_words.json`).
- **Le sens avant tout** (Arthur, 30/11/2026, teaser E24 : « les sous-titres écrivent "il n'y a absolument pas" au lieu de "une IA
  absolument pas", crée un système qui vérifie le sens des trucs que tu écris pour pas que ça se reproduise ») : la transcription
  était juste, c'est la réécoute qui avait mal entendu deux fois et REMPLACÉ « Une IA, » (bloc « ~ » de `reconcile`). Deux couches :
  (1) `reconcile` ne remplace plus jamais un mot de sens de la transcription (hors `caption_check.SMALL` : petits mots, « en fait »,
  « c'est »…) par un mot entendu qui ne lui ressemble pas : le bloc est gardé tel quel (ligne « = … gardé » dans
  `captions_check.txt`) ; l'écoute peut toujours AJOUTER les petits mots oubliés ou retirer un bout de phrase voisine ;
  (2) `caption_check.sense_check` : Claude Sonnet relit le texte AFFICHÉ à côté de la transcription d'origine et signale ce qui
  fausse le sens (mot remplacé, négation, chiffre, nom propre, phrase absurde), en ignorant « euh », « en fait », ponctuation ;
  lignes « SENS : … » dans `captions_check.txt` -> `qa` ÉCHEC « sens des sous-titres » (boucle « à corriger ») ; mis en cache
  (`sense_check.json`, ~2 k tokens, ~0,01 $ par clip) ; `captions.sense_check: false` pour le couper. Test
  `test_reecoute_ne_remplace_jamais_un_mot_de_sens`.

## « Euh » et blancs : `tighten` (demande d'Arthur, 07/10/2026 : « enlève les euh, sans couper trop, pas saccadé »)

- Whisper n'écrit jamais les « euh » : ils sont dans les trous entre mots. `python -m clipper tighten` (clipper/tighten.py)
  mesure l'énergie du micro dans chaque trou ≥ 0,5 s, ne retire que les retraits ≥ 0,6 s (en dessous = respiration
  normale, retirer ferait saccadé), coupe dans des creux en gardant ~0,15 s, et crée un nouveau segment (zoom de
  jonction + nouveau bloc de sous-titres). Sauvegarde : `clips_before_tighten.json`. À lancer après `pick`/`check`, avant `build`.
- Limite connue : un « euh » collé au mot suivant (aucun creux entre les deux) n'est pas retiré.
- Vérifier à l'oreille les raccords (l'agent ne peut pas écouter) : le dire à Arthur avec les instants.

## Jamais de tiret cadratin (Arthur, 14/10/2026 : « ne jamais mettre le tiret que Claude met tout le temps, ça fait bizarre »)

Dans TOUT texte écrit pour l'équipe ou le public (mails, posts, carrousels, titres, descriptions, messages) : pas de « — » ni de
« – » ; virgule, deux-points, parenthèses ou deux phrases. Appliqué en code (`llm._no_dash` nettoie chaque réponse JSON du modèle)
et dans les briefs de `MARQUES/<marque>/` (rubrique « Ponctuation »). Les tirets « - » des mots composés restent.

## Retours d'Arthur = améliorations du process

Chaque modification demandée par Arthur se généralise : la traduire en réglage de marque/preset ou en code, la noter ici
(avec date et verbatim) et dans la mémoire, pour que les prochains épisodes en profitent sans qu'il ait à le redemander.
Exemples du 07/10/2026 : fin trop rapide -> `outro.duration: 3,5` (puis 7 s le 08/10) ; « euh » -> `tighten` ; lien d'aperçu vers un autre
short -> `preview` libère le port ; 16:9 inutile -> `formats: ["9x16"]` ; téléchargement coupé -> `fetch`.

## Fluidité des coupes (demande d'Arthur, 05/10/2026 : « moins de cuts, pas trop couper, plus fluide »)

- La détection de plans (`analysis`) voit de FAUSSES coupes dans des plans continus du montage source ; chacune
  recadrait le visage → saccades. `compose._smooth_plan` fusionne toute coupe détectée où la différence d'image
  de part et d'autre est faible (`_frame_diff` < `framing.false_cut_diff`, 15 ; vraie coupe ≈ 50–70, fausse ≈ 1–6).
  Flash < `min_flash` (0,5 s) : fusionné avec un voisin du même plan source seulement ; s'il est en toute fin de
  clip, la carte de fin démarre plus tôt et le masque (`outro_start`).
- Jonction de segments sur la même caméra = jump cut → `_punch_junctions` resserre le 2e morceau
  (`junction_punch: 1.15` dans aip-short), tenu jusqu'à la vraie coupe suivante. **AI Corner : AUCUN zoom dans les
  shorts** (Arthur, 08/10/2026 : « pour les shorts, ne pas mettre de zoom finalement ») : `framing.junction_punch: 1.0`
  et `framing.synthetic_punch: 1.0` (punch-in alterné sur les plans fixes longs, `reframe`) dans brand.yaml ; le
  teaser garde 1.15 / 1.18 + zoom lent (section `teaser.framing`). Les raccords sur la même caméra restent des coupes
  nettes (l'écran partagé est placé de préférence juste après un raccord pour les masquer).
- Peu de coupes ajoutées : `max_shot_len: 10` (AI Corner). Les vraies coupes de la source restent.
- Sous-titres : nouveau bloc à chaque jonction (`group_words(breaks=junctions)`).

## Qualité d'image (demande d'Arthur, 05/10/2026 : « il faut que ce soit en 1080p »)

- Un cadre 9:16 dans un master 1920×1080 ne fait que 608 px de large : agrandi ×1,8 (×2 en punch-in). Pour éviter
  d'empiler les pertes : `cut_segment` encode en CRF 10 (intermédiaire quasi sans perte) ; `media.reframe_video`
  applique le plan de caméras avec FFmpeg (crop + Lanczos + `render.sharpen`) en une vidéo au format de sortie
  (`assets/reframed_<fmt>.mp4`), jouée 1:1 par HyperFrames (`plan_render` = un seul plan plein cadre) ; rendu final
  `--crf 12` et `--video-frame-format png` (sinon images source en JPEG). Désactivé si `framing.slow_zoom` (le
  zoom lent reste animé par la timeline). Rendu ≈ 12× la durée du clip avec PNG.
- **Qualité maximale des shorts** (Arthur, 03/11/2026 : « render les en qualité max », shorts 1, 2 et 5 de E23 refaits avec le logo noir) : `render.crf: 10` (12 avant) et `short_outro.crf: 10` (14 avant, collure de l'outro, étiquettes Rec. 709 ajoutées) dans brand.yaml d'AI Corner. Gain surtout théorique : les rushs sont en 1080p, la source reste la limite. Refaire des shorts déjà validés : `build --only N --force` puis `render --only N --force` puis `outro --only N --force`, anciennes versions déplacées dans `archives/`. Les règles de `qa` ajoutées après le 14/10 (rythme des raccords, bruit de bouche, bloc de sous-titres < 0,35 s) peuvent passer en ÉCHEC des shorts validés AVANT elles (E23 shorts 1, 2, 5, 03/11/2026) : ce n'est pas une régression du rendu, à signaler à Arthur plutôt que de retoucher des coupes déjà validées.
- `-filter_complex_script` n'existe plus dans FFmpeg 9 : utiliser `-/filter_complex <fichier>`.
- La vraie limite reste la source : AI Partners a accès aux épisodes en 4K (octobre 2026) — toujours partir de la
  4K. `cut_segment` garde jusqu'à `render.max_source_height` (2160) lignes ; un cadre 9:16 y fait 1215 px de large.

## Parallélisme (pattern « split → parallèle → agrégation »)

- `select` : si `selection.angles` liste ≥ 2 angles, `select_clips` lance une passe LLM **par angle** en parallèle
  (`ThreadPoolExecutor`, chaque `claude -p` est un process), tague chaque candidat `angle`, cale tous les candidats
  (`snap_to_quotes`), écarte les recouvrements (`_dedupe`, > 40 % du plus court) puis un **jury** (`_jury`, appel
  court sans transcription) choisit et ordonne les n finalistes. `jury: false` = tri par score. Angles définis par
  marque dans `brand.yaml` ; vide = une passe unique (comportement d'origine).
- `build` : `ProcessPoolExecutor` (un processus par clip, `_build_one` dans cli.py : arguments simples, `Brand`
  rechargée dans le fils). **`clipper/__main__.py` garde `if __name__ == "__main__"`** (spawn Windows) — ne pas retirer.
- `render` : `ThreadPoolExecutor` sur des `npx hyperframes render` indépendants. `render.jobs` / `build.jobs` :
  `auto` = cœurs/4 (mesuré : 2 rendus en parallèle ≈ 1,6× plus vite sur 8 cœurs ; plus = contention).
- `posts` reste un appel unique par épisode (le modèle doit voir tous les clips pour varier les structures).
- Ne pas paralléliser `transcribe` (Whisper occupe déjà les cœurs) ni découper le transcript par tranches pour la
  sélection : les clips multi-segments ont besoin de l'épisode entier.

## Pièges connus (déjà résolus — ne pas réintroduire)

- `build` ne supprime QUE l'ancienne version d'un short de clips.json (même numéro, autre titre) — avant le 09/10/2026
  il supprimait aussi le teaser (99) et ses variantes, en plein rendu. Vidéo redécoupée (`recut`) -> `analysis.json`
  refait : sinon les visages de l'ancienne découpe cadrent la nouvelle (écran partagé vide en haut, short 1 E23).

- Téléchargements Dropbox : dans le navigateur, les fichiers de 13 Go se coupent vers 50 min (E23 : deux fois, les
  3 caméras à ~70 %) et restent sous leur nom final, illisibles (« moov atom not found »). `clipper/fetch.py` liste
  le dossier via `list_shared_link_folder_entries` (cookie CSRF `t`), puis télécharge en HTTP Range avec reprise.
  Les requêtes de téléchargement partent **sans** User-Agent de navigateur (sinon Dropbox renvoie sa page HTML).
- `claude -p` qui échoue avec un message vide : la cause est dans stdout (ex. « OAuth session expired » ->
  lancer `claude` dans un terminal puis `/login`). `TemporaryDirectory(ignore_cleanup_errors=True)` dans `llm.py` :
  sous Windows le dossier temporaire peut rester verrouillé à la sortie de `claude`.

- Aucune fenêtre chez Arthur (08/10/2026 : « arrête d'ouvrir des sessions Chrome, j'ai une pop Chrome souvent ») :
  `render._npx` lance npx avec `CREATE_NO_WINDOW` (pas de console qui clignote) ; le Chrome de rendu est invisible
  (`--headless=new`) ; `preview` n'ouvre plus le navigateur par défaut (`--open` pour le Studio) ; on ne laisse plus
  tourner de serveur Studio (`preview --stop`) puisque les aperçus sont des MP4. Ne pas utiliser le navigateur de
  l'utilisateur pour vérifier une vidéo : planches d'images (`qa`) et `npx hyperframes snapshot`.
- Windows (Smart App Control / contrôle des applications) peut bloquer le `chrome-headless-shell` téléchargé par
  HyperFrames (`spawn UNKNOWN`, doctor « Chrome failed ») : ne pas toucher au réglage de sécurité ;
  `render._npx` bascule automatiquement sur Chrome/Edge installés (`fallback_browser`) et `.env` peut fixer
  `HYPERFRAMES_BROWSER_PATH`. Pour un `npx hyperframes snapshot` lancé à la main, exporter cette variable.

- OpenCV ne lit pas les chemins accentués sous Windows → YuNet est chargé depuis un buffer (`analysis._detector`).
- HyperFrames refuse deux `index*.html` racine dans un même dossier → **un dossier projet par format**
  (`clips/<clip>/9x16/`, `16x9/`), `assets/` en lien symbolique/jonction vers `clips/<clip>/assets/`.
- `hyperframes lint` prend un DOSSIER, pas `-c`. `render` : `--output`, `--quality draft|looks|delivery`.
- Contrat HyperFrames : un `<video>` timé ne doit jamais avoir d'ancêtre timé (les wrappers `.slot`/`.cam`/`.pip`
  restent non timés et sont animés par la timeline) ; chaque `<audio>` a un `id` ; une seule timeline GSAP
  `window.__timelines["main"]` ; pas de `transform` CSS initial sur un élément tweené en `x/y/scale`.
- Deux `<video>` identiques (src/start/durée) déclenchent `duplicate_media_discovery_risk` → la caméra du bas
  en écran partagé a `data-media-start` décalé de 0,001 s.
- Passages fournis par l'équipe (timecodes + premiers/derniers mots) : commande `passages --file x.yaml` (calage par
  `snap_to_quotes`), puis compléter `turns` (qui parle : cadrage ET attribution dans les posts) et `hook_title`.
  Whisper peut rater une réplique quand deux personnes parlent en même temps (« C'est exactement ça », E22 44:38) :
  re-transcrire 20 s autour et insérer les mots dans `transcript.json`.
- Premier épisode en 4K pas encore testé (octobre 2026) : surveiller la durée de `build` (analyse des visages
  sur la 4K) ; si c'est trop lent, analyser une copie réduite et ne garder la 4K que pour le recadrage.
- Whisper coupe « c'est » en « c » + « 'est » → `transcribe.merge_fragments`. Il écorche les noms propres
  (« Modry » pour Amaudry, « iPartners ») : `transcribe --guest --company` + `transcribe.vocabulary` sont passés
  en `hotwords` à Whisper, puis `apply_corrections` (table `transcribe.corrections` + rapprochement approximatif
  réservé aux noms ≥ 5 lettres, jamais aux sigles : « Mais » ≠ MAIF). Il oublie souvent les points (d'où `end_text`).
- Le LLM cite parfois les bons mots avec un mauvais timestamp : `snap_to_quotes` cherche la citation près du
  timestamp puis dans tout l'épisode (les mots font foi). La réponse brute est gardée dans `EPISODES/…/travail/llm_raw.json`.
- Le master E20 d'AI Corner commence par un teaser déjà sous-titré (0–30 s) : à exclure des sélections
  (consigne dans guidelines.md + `--instructions`).
- Le locuteur actif par heuristique bouche est peu fiable (plans larges 720p) : la vérité vient des tours de
  parole du LLM + `--host-side` (l'animateur change de côté selon l'épisode).
- Pas de GPU sur ce PC : Whisper large-v3-turbo ≈ 0,4× la durée de l'épisode ; rendu HyperFrames ≈ 12× la durée
  du clip (images PNG, CRF 12), 2 rendus en parallèle.
- Backend LLM sans clé API : `claude -p --output-format json --tools ""` dans un cwd temporaire (`llm.py`).

## Vérifier une modification du montage

1. `python -m clipper build … --only 1` puis `npx hyperframes lint --json` dans le dossier format (0 erreur attendue ;
   les avertissements `composition_file_too_large` / `timeline_track_too_dense` sont normaux).
2. `npx hyperframes snapshot --at <instants> --no-end -o <dir>` et regarder les images (visages, sous-titres, PiP, outro).
3. Rendu complet seulement ensuite (`render --only 1 --force`).
