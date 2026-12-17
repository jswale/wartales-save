# Wartales : coop vers solo

Convertit une sauvegarde coopérative de [Wartales](https://store.steampowered.com/app/1527950/) en sauvegarde solo.

**En ligne : https://jswale.github.io/wartales-save/**

## Utilisation

1. **Gardez une copie** de votre sauvegarde d'origine.
2. Ouvrez la page, déposez votre fichier `.dat` (ou cliquez pour le choisir).
3. Téléchargez le fichier `…_solo.dat`.
4. Placez-le dans le dossier des sauvegardes du jeu, à côté de l'original.

La conversion se fait entièrement dans votre navigateur : la sauvegarde n'est envoyée nulle part. Un navigateur récent est nécessaire.

## En ligne de commande

Le même traitement existe en Python 3, sans dépendance :

```sh
python convert.py ma_sauvegarde.dat [sortie.dat]
```

## Fonctionnement

Le fichier (format `WTA`) contient trois blocs chiffrés par un XOR par mots de 4 octets : l'en-tête, la signature et le corps compressé (zlib). L'outil :

1. déchiffre les blocs et vérifie que la signature (dérivée de SHA-1) correspond au corps ;
2. remplace dans l'en-tête le champ `multi` (la liste des joueurs) par `n` (nul), la façon dont le jeu marque une partie solo ;
3. rechiffre et réassemble le fichier. Le corps et la signature ne sont pas modifiés.

Une sauvegarde déjà solo, corrompue ou au format inattendu est refusée avec un message.

## Mentions

Outil non officiel, sans lien avec Shiro Games. Wartales et ses illustrations (chargées depuis les serveurs de Steam) appartiennent à © Shiro Games. Utilisez-le à vos risques.
