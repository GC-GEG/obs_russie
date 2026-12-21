#!/usr/bin/env python3
"""Surveillance de la mise à jour des données (revue C2).

Lancé à la fin de chaque exécution de update-data.yml, même en cas d'échec.
Ouvre une issue sur le dépôt quand un problème apparaît, et la ferme seule
quand il disparaît. GitHub envoie une notification à chaque issue ouverte.

Surveillances :
- « Publication bloquée » : la génération de observatoire-data.json a échoué
  (ligne invalide, baisse suspecte, feuille illisible) ou l'envoi vers le dépôt a échoué.
  Le site garde l'ancienne version.
- « Traductions incomplètes » : DeepL a échoué ou manque, des textes restent en français
  dans les versions italienne et espagnole.
- « Grosse retraduction à valider » : un passage aurait envoyé à DeepL plus que le plafond de
  translate_data.py. Rien n'est envoyé tant que translations/forcer.txt n'existe pas.
- « Quota DeepL bientôt épuisé » : le total des caractères envoyés depuis le premier envoi dépasse
  SEUIL_QUOTA % du forfait (ligne « DeepL total : … (Z %) » écrite par translate_data.py). Le compteur
  /v2/usage, mensuel, n'est donné qu'à titre d'information. Sans limite dans translations/total.json
  (clé du Grand Continent depuis le 21/12/2026), la ligne n'a pas de pourcentage et cette alerte ne sonne pas.
- « Lancement depuis Master arrêté » : plus aucun lancement manuel (workflow_dispatch)
  depuis SEUIL_HEURES heures. Vérifié par l'exécution planifiée de la minute 17 seulement.

Variables d'environnement : GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_EVENT_NAME,
GITHUB_SERVER_URL, GITHUB_RUN_ID, BUILD_OUTCOME et PUBLISH_OUTCOME (success, failure, skipped),
BUILD_LOG et TR_LOG (journaux de génération et de traduction).
Aucune dépendance : bibliothèque standard uniquement.
"""
import json, os, re, sys, urllib.error, urllib.request
from datetime import datetime, timezone

PREFIXE = "[Surveillance] "
BLOQUEE = PREFIXE + "Publication bloquée"
TRADUCTIONS = PREFIXE + "Traductions incomplètes"
MASTER = PREFIXE + "Lancement depuis Master arrêté"
QUOTA = PREFIXE + "Quota DeepL bientôt épuisé"
SEUIL_QUOTA = 85
PLAFOND = PREFIXE + "Grosse retraduction à valider"
SEUIL_HEURES = 3
WORKFLOW = "update-data.yml"
API = "https://api.github.com"


def api(methode, chemin, corps=None):
    req = urllib.request.Request(
        API + chemin, method=methode,
        data=json.dumps(corps).encode() if corps is not None else None,
        headers={"Authorization": "Bearer " + os.environ["GITHUB_TOKEN"],
                 "Accept": "application/vnd.github+json",
                 "X-GitHub-Api-Version": "2022-11-28",
                 "User-Agent": "observatoire-bot"})
    with urllib.request.urlopen(req, timeout=30) as r:
        texte = r.read()
        return json.loads(texte) if texte else None


def lire(chemin):
    try:
        return open(chemin, encoding="utf-8").read() if chemin else ""
    except OSError:
        return ""


def issues_ouvertes(depot):
    """{titre: issue} pour les issues ouvertes de la surveillance."""
    out = {}
    for page in range(1, 4):
        lot = api("GET", f"/repos/{depot}/issues?state=open&per_page=100&page={page}")
        for i in lot:
            if "pull_request" not in i and i["title"].startswith(PREFIXE):
                out.setdefault(i["title"], i)
        if len(lot) < 100:
            break
    return out


def signaler(depot, ouvertes, titre, texte):
    """Ouvre l'issue, ou ajoute un commentaire si le détail a changé depuis le dernier message."""
    i = ouvertes.get(titre)
    if i is None:
        api("POST", f"/repos/{depot}/issues", {"title": titre, "body": texte})
        print(f"Issue ouverte : {titre}")
        return
    derniers = api("GET", f"/repos/{depot}/issues/{i['number']}/comments?per_page=100")
    dernier = derniers[-1]["body"] if derniers else i.get("body") or ""
    if premieres_lignes(dernier) != premieres_lignes(texte):
        api("POST", f"/repos/{depot}/issues/{i['number']}/comments", {"body": texte})
        print(f"Issue #{i['number']} complétée : {titre}")
    else:
        print(f"Issue #{i['number']} déjà ouverte, rien de nouveau : {titre}")


def premieres_lignes(texte):
    """Le détail sans la ligne de lien vers l'exécution, pour ne pas commenter à chaque heure."""
    return "\n".join(l for l in texte.splitlines() if not l.startswith("Exécution :")).strip()


def clore(depot, ouvertes, titre, texte):
    i = ouvertes.get(titre)
    if i is None:
        return
    api("POST", f"/repos/{depot}/issues/{i['number']}/comments", {"body": texte})
    api("PATCH", f"/repos/{depot}/issues/{i['number']}", {"state": "closed", "state_reason": "completed"})
    print(f"Issue #{i['number']} fermée : {titre}")


def erreurs_generation(log):
    """Lignes utiles du journal de build_data.py (les problèmes, ou la dernière ligne)."""
    lignes = [l.rstrip() for l in log.splitlines() if l.strip()]
    utiles = [l for l in lignes if l.lstrip().startswith("- ") or "rien n" in l or "Impossible" in l
              or "En-têtes" in l or "attendu" in l or "reçu" in l or "Feuille vide" in l or "non défini" in l]
    return (utiles or lignes[-5:])[:40]


