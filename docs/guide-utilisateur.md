# Guide utilisateur

TAI 11 répond en français à vos questions sur les fiches CTI et DEFI des écoles d'ingénieurs. Vous écrivez une question, l'application cherche dans les fiches et affiche un chiffre, un tableau ou un graphique, avec la page du PDF d'où il vient.

## Se connecter

Ouvrez l'adresse donnée par votre administrateur, puis saisissez votre adresse électronique et votre mot de passe. Les comptes sont créés par un administrateur : il n'y a pas d'inscription.

Après 10 mots de passe refusés, la connexion est bloquée pendant 15 minutes au plus. Une session dure 12 heures.

| Votre rôle | Ce que vous pouvez faire |
|---|---|
| Lecteur | Poser des questions, consulter les fiches et les tableaux de bord partagés avec vous |
| Éditeur | Tout ce que fait un lecteur, créer des tableaux de bord et importer des fiches |
| Administrateur | Tout ce que fait un éditeur, gérer les comptes et suivre l'activité |

## Poser une question

Écrivez votre question, puis appuyez sur **Entrée** (Maj + Entrée pour aller à la ligne).

![Page Question et ses exemples](captures/page-question/accueil.png)

Pour obtenir une bonne réponse, précisez :

- **l'école** : « Polytech Marseille » plutôt que « notre école » ;
- **l'année** : « en 2026 » ;
- **une seule chose à la fois** : deux questions valent mieux qu'une question double.

| Au lieu de | Écrivez |
|---|---|
| Combien d'enseignants ? | Combien d'enseignants-chercheurs permanents à Polytech Marseille en 2026 ? |
| Les meilleures écoles | Quelles sont les trois écoles Polytech qui ont le plus d'enseignants-chercheurs en 2026 ? |

Ne saisissez pas de données personnelles. Vous pouvez poser 30 questions par heure.

## Lire la réponse

![Réponse sous forme de graphique](captures/page-question/graphique.png)

Avant d'utiliser un chiffre, vérifiez trois choses :

1. **« Ce que j'ai compris »** : la question telle que l'application l'a interprétée. Si ce n'est pas la vôtre, reformulez-la.
2. **La confiance** : élevée, moyenne ou faible. Survolez ou touchez le badge pour en voir les raisons. Une confiance élevée n'est pas une garantie.
3. **Les sources** : chaque lien ouvre la fiche PDF à la page citée.

La page montre aussi les avertissements, les hypothèses retenues et, sous « Voir la requête SQL », le calcul exact.

### Quand il n'y a pas de chiffre

| Message | Ce que cela veut dire |
|---|---|
| Une précision est nécessaire | La question a plusieurs sens : choisissez une des propositions |
| Aucune donnée trouvée | La recherche a fonctionné, mais aucune fiche ne contient cette information |
| Je ne peux pas répondre à cette question | L'information n'est pas dans les fiches, ou l'application n'est pas assez sûre d'elle. Elle préfère le dire plutôt que d'inventer |

### Donner votre avis

Les boutons 👍 et 👎 sous la réponse aident à corriger l'application. Après un 👎, vous pouvez écrire la réponse attendue : l'équipe la lira.

## Créer un tableau de bord

Réservé aux éditeurs.

1. Sous une réponse, choisissez **📌 Épingler**.
2. Choisissez un tableau, ou **Nouveau tableau…**, et vérifiez le titre.
3. Ouvrez la page **Tableaux de bord** pour le retrouver.

![Un tableau de bord](captures/tableaux-de-bord/tableau.png)

Les chiffres sont recalculés à chaque ouverture : une fiche importée depuis est prise en compte.

- **Filtrer** : par école, campagne, source ou réseau Polytech. Un widget qui ne peut pas être filtré vous le signale.
- **Disposer** : menu **⋯** d'un widget, puis **Modifier**.
- **Exporter** : **Exporter en PNG** pour l'image du tableau ; menu **⋯**, puis **Exporter en CSV** pour les chiffres d'un widget.
- **Partager** : **Partager**, puis l'adresse d'un collègue qui a un compte. Votre collègue peut regarder, pas modifier.

## Importer des fiches

Réservé aux éditeurs.

Sur la page **Documents**, déposez un ou plusieurs PDF, de 20 Mo chacun au plus. L'extraction prend en général de 10 à 30 secondes par fiche ; vous pouvez quitter la page pendant ce temps.

![Liste des fiches importées](captures/documents/liste.png)

| État | Que faire |
|---|---|
| Extrait | Rien : la fiche est utilisée dans les réponses |
| À départager | Deux fiches existent pour la même école, la même source et la même campagne. Choisissez **Retenir** sur la bonne ; l'autre est conservée mais n'est plus utilisée |
| Non reconnue | L'école ou la campagne n'a pas pu être lue : vérifiez que c'est bien une fiche CTI ou DEFI |
| Erreur | Le fichier n'a pas pu être lu : téléchargez-le à nouveau, puis réessayez |

La colonne **Anomalies** signale les valeurs douteuses, avec un lien vers la page concernée.

## En cas de problème

| Message ou situation | À faire |
|---|---|
| Limite de questions atteinte | Attendre le délai indiqué |
| Quota du fournisseur atteint | Le service gratuit utilisé est épuisé pour la journée : réessayer le lendemain, ou prévenir l'administrateur |
| Session expirée | Se reconnecter |
| Un import n'avance pas | Prévenir l'administrateur |
| Mot de passe oublié | Demander à un administrateur d'en définir un nouveau |

## Vos données

Votre question est envoyée à un fournisseur de modèle de langage, sauf si votre établissement utilise un modèle local. Les résultats, eux, ne quittent pas le serveur. Vos questions sont conservées 12 mois sous un pseudonyme, pour améliorer l'application.
