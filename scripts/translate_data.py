#!/usr/bin/env python3
"""Produit les versions italienne et espagnole des données de l'Observatoire.

- Lit observatoire-data.json (version française, générée par build_data.py).
- Traduit avec l'API DeepL (clé dans DEEPL_API_KEY) les titres, descriptifs, lieux et légendes des médias.
- Ne traduit que les textes nouveaux ou modifiés : les traductions sont gardées dans translations/cache.json
  (clé : empreinte du texte français). Un texte inchangé n'est jamais retraduit.
- Les noms de pays sont traduits par une table fixe ; seuils et catégories restent en français
  (ils servent de clés, l'interface les affiche dans chaque langue).
- Corrections manuelles : translations/corrections.json, {"it": {"texte français": "traduction"}, "es": {...}},
  prioritaires sur DeepL.
- En cas d'erreur DeepL (clé absente, quota…), le texte français est conservé pour les éléments non traduits
  et le script ne fait pas échouer la mise à jour.
- Corrections de forme (apostrophes, espaces spéciales, point-virgule remplacé par un point) : si le nouveau texte
  français est l'ancien texte avec ces seules retouches, la traduction en cache reçoit les mêmes retouches,
  sans appel à DeepL. L'ancien texte est lu dans le dernier commit (git show HEAD:observatoire-data.json).
- Plafond : si un passage doit envoyer plus de PLAFOND caractères à DeepL (deux langues comprises), il n'envoie rien,
  les textes restent en français et une ligne « plafond DeepL » est écrite (la surveillance ouvre une issue).
  Pour lever le plafond une fois : créer le fichier translations/forcer.txt (contenu libre). Le passage suivant
  traduit tout, puis supprime le fichier.
- Compteur : à la fin, une ligne « DeepL, compteur du mois : X / Y caractères » lue sur /v2/usage (la clé n'est
  jamais écrite). Avec la clé du Grand Continent, il compte tout le compte du journal (site compris).
- Total : translations/total.json garde le cumul des caractères envoyés depuis le premier envoi (10/11/2026,
  806 048 caractères au 17/12/2026, reconstitués d'après l'historique du cache). Ligne « DeepL total : X / Y
  caractères » : c'est elle que la surveillance compare au seuil. Depuis le 21/12/2026, la clé est celle de
  l'abonnement du Grand Continent : total remis à zéro, « limite » vide (null), la ligne n'a plus de pourcentage
  et l'alerte ne sonne pas. Elle revient seule si une limite est remise dans total.json.
Aucune dépendance : bibliothèque standard uniquement.
"""
import csv, hashlib, json, os, re, subprocess, sys, time, urllib.parse, urllib.request

LANGS = {"it": "IT", "es": "ES"}
SRC = "observatoire-data.json"
CACHE = "translations/cache.json"
TOTAL = "translations/total.json"
CORR = "translations/corrections.json"
FORCER = "translations/forcer.txt"
PLAFOND = 20000  # caractères par passage, deux langues comprises