def problemes_traduction(log):
    return [l.strip() for l in log.splitlines() if "erreur DeepL" in l or "restent en français" in l]


def compteur_deepl(log):
    """(ligne, pourcentage) du total DeepL, ou (None, None) s'il manque."""
    for l in log.splitlines():
        m = re.search(r"DeepL total : .* \((\d+) %\)", l)
        if m:
            return l.strip(), int(m.group(1))
    return None, None


def dernier_lancement_manuel(depot):
    r = api("GET", f"/repos/{depot}/actions/workflows/{WORKFLOW}/runs?event=workflow_dispatch&per_page=1")
    runs = r.get("workflow_runs") or []
    if not runs:
        return None
    return datetime.strptime(runs[0]["created_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def main():
    depot = os.environ["GITHUB_REPOSITORY"]
    evenement = os.environ.get("GITHUB_EVENT_NAME", "")
    issue = (os.environ.get("BUILD_OUTCOME") or "").strip()
    envoi = (os.environ.get("PUBLISH_OUTCOME") or "").strip()
    lien = f"Exécution : {os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{depot}/actions/runs/{os.environ.get('GITHUB_RUN_ID', '')}"
    ouvertes = issues_ouvertes(depot)

    # 1. Publication bloquée
    if issue == "failure":
        lignes = erreurs_generation(lire(os.environ.get("BUILD_LOG")))
        texte = ("La mise à jour des données a échoué : rien n'a été publié, le site garde la version précédente.\n\n"
                 + "\n".join(lignes) + "\n\nCorriger Base_actuelle puis republier vers Master. "
                 "Cette issue se ferme seule à la prochaine publication réussie.\n\n" + lien)
        signaler(depot, ouvertes, BLOQUEE, texte)
    elif issue == "success" and envoi == "failure":
        texte = ("Les données ont été générées mais l'envoi vers le dépôt a échoué : "
                 "le site garde la version précédente. Voir le journal de l'étape « Publier ».\n\n" + lien)
        signaler(depot, ouvertes, BLOQUEE, texte)
    elif issue == "success":
        clore(depot, ouvertes, BLOQUEE, "La génération des données est repartie. " + lien)

    # 2. Traductions incomplètes (seulement si la traduction a tourné)
    if issue == "success":
        pb = problemes_traduction(lire(os.environ.get("TR_LOG")))
        if pb:
            texte = ("Des textes restent en français dans les versions italienne et espagnole.\n\n"
                     + "\n".join("- " + p for p in pb) + "\n\nVérifier la clé et le quota DeepL. "
                     "Les textes manquants seront traduits à la prochaine exécution réussie, "
                     "et cette issue se fermera seule.\n\n" + lien)
            signaler(depot, ouvertes, TRADUCTIONS, texte)
        else:
            clore(depot, ouvertes, TRADUCTIONS, "Les traductions sont complètes. " + lien)

        bloc = [l.strip() for l in lire(os.environ.get("TR_LOG")).splitlines() if "plafond DeepL" in l]
        if bloc:
            texte = (bloc[0] + "\n\nUne modification touche beaucoup de textes à la fois (correction en masse, "
                     "nouvelle version des données). Elle consommerait une part importante du forfait DeepL, "
                     "qui ne se réinitialise pas. En attendant, ces textes restent en français dans les versions "
                     "italienne et espagnole.\n\nPour les traduire : créer dans le dépôt le fichier "
                     "`translations/forcer.txt` (Add file, contenu libre). Le passage suivant traduit tout, "
                     "supprime le fichier et cette issue se ferme seule.\n\n" + lien)
            signaler(depot, ouvertes, PLAFOND, texte)
        else:
            clore(depot, ouvertes, PLAFOND, "Plus rien n'attend de validation. " + lien)

        ligne, pct = compteur_deepl(lire(os.environ.get("TR_LOG")))
        if pct is not None and pct >= SEUIL_QUOTA:
            texte = (f"{ligne}\n\nLe forfait DeepL ne se réinitialise pas. Une fois épuisé, les textes nouveaux "
                     "ou modifiés resteront en français dans les versions italienne et espagnole. "
                     "Passer à un forfait supérieur ou limiter les retraductions.\n\n" + lien)
            signaler(depot, ouvertes, QUOTA, texte)
        elif pct is not None:
            clore(depot, ouvertes, QUOTA, f"{ligne} " + lien)

    # 3. Lancement depuis Master
    if evenement == "workflow_dispatch":
        clore(depot, ouvertes, MASTER, "Un lancement depuis Master est arrivé. " + lien)
    elif evenement == "schedule":
        quand = dernier_lancement_manuel(depot)
        maintenant = datetime.now(timezone.utc)
        if quand is None or (maintenant - quand).total_seconds() > SEUIL_HEURES * 3600:
            depuis = quand.strftime("%d/%m/%Y à %H:%M UTC") if quand else "jamais"
            texte = (f"Aucun lancement depuis Master depuis plus de {SEUIL_HEURES} heures "
                     f"(dernier : {depuis}). Seule l'exécution planifiée de la minute 17 tourne encore, "
                     "et GitHub la retarde souvent de plusieurs heures.\n\n"
                     "Vérifier dans le projet Apps Script de Master le déclencheur horaire de "
                     "`lancerMiseAJourDonnees` et le jeton `GITHUB_TOKEN` (expire le 26/11/2027). "
                     "Cette issue se ferme seule au prochain lancement.\n\n" + lien)
            signaler(depot, ouvertes, MASTER, texte)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        # La surveillance ne doit jamais faire échouer la publication : on le dit dans le journal et on sort.
        print(f"Surveillance impossible : HTTP {e.code} {e.read()[:200]!r}", file=sys.stderr)
    except Exception as e:  # noqa
        print(f"Surveillance impossible : {e}", file=sys.stderr)
