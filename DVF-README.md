# Références DVF Allys

Les références communales sont générées depuis le jeu de données ouvert « Prix immobiliers médians au m² par commune (DVF, 2024-2025) » publié sur data.gouv.fr.

Le workflow GitHub Actions reconstruit `data/dvf-prices.json` à partir de la ressource source, puis enregistre le fichier uniquement si les données changent. Une exécution mensuelle est programmée le 5 de chaque mois. La mise à jour dépend de la publication du jeu source ; elle ne rend pas les prix temps réel.

Les médianes communales sont séparées entre maisons et appartements et accompagnées du nombre de ventes. Les communes avec moins de 10 ventes pour le type demandé ne sont pas utilisées comme référence communale ; l'outil conserve alors ses règles de repli actuelles.

Source : https://www.data.gouv.fr/datasets/prix-immobiliers-medians-au-m2-par-commune-dvf-2024-2025
Licence : Licence Ouverte / Open Licence 2.0.
