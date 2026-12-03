# Tableau de bord sur la fréquentation des musées de France

# Partie 1 - Intégrité des visualisations

Les règles viennent du support de cours https://goldenviz.org/fr/integrity.html

Pour chaque règle, j'explique le problème, ce que ça change dans la lecture et comment le corriger.

## Règle 17 - Échelle appropriée

- **Problème.** Dans un graphique en barres, l'axe ne commence pas à zéro (base tronquée).
- **Conséquence.** On lit la longueur des barres, donc si l'axe commence à 90 au lieu de 0, une barre à 100 paraît deux fois plus grande qu'une barre à 95, alors que l'écart réel est de 5 %. Les différences sont exagérées.
- **Correction.** Il faut faire partir l'axe des barres à zéro. Si on veut montrer de petits écarts, on peut utiliser un autre graphique (points, lignes) ou afficher directement l'écart.

## Règle 18 - Type de graphique

- **Problème.** Le graphique choisi ne correspond pas au type de données ou à la question, par exemple un camembert pour une évolution dans le temps, ou des barres pour une relation entre deux variables.
- **Conséquence.** Le lecteur doit faire plus d'efforts, ou il voit une structure qui n'existe pas (un ordre entre des catégories, une continuité entre des groupes séparés...).
- **Correction.** On choisit le graphique selon la question, avec des lignes pour une évolution dans le temps, des barres pour comparer des catégories, un nuage de points pour une relation et un histogramme pour une distribution.

## Règle 19 - Qualité de la palette continue

