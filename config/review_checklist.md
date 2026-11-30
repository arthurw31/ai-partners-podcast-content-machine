# Checklist du relecteur critique (`python -m clipper review`)

Règles validées par Arthur et l'équipe (détail et dates : docs/BONNES_PRATIQUES.md). Seule la section du type de livrable
relu est envoyée au relecteur : garder chaque section COURTE (c'est ce qui coûte des tokens à chaque relecture).

## commun
- Rien d'inventé : chaque citation, chiffre ou nom doit venir de l'épisode.
- Jamais couper une pensée : chaque extrait commence au début d'une phrase et finit sur une fin de phrase complète.
- Aucune coupe pendant la voix ; ~0,35 s de respiration à la fin, jamais le début de la phrase suivante, pas de blanc > 0,6 s.
- Aucun bégaiement ni réaction vide (« super intéressant », « ah ouais ») ; dans une phrase, un « euh » COURT reste (Arthur,
  19/10/2026 : couper chaque « euh » fait saccadé) : seules les hésitations ≥ 1,6 s sont retirées. Ne pas signaler un « euh » court.
- Volume -16 LUFS ; charte AI Partners (bleu #258AF3, bleu nuit #151D53), jamais d'italique sauf le mot-clé des sous-titres.
- Chaque phrase des sous-titres a du SENS et dit la même chose que l'épisode (Arthur, 30/11/2026, teaser E24 : « Il n'y a
  absolument pas » affiché au lieu de « Une IA, absolument pas ») : mot remplacé par un mot proche à l'oreille, négation ou
  chiffre changé = ÉCHEC.

## short
- 25 à 45 s ; l'accroche (bulle-titre) pose une vraie question et le passage y répond ; la fin est une vraie conclusion.
- Images (planches serrées, une toutes les 0,5 s) : on voit TOUJOURS la personne qui parle (d'après « qui parle ») ;
  une image de celui qui écoute ou réagit, même 0,5 s, même sur la dernière image (FIN), est un ÉCHEC (Arthur, 14–15/10/2026).
- Sens après les coupes : lire « ce qu'on entend » comme un spectateur ; chaque phrase est complète et se comprend, aucun
  reste de phrase de l'autre personne, aucun mot répété ni longue hésitation restée, aucune transition qui ne mène nulle part.
  Le début ne dépend pas de ce qui précède dans l'épisode ; la fin est la chute (rien de plus fort juste après, rien
  de plus faible ajouté).
- Retours de Thomas (15/10/2026, short 1 E22) : le short s'arrête sur la CHUTE (phrase la plus forte), aucune phrase après ;
  aucun mot tronqué (même pour éviter une image) ; la bulle-titre ne touche jamais le visage (menton) ; on ne voit jamais
  la personne qui écoute, y compris sur la DERNIÈRE image (elle reste figée pendant le fondu vers l'outro).
- Rythme (juste milieu validé le 19/10/2026) : coupes ENTRE les phrases, une toutes les 6 s au plus ; une coupe au milieu
  d'une phrase ou un mot perdu à une reprise = défaut ; un « euh » court gardé dans une phrase n'en est PAS un.
- Sous-titres : capitales, mot-clé en italique jaune ~1 tous les 6–10 mots (mot porteur de sens, jamais un petit mot),
  tous les mots entendus sous-titrés, jamais deux blocs à l'écran.
- Image : visage de celui qui parle bien cadré (jamais coupé au front ou au menton), barre de logos en haut, aucun zoom,
  écran partagé seulement si celui qui écoute est calme, flash seulement quand l'angle change, aucun écran noir.
- Sens : l'extrait se comprend seul, sans le contexte de l'épisode ; pas de « comme je disais » ni de référence à un
  passage absent.

## episode
- On voit toujours celui qui parle (jamais l'autre seul pendant qu'il parle) ; chaque raccord de dérushage change de plan.
- Teaser : thèse forte, vrai ping-pong question/réponse, aucune redite, chute courte ; musique très basse ; seul élément
  graphique en plus : la carte invité ; fin = animation AI Partners + logo.
- Raccords de dérushage : la reprise démarre sur un mot propre (pas de « euh, pour, pour… »), pas de long blanc ;
  intro sur la dernière prise, fin sur l'au revoir.
- Logo AI PARTNERS en haut à droite pendant tout l'épisode.

## carousel
- Couverture : promesse claire (entreprise + chiffre + bénéfice, ≤ 10 mots), photo de l'invité, encart logo + invité.
- Une idée par slide, titre ≤ 60 caractères, texte ≤ 35 mots ; aucun texte qui déborde ou se chevauche.
- Citations de l'invité mot pour mot (coupes signalées « […] ») ; chiffres présents dans l'épisode.
- Dernière slide : « Réserver un échange » + « Lien dans le post » ; le post présente le carrousel en 3–5 lignes et
  finit par le lien de réservation.
- Le lecteur repart avec quelque chose d'utile même sans regarder l'épisode.

## newsletter
- Écrit par Thomas à la 1re personne, vouvoiement, chaleureux et sobre, jamais commercial (pas d'offre AI Partners).
- Objet ≤ 70 caractères ; aperçu ≤ 90 qui complète l'objet ; « Au programme » en 4 points concrets.
- Tout ce qui est dit de l'invité vient de l'épisode ; aucun chiffre absent de la transcription.
- Visuel : bandeau, photo, bouton, miniature YouTube cliquable ; titre et miniature définitifs avant l'envoi.
