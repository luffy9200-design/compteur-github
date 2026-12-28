# compteur-github

Lit les minutes GitHub Actions du compte sur la facture GitHub (secret GH_FACTURATION, lecture seule) et écrit `minutes.txt`,
lu par le plugin « compteurs » de Claude et par les outils de Thiqa. Dépôt public : tâches gratuites.

`minutes.txt` donne deux chiffres, jamais additionnés (demande de Luffy, 28/12/2026) :

1. les minutes **offertes** par GitHub qu'il reste ce mois ;
2. les minutes **simulées** avec nos crédits : ce que le budget (`BUDGET`, dans `minutes_compte.py`) permettrait de payer en plus.

Limite : la facture ne dit pas si un dépôt est public. Le script retire les dépôts publics d'aujourd'hui (100 au plus) ; un dépôt
renommé, effacé ou passé de privé à public dans le mois fausse le chiffre des offertes jusqu'au 1er suivant.

Ligne 1 : la phrase. Ligne 2 : heure de lecture (UTC). Ligne 3 : les mêmes chiffres en JSON, pour les outils.
Tests : `python3 -m unittest test_minutes_compte`.
