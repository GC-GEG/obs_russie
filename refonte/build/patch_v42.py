# Passe 42 (1/01/2027) : « Jour le plus chargé » affiche l'année réelle du jour record au lieu de « 2026 » écrit en dur (ok de Marin du 1/01).
# Sans effet visible tant que le record reste un jour de 2026. Aucun texte nouveau. (La passe 41 vit dans tools/pack.py.)
sub("dLab(dPeak) + ' 2026'", "dLab(dPeak) + ' ' + dateOfDay(dPeak).getFullYear()")
