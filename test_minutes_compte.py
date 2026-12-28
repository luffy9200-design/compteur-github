"""Le calcul des deux compteurs, sur les totaux de la vraie facture (novembre et décembre 2026, lus le 28/12/2026)."""
import contextlib, datetime as dt, io, json, os, pathlib, tempfile, unittest
from unittest import mock

import minutes_compte as m

PUBLICS = {"compteur-github"}


def ligne(depot, minutes, net=0.0, sku="Actions Linux", prix=0.006, produit="actions", unite="Minutes"):
    brut = minutes * prix
    return {"product": produit, "sku": sku, "unitType": unite, "quantity": minutes, "pricePerUnit": prix,
            "grossAmount": brut, "discountAmount": brut - net, "netAmount": net, "repositoryName": depot}


DECEMBRE = [ligne("Thiqa", 2928), ligne("a", 1), ligne("b", 2), ligne("compteur-github", 77),
            ligne("Thiqa", 823, sku="Actions storage", prix=0.00033602, unite="GigabyteHours")]
NOVEMBRE = [ligne("Thiqa", 4309, 8.832), ligne("c", 1314.7, 7.318), ligne("d", 47, 0.282), ligne("e", 106, 0.12),
            ligne("compteur-github", 77), ligne("Thiqa", 5, sku="Codespaces storage", prix=0.07, produit="codespaces", unite="GigabyteMonths")]
LE_28 = dt.date(2026, 12, 28)


class Calcul(unittest.TestCase):
    def test_decembre_le_depot_public_n_use_pas_les_offertes(self):
        c = m.calculer(DECEMBRE, PUBLICS, 10, LE_28)
        self.assertEqual((c["offertes"], c["simulees"], c["paye"]), (69, 1666, 0))   # l'ancien compteur disait 0 offerte
        self.assertFalse(c["budget_a_verifier"])

    def test_novembre_offertes_finies_et_budget_depasse(self):
        c = m.calculer(NOVEMBRE, PUBLICS, 10, dt.date(2026, 11, 30))
        self.assertEqual((c["offertes"], c["simulees"], c["paye"]), (0, 0, 16.55))
        self.assertTrue(c["budget_a_verifier"])
        self.assertIn("BUDGET À VÉRIFIER", m.phrase(c))

    def test_novembre_avec_un_budget_plus_grand(self):
        c = m.calculer(NOVEMBRE, PUBLICS, 20, dt.date(2026, 11, 30))
        self.assertEqual((c["offertes"], c["simulees"]), (0, 574))                   # (20 - 16,552) / 0,006
        self.assertFalse(c["budget_a_verifier"])

    def test_premier_du_mois_facture_vide(self):
        c = m.calculer([], PUBLICS, 10, dt.date(2026, 12, 1))
        self.assertEqual((c["offertes"], c["simulees"], c["retour"]), (3000, 1666, "2027-01-01"))

    def test_une_minute_facturee_veut_dire_plus_d_offertes(self):
        self.assertEqual(m.calculer([ligne("Thiqa", 2990, 0.06)], PUBLICS, 10, LE_28)["offertes"], 0)

    def test_macos_compte_a_son_vrai_prix(self):
        c = m.calculer([ligne("Thiqa", 100, sku="Actions macOS", prix=0.062), ligne("Thiqa", 10)], PUBLICS, 10, LE_28)
        self.assertEqual(c["offertes"], 3000 - 1033 - 10)


class Texte(unittest.TestCase):
    def test_les_deux_chiffres_separes_et_les_offertes_en_premier(self):
        t = m.phrase(m.calculer(DECEMBRE, PUBLICS, 10, LE_28))
        self.assertEqual(t, "Compte : minutes offertes par GitHub : reste environ 69 min sur 3 000 (remises à 3 000 le 1er janvier)"
                            " · minutes simulées avec nos crédits : environ 1 666 en plus (0,00 $ dépensés sur 10 $)")
        self.assertEqual(t.count("reste environ"), 1)   # les anciens lecteurs ne prennent que ce chiffre : les offertes


class Fichier(unittest.TestCase):
    def lancer(self, lire, budget="10"):
        with tempfile.TemporaryDirectory() as d, mock.patch.object(m, "lire", lire), \
             mock.patch.dict(os.environ, {"GH_FACTURATION": "x", "GH_BUDGET_ACTIONS": budget}), \
             contextlib.redirect_stdout(io.StringIO()):
            f = pathlib.Path(d, "minutes.txt")
            f.write_text("ancien", encoding="utf-8")
            with mock.patch("sys.argv", ["x", str(f)]):
                return m.main(), f.read_text(encoding="utf-8")

    def test_trois_lignes(self):
        code, t = self.lancer(lambda chemin, cle: [{"name": "Compteur-GitHub", "private": False}] if "/repos" in chemin else {"usageItems": DECEMBRE})
        lignes = t.split("\n")
        self.assertEqual(code, 0)
        self.assertRegex(lignes[1], r"^\d{4}-\d\d-\d\dT\d\d:\d\dZ$")
        self.assertEqual(json.loads(lignes[2])["offertes"], 69)

    def test_lecture_ratee_on_garde_l_ancien_releve(self):
        def panne(*a):
            raise OSError("panne")
        self.assertEqual(self.lancer(panne), (1, "ancien"))

    def test_budget_du_depot_vide_celui_de_luffy_illisible_rien_n_est_ecrit(self):
        lire = lambda chemin, cle: [] if "/repos" in chemin else {"usageItems": []}
        for budget, attendu in (("", m.BUDGET), ("25", 25)):
            self.assertEqual(json.loads(self.lancer(lire, budget)[1].split("\n")[2])["budget"], attendu)
        self.assertEqual(self.lancer(lire, "dix"), (1, "ancien"))


if __name__ == "__main__":
    unittest.main()
