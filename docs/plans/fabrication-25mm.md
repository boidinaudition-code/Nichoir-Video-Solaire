# Plan de fabrication — bois 25 mm (12/12/2026)

[Accueil](../../README.md) · [Plans cotés 25 mm](README.md) · [BOM](../bom.md)

**Version retenue pour la fabrication.** Deux planches de bois massif brut non traité de 2 500 × 195 × 25 mm. Essence à confirmer (Douglas indisponible au magasin). Tous les dessins cotés et le générateur sont désormais en 25 mm. Adaptation dimensionnelle sur papier, montage à blanc indispensable.

## Débit à demander en magasin

Leroy Merlin Montivilliers : longueur minimale de découpe 100 mm. Toutes les coupes sont droites, sur la largeur complète de 195 mm et l'épaisseur de 25 mm. Garder toutes les chutes.

![Schéma des découpes magasin](debit-magasin-25mm.svg)

| Planche | Quantité | Longueur brute (mm) | Destination |
|---|---:|---:|---|
| 1 | 1 | 850 | Façade + dos |
| 1 | 1 | 510 | Côté nord |
| 1 | 1 | 340 | Côté sud pivotant |
| 1 | 2 | 150 | Fond + cloison |
| 1 | 1 | 100 | Bloc d'entrée |
| 2 | 2 | 330 | Demi-toitures |
| 2 | 1 | 650 | Barre de fixation |

Planche 1 : 2 100 mm utiles, 6 coupes, chute théorique 382 mm (trait de scie supposé 3 mm). Planche 2 : 1 310 mm utiles, 3 coupes, chute théorique 1 181 mm. Les chutes réelles dépendent du trait de scie et de l'équerrage. Les 100 mm demandés pour le bloc respectent le minimum annoncé ; la cote finie est 90 mm.

## Cotes finies à reprendre à l'atelier

Toutes les cotes sont en mm. Épaisseur 25 sauf mention contraire.

| Pièce | Qté | Cotes finies |
|---|---:|---|
| Façade et dos | 2 | Trapèze 190 de large, 310 côté sud, 500 côté nord |
| Côté nord fixe | 1 | 140 × 500, biseau supérieur 45°, hauteur intérieure 475 |
| Côté sud pivotant | 1 | 138 × 332, biseau supérieur 45°, hauteur extérieure 307 |
| Fond | 1 | 140 × 140 |
| Cloison technique | 1 | 140 × 140 |
| Demi-toit | 2 | 320 × 125, fil du bois dans la pente |
| Bloc d'entrée | 1 | 90 × 90 |
| Barre de fixation | 1 | 40 × 600 |
| Plaque de trappe | 1 | 100 × 80 × 10 (chute séparée de bois ou contreplaqué extérieur) |

- Refendre le flan de 850 à 190, puis tracer deux trapèzes tête-bêche de hauteur 310/500, en comptant le trait de scie diagonal (longueur minimale théorique 810 + 3√2 ≈ 815). Équerrer les extrémités.
- Refendre les autres pièces aux largeurs finies ; assembler les deux demi-toits à chant avec colle extérieure D4 et couvrir le joint par une membrane EPDM continue. Toit fini 320 dans la pente × 250, non 330 (330 est la longueur brute).
- Base extérieure 190 × 190 ; chambre intérieure inchangée 140 × 140 × 230. Dessus du fond z=25 ; dessous de la cloison z=255 ; dessus z=280. Repère : x depuis le bord extérieur sud, z depuis le bas du nichoir.
- Trou d'envol Ø32 (Ø28 pour mésanges bleues), axe x=95, z=195 ; bas du trou à 154 au-dessus du fond. Bloc centré sur le trou. Quatre évacuations Ø5 dans le fond. Pas de perchoir.
- Trappe technique : ouverture x=75 à 155, z=290 à 350 ; plaque x=65 à 165, z=280 à 360. Décalée de 5 mm vers le nord et de 5 mm vers le haut par rapport à l'ancien plan pour la cloison épaissie et le passage de la porte. Vis courtes et joint mousse ; éviter toute pointe accessible.
- Porte : pivots à x=12,5 et z=290, jeux latéraux 1 mm chacun, jeu sous toit 3 mm. Deux rondelles fines, fermeture basse. Vérifier à blanc la rotation, le gonflement du bois et la longueur des vis. Calcul géométrique indicatif : ouverture ~67°, balayage supérieur jusqu'à x≈56 ; garder x<65 libre dans le compartiment technique. Joint souple sous le toit sans gêner le pivot.
- Aérations grillagées Ø8 : façade x=145, z=400 ; dos x=60, z=330. Presse-étoupe côté nord vers z=350 ; vérifier la longueur filetée et le lamage dans l'épaisseur 25 mm. Adapter les trous caméra/PIR/micro après réception du matériel ; vérifier champ, netteté et absence d'obstruction par la cloison épaisse.
- Toit à 45° : longueur sur caisse 190√2 ≈ 268,7 ; débord sud 30 dans la pente et nord ≈21,3 ; débords est/ouest 30. P110 274 × 223 centré : marges 23 et 13,5. Cales de 10 mm ; ne pas visser le toit sur la porte. Couverture EPDM continue.
- Vis inox A2 4 × 50 pour caisse et pivots (avant-trous adaptés, contrôle des longueurs et rondelles) ; fixation du bloc par vis depuis l'extérieur de longueur adaptée, sans pointe débouchante. Vis courtes adaptées pour trappe et panneau. Barre 600 × 40 × 25 ; vérifier solidité et prise au vent avant pose.
- Le reste des règles du plan de montage s'applique : aucun câble accessible aux oiseaux, bois brut intérieur, aucune intervention pendant l'occupation.

## Dessins cotés

![Façade](vue-facade.svg)

![Dos](vue-dos.svg)

![Côtés](cotes.svg)

![Débit atelier](debit.svg)

![Cloison](cloison.svg)

![Toit](toit.svg)

## Vérification avant construction

Les longueurs demandées permettent toutes les pièces avec marge. Les cotes ci-dessus résultent d'une adaptation géométrique du plan initial, pas d'un prototype. Les dessins et tests géométriques du générateur portent sur la version 25 mm ; ils ne constituent pas une validation matérielle. Vérifier notamment la porte, la trappe, la couverture et l'étanchéité lors du montage à blanc.
