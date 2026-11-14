# Launcher5 — base de jaquettes

Jaquettes verticales des jeux PS5, téléchargées automatiquement par
[Launcher5](https://github.com/cedsaill3/Launcher5) quand l'option
**Paramètres › Jaquettes officielles** est activée.

Le launcher passe par GitHub plutôt que par les serveurs de Sony : sur les
consoles qui bloquent Sony par DNS (pour éviter les mises à jour), les
jaquettes s'affichent quand même.

## Contenu

| Fichier | Rôle |
|---|---|
| `index.txt` | une ligne par identifiant de jeu : `PPSA01234 10000229` (identifiant → jeu) |
| `c/<jeu>.jpg` | la jaquette du jeu, 300 × 450 |
| `tools/build_covers.py` | met la base à jour |
| `tools/sans_jaquette.txt` | jeux sans jaquette verticale (pas redemandés) |

Un même jeu a souvent plusieurs identifiants (Europe, Amérique, Japon…) : ils
pointent tous vers la même image.

## Mettre à jour

Python 3 et Pillow :

```
python3 tools/build_covers.py
```

Seuls les jeux nouveaux ou manquants sont téléchargés.

## Sources et droits

- Liste des jeux : [andshrew/PlayStation-Titles](https://github.com/andshrew/PlayStation-Titles) (licence MIT).
- Images : catalogue public PlayStation. Les jaquettes appartiennent à leurs
  éditeurs respectifs et sont fournies uniquement pour l'affichage dans
  Launcher5. Un ayant droit qui souhaite le retrait d'une image peut ouvrir
  une *issue* : elle sera retirée.

Launcher5 par cedsaill.
