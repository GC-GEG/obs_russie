# Sources de la page test de l'Observatoire

La page test (`observatoire_test.html`) est produite à partir de `observatoire.html` (production), jamais modifiée.

    python3 tools/unpack.py     # extrait le gabarit de observatoire.html dans unpacked/
    python3 build/patch.py      # applique les treize passes (patch.py enchaîne patch_v2 à patch_v13)
    python3 tools/pack.py       # réécrit le gabarit dans site/observatoire_test.html

- `build/extra.css`, `build/assets.css` : styles ajoutés (hexagones, grain, mouvement réduit).
- `build/motion.js` : animations, étiquettes de pays, pictogrammes.
- `tools/pw.py` : serveur local + navigateur avec les données servies en local.
- `tools/parent.html` : page parente de test qui reproduit l'article du site, avec l'iframe pleine largeur entre deux blocs de texte.
  `tools/iframe_test.py` la copie dans `site/` et y charge `site/observatoire.html` (copier d'abord la page à tester sous ce nom).
  Il vérifie à 1440 et 390 px que la hauteur du cadre suit le contenu, volets du journal et méthodologie ouverts puis fermés.
- `tools/perf.py`, `tools/iframe_test.py`, `tests/*.py` : vérifications (fluidité, hauteur d'iframe,
  mouvement réduit, clavier, clics, étiquettes FR/IT, activité au repos, captures, maquettes).

Les scripts supposent la racine `/home/claude/work` (constante `ROOT`) : src/observatoire.html,
data/observatoire-data.json, repo/obs_russie (clone en lecture), site/, shots/.
Chaque remplacement de `patch.py` vérifie son nombre d'occurrences : si la page de production change,
le script s'arrête sur le remplacement à revoir au lieu de produire une page fausse.

## Passage en production
`i18n/i18n_production.py` est la version de `scripts/i18n.py` à mettre en place dans le même commit que la nouvelle
`observatoire.html` : elle retire la case « Faits antérieurs au 23 sept. ({{nPasse}}) » et la pastille « Avec les faits
antérieurs au 23 sept. », et ajoute le nouveau texte du premier chiffre clé, le résumé « dont N faits antérieurs » et « Copier le lien ».
Sans elle, `build_lang.py` s'arrête (une entrée de la page de production a disparu).
`i18n/build_lang_production.py` remplace `scripts/build_lang.py` dans ce même commit : il connaît le nouveau titre
(« Observatoire de la guerre politique en Europe ») et ne réduit plus la taille du titre, que la page française a déjà.

## Passe 41 (18/12/2026) : indexation
`tools/pack.py` ajoute au chargeur la balise `<meta name="robots" content="noindex, indexifembedded">` : Google n'indexe jamais la page seule
(adresse /iframes/ du site, copies de gc-geg.github.io) et compte son contenu dans la page WordPress qui l'intègre.

## Passe 42 (1/01/2027) : année du « Jour le plus chargé »
La tuile écrivait « 2026 » en dur. Elle affiche maintenant l'année réelle du jour record. Aucun texte nouveau, aucun changement visible tant que ce jour est en 2026.