PAYS = {
    "it": {"Allemagne": "Germania", "Autriche": "Austria", "Belgique": "Belgio", "Bulgarie": "Bulgaria", "Chypre": "Cipro",
           "Croatie": "Croazia", "Danemark": "Danimarca", "Espagne": "Spagna", "Estonie": "Estonia", "Finlande": "Finlandia",
           "France": "Francia", "Grèce": "Grecia", "Hongrie": "Ungheria", "Irlande": "Irlanda", "Italie": "Italia",
           "Lettonie": "Lettonia", "Lituanie": "Lituania", "Luxembourg": "Lussemburgo", "Malte": "Malta", "Pays-Bas": "Paesi Bassi",
           "Pologne": "Polonia", "Portugal": "Portogallo", "Roumanie": "Romania", "Slovaquie": "Slovacchia", "Slovénie": "Slovenia",
           "Suède": "Svezia", "Tchéquie": "Cechia", "Moldavie": "Moldavia", "Royaume-Uni": "Regno Unito", "Norvège": "Norvegia",
           "Ukraine": "Ucraina"},
    "es": {"Allemagne": "Alemania", "Autriche": "Austria", "Belgique": "Bélgica", "Bulgarie": "Bulgaria", "Chypre": "Chipre",
           "Croatie": "Croacia", "Danemark": "Dinamarca", "Espagne": "España", "Estonie": "Estonia", "Finlande": "Finlandia",
           "France": "Francia", "Grèce": "Grecia", "Hongrie": "Hungría", "Irlande": "Irlanda", "Italie": "Italia",
           "Lettonie": "Letonia", "Lituanie": "Lituania", "Luxembourg": "Luxemburgo", "Malte": "Malta", "Pays-Bas": "Países Bajos",
           "Pologne": "Polonia", "Portugal": "Portugal", "Roumanie": "Rumanía", "Slovaquie": "Eslovaquia", "Slovénie": "Eslovenia",
           "Suède": "Suecia", "Tchéquie": "Chequia", "Moldavie": "Moldavia", "Royaume-Uni": "Reino Unido", "Norvège": "Noruega",
           "Ukraine": "Ucrania"},
}

# Contexte donné à DeepL (n'est pas traduit ni facturé) : registre et termes à respecter
CONTEXT = ("Observatoire de la guerre russe en Europe, revue de géopolitique Le Grand Continent. "
           "Textes factuels et descriptifs sur des incidents (drones, sabotages, incendies, espionnage, ingérence). "
           "« l'Union » désigne l'Union européenne.")

# « județ » gardé en italien et en espagnol quand le français l'emploie (DeepL écrit « contea » ou « condado »)
JUDET = {
    "it": [(re.compile(r"\bnella contea\b"), "nel județ"), (re.compile(r"\bdella contea\b"), "del județ"),
           (re.compile(r"\bla contea\b"), "il județ"), (re.compile(r"\bcontea\b"), "județ"), (re.compile(r"\bContea\b"), "Județ")],
    "es": [(re.compile(r"\bcondado\b"), "județ"), (re.compile(r"\bCondado\b"), "Județ")],
}


def judet(fr, txt, lang):
    if not txt or "județ" not in fr.lower():
        return txt
    for pat, rep in JUDET[lang]:
        txt = pat.sub(rep, txt)
    return txt


def _point(m):
    return ". " + m.group(1).upper()


# Retouches de forme appliquées à l'identique au français et aux traductions
REGLES_FORME = [
    (re.compile("[\u2019\u02bc]"), "'"),             # apostrophe courbe -> droite
    (re.compile("[\u00a0\u202f\u2009]"), " "),      # espaces spéciales -> espace normale
    (re.compile(r"\s*;\s+(\w)"), _point),            # « x ; y » -> « x. Y »
]


def forme(s):
    for rx, rep in REGLES_FORME:
        s = rx.sub(rep, s)
    return s


def ancien_francais():
    """{(id, champ): texte} d'après observatoire-data.json au dernier commit, ou {} si illisible."""
    try:
        old = json.loads(subprocess.run(["git", "show", "HEAD:" + SRC], capture_output=True,
                                        text=True, check=True).stdout)
    except Exception:  # noqa
        return {}
    out = {}
    for e in old.get("events", []):
        for f in ("nom", "desc", "lieu"):
            if e.get(f): out[(e.get("id"), f)] = e[f]
    for k, m in (old.get("media") or {}).items():
        if m.get("alt"): out[("media:" + k, "alt")] = m["alt"]
    return out


def usage(key):
    host = "https://api-free.deepl.com" if key.endswith(":fx") else "https://api.deepl.com"
    req = urllib.request.Request(host + "/v2/usage", headers={"Authorization": "DeepL-Auth-Key " + key,
                                                              "User-Agent": "observatoire-bot"})
    with urllib.request.urlopen(req, timeout=30) as r:
        u = json.load(r)
    n, lim = u["character_count"], u["character_limit"]
    pct = 100 * n / lim if lim else 0
    return "DeepL, compteur du mois : " + f"{n:,} / {lim:,} caractères ({pct:.0f} %)".replace(",", " ")