- **Problème.** On utilise une palette arc-en-ciel pour une variable continue.
- **Conséquence.** Le passage d'une couleur à l'autre (du vert au jaune par exemple) crée des frontières que les données n'ont pas. Certaines zones ressortent plus que d'autres sans raison. C'est aussi difficile à lire pour les daltoniens et en noir et blanc.
- **Correction.** On utilise une palette séquentielle (une couleur du clair au foncé) pour des valeurs qui vont de faible à fort, et une palette divergente (deux couleurs autour d'un centre) quand il y a une valeur de référence comme zéro ou la moyenne.

## Règle 20 - Éviter les doubles axes

- **Problème.** Deux séries sont sur le même graphique avec deux axes Y différents, un à gauche et un à droite.
- **Conséquence.** Le croisement des courbes ou leur écart dépend uniquement du choix des deux échelles. En changeant les échelles, on peut faire croire à une corrélation ou à un dépassement qui n'existe pas.
- **Correction.** On fait deux graphiques l'un au-dessus de l'autre avec le même axe X, ou on met les deux séries sur la même échelle (indice base 100, pourcentages).

## Règle 21 - Base des aires

- **Problème.** L'axe d'un graphique en aires ne part pas de zéro.
- **Conséquence.** C'est la surface colorée qui donne l'impression de quantité. Avec une base tronquée, la surface ne correspond plus aux valeurs et les variations paraissent beaucoup plus fortes.
- **Correction.** Il faut traiter les aires comme des barres, donc avec une base à zéro. Si on veut zoomer sur les variations, on utilise plutôt une simple ligne sans remplissage.

## Règle 22 - Rapport hauteur/largeur cohérent

- **Problème.** La forme du graphique (très large et plat, ou très haut et étroit) change l'impression donnée par les pentes.
- **Conséquence.** Un graphique écrasé donne l'impression que rien ne bouge, alors qu'un graphique étiré donne l'impression d'une explosion ou d'un effondrement, avec exactement les mêmes données.
- **Correction.** On garde un format raisonnable, plutôt un peu plus large que haut, et le même format pour les graphiques qu'on compare entre eux.

## Règle 23 - Qualité des classes d'histogramme

- **Problème.** Le nombre ou la largeur des classes d'un histogramme est mal choisi.
- **Conséquence.** Avec trop peu de classes, on ne voit plus la forme de la distribution et on peut par exemple rater deux pics. Avec trop de classes, on voit beaucoup de bruit et on peut croire que des petits pics aléatoires ont un sens.
- **Correction.** On teste plusieurs nombres de classes, on part d'une règle connue (Sturges, Freedman-Diaconis) et on indique le choix fait. Dans un tableau de bord, on peut aussi laisser l'utilisateur changer le nombre de classes.

## Règle 24 - Cohérence des couleurs catégorielles

- **Problème.** Une même catégorie change de couleur d'un graphique à l'autre, ou des couleurs différentes sont utilisées sans raison.
- **Conséquence.** Le lecteur associe une couleur à une catégorie. Si elle change, il se trompe, ou il pense qu'il y a des groupes différents alors que non.
- **Correction.** On fixe une couleur par catégorie et on la garde dans tout le document. Si on met une catégorie en avant avec une couleur spéciale, on le fait exprès et on l'explique dans la légende ou le texte.

## Règle 25 - Référence zéro pour les valeurs divergentes

- **Problème.** Des valeurs positives et négatives (gains et pertes, écarts, variations) sont affichées sans ligne de zéro visible.
- **Conséquence.** On a du mal à voir ce qui est au-dessus ou en dessous de zéro, et à comparer les hausses et les baisses.
- **Correction.** On trace une ligne de zéro bien visible, et on peut utiliser deux couleurs différentes pour les valeurs positives et négatives.

# Partie 2 - Tableau de bord

## Question étudiée

Comment la fréquentation des musées a-t-elle évolué et quelles différences observe-t-on entre les établissements ?

## Données

J'utilise le jeu de données « Fréquentation des musées de France » du Ministère de la Culture, disponible sur data.gouv.fr (https://www.data.gouv.fr/datasets/frequentation-des-musees-de-france-1).

Le fichier CSV contient une ligne par musée et par année (2014 à 2024), avec le nombre d'entrées payantes, gratuites et le total, ainsi que la région, le département et la ville. Il fait environ 12 000 lignes.

Préparation faite dans le code :
- je garde seulement les colonnes utiles (nom, ville, région, année, payant, gratuit, total) ;
- je supprime les lignes où le total est vide (3 lignes) ;
- 30 lignes n'ont pas de nom de musée (des musées à Lens, Metz, Paris et Troyes). Je ne les supprime pas, car elles représentent beaucoup d'entrées (à Lens, près de 4,7 millions sur 11 ans). Je les renomme « Nom non renseigné (VILLE) » ;
- j'enlève les espaces en trop à la fin de certains noms.

## Démarche

J'ai organisé le tableau de bord en partant du général vers le détail :

1. **Évolution globale**, avec la courbe du nombre total d'entrées par année et les entrées payantes et gratuites. La période Covid est grisée.
2. **Classement des musées**, qui montre les musées les plus visités pour une année choisie et la part des entrées qu'ils représentent.
3. **Distribution**, avec un histogramme du nombre d'entrées pour les musées « ordinaires » (moins de 200 000 entrées), pour voir à quoi ressemble un musée typique.
4. **Comparaison entre régions**, avec la variation en % entre deux années (par défaut 2019, avant Covid, et la dernière année).
5. **Suivi de musées**, où on choisit un ou plusieurs musées pour voir leur évolution.
6. **Ce qu'on retient**, une conclusion qui résume les résultats et répond à la question.

Interactions disponibles :
- filtre sur la période (curseur) et sur les régions (barre latérale) ;
- choix des séries affichées (total / payant / gratuit) ;
- choix de l'année et du nombre de musées dans le classement ;
- choix du nombre de classes de l'histogramme ;
- choix des deux années à comparer pour les régions ;
- choix des musées à suivre ;
- affichage du tableau de données filtré.

## Résultats

Chiffres obtenus sur l'ensemble de la France :

| Année | Entrées totales |
|------:|----------------:|
| 2014 | 64,6 millions |
| 2019 | 65,9 millions |
| 2020 | 23,8 millions |
| 2021 | 31,0 millions |
| 2022 | 62,4 millions |
| 2023 | 69,0 millions |
| 2024 | 71,2 millions |

**1. Une fréquentation stable, puis une chute brutale et une reprise.**
Entre 2014 et 2019, la fréquentation reste autour de 60-66 millions d'entrées par an. En 2020, avec les fermetures liées au Covid, elle tombe à 23,8 millions (environ -64 % par rapport à 2019). 2021 reste très basse. La reprise arrive en 2022, et en 2024 on dépasse le niveau d'avant Covid (71,2 millions, environ +8 % par rapport à 2019).

**2. Une concentration très forte sur quelques musées.**
En 2024, le Louvre (8,7 millions) et Versailles (8,4 millions) font à eux deux presque un quart des entrées de tous les musées de France (environ 24 %), alors qu'il y a plus de 1 000 musées dans le fichier. Les 9 premiers musées, tous en Île-de-France, font environ 43 % des entrées.

**3. Un poids énorme de l'Île-de-France.**
En 2024, l'Île-de-France représente environ 59 % des entrées avec seulement 114 musées sur 1 039 (environ 11 %). Dans le classement, j'ai mis ces musées dans une autre couleur pour que ça se voie.

**4. Le musée « typique » est petit.**
En 2024, la médiane est d'environ 10 600 entrées par musée, donc la moitié des musées reçoit moins de 10 600 visiteurs par an. 989 musées sur 1 039 ont moins de 200 000 entrées. On est très loin des 8,7 millions du Louvre. Parler de « fréquentation moyenne des musées » n'a donc pas beaucoup de sens, car la moyenne est tirée vers le haut par quelques très gros musées.

**5. Tous les musées n'ont pas réagi pareil après le Covid.**
Par exemple, le Louvre avait 9,5 millions d'entrées en 2019 et 8,7 millions en 2024. Il n'a donc pas retrouvé son niveau, alors que le total national est au-dessus de 2019, ce qui veut dire que la hausse vient d'autres musées. Le graphique par région le confirme, puisqu'entre 2019 et 2024 la Bretagne (+21 %), la Normandie (+15 %) et les Pays-de-la-Loire (+13 %) progressent plus que l'Île-de-France (+10 %). À l'inverse, la Nouvelle-Aquitaine (-14 %) et la Bourgogne-Franche-Comté (-8 %) restent en dessous de leur niveau d'avant Covid.

**Limites**
- Le nombre de musées qui déclarent leur fréquentation change selon les années (1 170 en 2014, 1 039 en 2024). Une partie des variations du total peut venir de ça, c'est pourquoi je l'affiche sous le premier graphique.
- Certains musées ont une fréquentation comptée avec un autre site (colonne `lien_avec`), donc ils peuvent apparaître avec 0 entrée.
- Les données ne disent pas qui sont les visiteurs (touristes étrangers ou non), donc on ne peut pas expliquer complètement les différences entre régions.

## Règles d'intégrité graphique appliquées

| Règle | Où dans l'application | Ce que j'ai fait |
|---|---|---|
| 17 - Échelle appropriée | Classement, comparaison des musées, évolution | Les axes des barres et des courbes de volume commencent à zéro (`rangemode="tozero"`) pour ne pas exagérer les écarts. |
| 18 - Type de graphique | Tout le tableau de bord | Courbes pour l'évolution dans le temps, barres horizontales pour comparer des musées et des régions, histogramme pour la distribution. |
| 20 - Éviter les doubles axes | Graphique d'évolution | Total, payant et gratuit sont sur le même axe, avec la même unité (nombre d'entrées). Il n'y a pas de deuxième axe. |
| 22 - Rapport hauteur/largeur | Tous les graphiques | Une hauteur fixe (`HAUTEUR = 420`) pour tous les graphiques, en pleine largeur, pour qu'ils soient comparables. |
| 23 - Classes d'histogramme | Distribution | L'utilisateur peut changer le nombre de classes (de 5 à 60) et voir si la forme change. J'ai aussi enlevé les très gros musées, sinon tout serait écrasé dans la première classe, et j'indique combien sont enlevés. |
| 24 - Couleurs catégorielles | Évolution et classement | Une couleur fixe pour total, payant et gratuit. Dans le classement, tous les musées ont la même couleur, sauf ceux d'Île-de-France mis en rouge exprès et indiqués dans la légende. |
| 25 - Référence zéro | Comparaison des régions | Ligne de zéro bien visible, avec des barres bleues pour les hausses et rouges pour les baisses. |

## Lancer l'application

Il faut Python 3.9 ou plus.

```bash
git clone https://github.com/SonyD26/Dataviz-03-12-2026.git
cd Dataviz-03-12-2026
pip install -r requirements.txt
streamlit run app.py
```

L'application télécharge le fichier CSV directement depuis le site du Ministère de la Culture au démarrage, il faut donc une connexion internet. Si on préfère travailler hors ligne, on peut télécharger le CSV depuis data.gouv.fr et le mettre dans `data/frequentation_musees.csv`, et il sera utilisé à la place.

## Déploiement (bonus)

lien : https://dataviz-03-12-2026-smj9qkxogem4avmmwylp2f.streamlit.app/
