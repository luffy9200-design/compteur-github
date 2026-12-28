#!/usr/bin/env python3
"""Minutes GitHub Actions de TOUT le compte, d'après la facture GitHub du mois (API « billing usage »).

Demande de Luffy (28/12/2026) : deux chiffres EN MÊME TEMPS, jamais additionnés :
  1. OFFERTES : ce qu'il reste des minutes offertes par GitHub ce mois (Pro : 3 000 min, soit 18 $ à 0,006 $) ;
  2. SIMULÉES : les minutes que nos crédits (budget − dollars déjà facturés) permettraient de payer en plus.

Deux règles vérifiées sur la vraie facture de novembre et décembre 2026 :
  - un dépôt PUBLIC est gratuit et n'use pas les minutes offertes, mais la facture le compte avec un prix, remisé
    en entier. Il faut donc l'écarter par son nom (ce dépôt-ci : 77 min en décembre) ;
  - dès que GitHub facture une minute (netAmount > 0), les minutes offertes sont finies.
GitHub ne donne pas à l'API le plafond du budget d'un compte personnel : c'est BUDGET, ici, sauf si
la variable GH_BUDGET_ACTIONS du dépôt en donne un autre.

    python3 minutes_compte.py                écrit les 3 lignes à l'écran
    python3 minutes_compte.py minutes.txt    les écrit dans le fichier, seulement si toute la lecture a réussi
Ligne 1 : la phrase ; ligne 2 : heure de lecture (UTC) ; ligne 3 : les mêmes chiffres en JSON, pour les outils.
Lit la clé GH_FACTURATION (droit « Plan » en lecture seule). Lecture seule."""
import datetime as dt, json, os, sys, urllib.request

OFFERTES = 3000        # GitHub Pro : minutes offertes par mois
BUDGET = 10            # $ par mois : budget Actions choisi par Luffy sur GitHub (16/11/2026)
PRIX_LINUX = 0.006     # $ la minute Linux 2 cœurs, si la facture ne le donne pas
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]


def nombre(n):
    return f"{n:,}".replace(",", " ")


def dollars(x):
    return f"{x:.2f}".replace(".", ",") + " $"


def calculer(lignes, publics, budget, jour):
    """Les deux chiffres à partir des lignes de la facture. `publics` : noms des dépôts publics, en minuscules."""
    paye = brut = paye_minutes = 0.0
    prix = PRIX_LINUX
    for l in lignes:
        if l["product"].lower() != "actions":
            continue
        net = float(l["netAmount"])
        paye += net
        if l["unitType"].lower() != "minutes" or l["repositoryName"].split("/")[-1].lower() in publics:
            continue
        brut += float(l["grossAmount"])     # en dollars : Windows et macOS y sont déjà à leur vrai prix
        paye_minutes += net
        if l["sku"].lower() == "actions linux" and float(l["pricePerUnit"]) > 0:
            prix = float(l["pricePerUnit"])
    offertes = 0 if paye_minutes >= 0.005 else max(0, OFFERTES - round(brut / prix))
    suivant = (jour.replace(day=1) + dt.timedelta(days=32)).replace(day=1)
    return {"offertes": offertes, "offertes_total": OFFERTES, "retour": suivant.isoformat(),
            "simulees": max(0, int((budget - paye) / prix + 1e-6)),
            "paye": round(paye, 2), "budget": budget,
            # GitHub a facturé plus que le budget noté : le budget noté est faux, donc les minutes simulées aussi
            "budget_a_verifier": paye > budget + 0.005}


def phrase(c):
    retour = dt.date.fromisoformat(c["retour"])
    t = (f"Compte : minutes offertes par GitHub : reste environ {c['offertes']} min sur {nombre(c['offertes_total'])} "
         f"(remises à {nombre(c['offertes_total'])} le 1er {MOIS[retour.month - 1]})"
         f" · minutes simulées avec nos crédits : environ {nombre(c['simulees'])} en plus "
         f"({dollars(c['paye'])} dépensés sur {c['budget']:g} $)".replace(".", ","))
    return t + (" · BUDGET À VÉRIFIER : GitHub a déjà facturé plus que ce montant" if c["budget_a_verifier"] else "")


def lire(chemin, cle):
    entetes = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "compteur-claude"}
    if cle:
        entetes["Authorization"] = f"Bearer {cle}"
    return json.load(urllib.request.urlopen(urllib.request.Request(f"https://api.github.com/{chemin}", headers=entetes), timeout=60))


def main():
    cle = os.environ.get("GH_FACTURATION")
    if not cle:
        print("pas de clé GH_FACTURATION")
        return 2
    compte = os.environ.get("GH_COMPTE", "luffy9200-design")
    maintenant = dt.datetime.now(dt.timezone.utc)
    try:
        budget = float(os.environ.get("GH_BUDGET_ACTIONS") or BUDGET)
        depots = lire(f"users/{compte}/repos?type=owner&per_page=100", os.environ.get("GITHUB_TOKEN"))
        publics = {d["name"].lower() for d in depots if not d["private"]}
        facture = lire(f"users/{compte}/settings/billing/usage?year={maintenant.year}&month={maintenant.month}", cle)
        c = calculer(facture.get("usageItems", []), publics, budget, maintenant.date())
    except Exception as e:      # rien n'est écrit : l'ancien relevé reste, et son heure montre qu'il est vieux
        print(f"erreur {type(e).__name__} {e}")
        return 1
    texte = f"{phrase(c)}\n{maintenant:%Y-%m-%dT%H:%MZ}\n{json.dumps(c, ensure_ascii=False)}\n"
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as f:
            f.write(texte)
    print(texte, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