def h(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:16]


def load(path, default):
    try:
        return json.load(open(path, encoding="utf-8"))
    except Exception:
        return default


def deepl(texts, target, key):
    host = "https://api-free.deepl.com" if key.endswith(":fx") else "https://api.deepl.com"
    data = [("source_lang", "FR"), ("target_lang", target), ("preserve_formatting", "1"), ("context", CONTEXT)]
    data += [("text", t) for t in texts]
    req = urllib.request.Request(host + "/v2/translate", data=urllib.parse.urlencode(data).encode(),
                                 headers={"Authorization": "DeepL-Auth-Key " + key,
                                          "User-Agent": "observatoire-bot",
                                          "Content-Type": "application/x-www-form-urlencoded"})
    last = None
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return [x["text"] for x in json.load(r)["translations"]]
        except urllib.error.HTTPError as e:
            last = f"HTTP {e.code} {e.read()[:200]!r}"
            if e.code in (403, 456):  # clé refusée / quota dépassé : inutile d'insister
                break
        except Exception as e:  # noqa
            last = str(e)
        time.sleep(3 * (i + 1))
    raise RuntimeError(last)


def main():
    src = load(SRC, None)
    if not src:
        sys.exit("observatoire-data.json introuvable")
    key = os.environ.get("DEEPL_API_KEY", "").strip()
    cache = load(CACHE, {})
    corr = load(CORR, {})
    report = []
    total = load(TOTAL, {"caracteres": 0, "limite": 1000000, "depuis": "2026-11-10"})
    envoye = 0
    forcer = os.path.exists(FORCER)
    avant = ancien_francais()

    # Paires (ancien texte, nouveau texte) d'un même champ, pour les corrections de forme
    paires = []
    for e in src["events"]:
        for f in ("nom", "desc", "lieu"):
            if e.get(f): paires.append((avant.get((e.get("id"), f)), e[f]))
    for k, m in (src.get("media") or {}).items():
        if m.get("alt"): paires.append((avant.get(("media:" + k, "alt")), m["alt"]))

    # 1. Corrections de forme : la traduction en cache reçoit les mêmes retouches, sans DeepL
    a_faire = {}
    for lang in LANGS:
        c = cache.setdefault(lang, {})
        fix = corr.get(lang, {})
        repris = 0
        for old, new in paires:
            if new in fix or h(new) in c:
                continue
            if old and old != new and h(old) in c and forme(old) == new:
                c[h(new)] = forme(c[h(old)])
                repris += 1
        if repris:
            report.append(f"{lang} : {repris} textes repris de l'ancienne traduction (correction de forme, sans DeepL)")
        a_faire[lang] = sorted({n for _, n in paires if n not in fix and h(n) not in c})

    # 2. Plafond
    volume = sum(len(t) for todo in a_faire.values() for t in todo)
    bloque = bool(key) and volume > PLAFOND and not forcer
    if bloque:
        n = sum(len(t) for t in a_faire.values())
        report.append(f"plafond DeepL : {n} textes ({volume} caractères, plafond {PLAFOND}) en attente de validation, "
                      f"rien n'a été envoyé. Pour les traduire, créer {FORCER}.")

    for lang, target in LANGS.items():
        c = cache[lang]
        fix = corr.get(lang, {})
        todo = [] if bloque else a_faire[lang]
        done = 0
        if todo and key:
            try:
                for i in range(0, len(todo), 40):
                    batch = todo[i:i + 40]
                    res = deepl(batch, target, key)
                    envoye += sum(len(t) for t in batch)
                    for t, tr in zip(batch, res):
                        c[h(t)] = tr
                        done += 1
            except Exception as err:  # noqa
                report.append(f"{lang} : erreur DeepL ({err}) ; {len(todo) - done} textes restent en français")
        elif todo:
            report.append(f"{lang} : pas de clé DEEPL_API_KEY ; {len(todo)} textes restent en français")
        if done:
            report.append(f"{lang} : {done} textes traduits")

        def tr(s):
            if not s: return s
            return fix.get(s) or judet(s, c.get(h(s)), lang) or s

        out = dict(src)
        out["lang"] = lang
        evs = []
        for e in src["events"]:
            e2 = dict(e)
            for f in ("nom", "desc", "lieu"):
                e2[f] = tr(e.get(f))
            e2["pays"] = " / ".join(PAYS[lang].get(p.strip(), p.strip()) for p in e["pays"].split("/"))
            evs.append(e2)
        out["events"] = evs
        if src.get("media"):
            out["media"] = {k: {**m, "alt": tr(m.get("alt"))} for k, m in src["media"].items()}
        with open(f"observatoire-data-{lang}.json", "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
        # Tableau lisible (français / traduction côte à côte), importable dans Google Sheets avec IMPORTDATA
        LN = {"it": "IT", "es": "ES"}[lang]
        with open(f"traductions-{lang}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["ID", "Date", "Nom (FR)", f"Nom ({LN})", "Descriptif (FR)", f"Descriptif ({LN})",
                        "Ville / Région (FR)", f"Ville / Région ({LN})", f"Pays ({LN})"])
            for e, e2 in sorted(zip(src["events"], evs), key=lambda p: p[0]["date"], reverse=True):
                w.writerow([e["id"], e["date"], e["nom"], e2["nom"], e["desc"], e2["desc"], e.get("lieu", ""), e2.get("lieu", ""), e2["pays"]])
        with open(f"traductions-medias-{lang}.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["ID", "Type", "Légende (FR)", f"Légende ({LN})", "Crédit", "Fichier"])
            for k, m in (src.get("media") or {}).items():
                w.writerow([k, m.get("type", ""), m.get("alt") or "", tr(m.get("alt")), m.get("credit", ""), m.get("src", "")])

    # Le cache ne garde que les textes encore utilisés (évite qu'il grossisse indéfiniment)
    live = set()
    for e in src["events"]:
        for f in ("nom", "desc", "lieu"):
            if e.get(f): live.add(h(e[f]))
    for m in (src.get("media") or {}).values():
        if m.get("alt"): live.add(h(m["alt"]))
    for lang in cache:
        cache[lang] = {k: v for k, v in cache[lang].items() if k in live}
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    with open(CACHE, "w", encoding="utf-8") as f:
        json.dump(cache, f, ensure_ascii=False, indent=0, sort_keys=True)
    if not os.path.exists(CORR):
        with open(CORR, "w", encoding="utf-8") as f:
            json.dump({"it": {}, "es": {}}, f, ensure_ascii=False, indent=1)
    if forcer and not bloque and not any("erreur DeepL" in r for r in report):
        os.remove(FORCER)
        report.append(f"{FORCER} supprimé : plafond rétabli")
    if envoye:
        total["caracteres"] = total.get("caracteres", 0) + envoye
        total["maj"] = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
        with open(TOTAL, "w", encoding="utf-8") as f:
            json.dump(total, f, ensure_ascii=False, indent=1)
    if key:
        n, lim = total.get("caracteres", 0), total.get("limite")
        d = "/".join(reversed(total.get("depuis", "2026-11-10").split("-")))
        if lim:
            report.append(f"DeepL total : {n:,} / {lim:,} caractères depuis le {d} ({100 * n / lim:.0f} %)".replace(",", " "))
        else:  # clé sans plafond (abonnement du Grand Continent) : pas de pourcentage, donc pas d'alerte
            report.append(f"DeepL total : {n:,} caractères depuis le {d}".replace(",", " "))
        try:
            report.append(usage(key))
        except Exception as err:  # noqa
            report.append(f"DeepL, compteur du mois illisible ({str(err)[:100]})")
    print("\n".join(report) or "Traductions à jour.")


if __name__ == "__main__":
    main()
