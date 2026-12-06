# Passe 39 (6/12/2026) : le bandeau « Mise à jour » affiche la date de la dernière veille (demande de Marin du 6/12).
# Champ « veille » (AAAA-MM-JJ) en tête des données. S'il manque ou est mal formé, la page garde le calcul d'avant
# (Date entrée et colonne Q). La date la plus récente des trois l'emporte, le bandeau ne recule donc jamais.
sub("      lastUpdate: D ? fDot(EV.reduce((m, e) => (e.maj && e.maj > m ? e.maj : m), lastEntry)) : '…',",
    "      lastUpdate: D ? fDot(EV.reduce((m, e) => (e.maj && e.maj > m ? e.maj : m), "
    "/^\\d{4}-\\d{2}-\\d{2}$/.test(D.veille || '') && D.veille > lastEntry ? D.veille : lastEntry)) : '…',")
