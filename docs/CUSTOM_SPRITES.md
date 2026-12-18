# Guide des Sprites Personnalisés — MusicPet

MusicPet te permet d'utiliser **n'importe quel sprite 2D** à la place des 31 mascottes intégrées — et même un sprite personnalisé différent par pet !

## Formats pris en charge

- **`.png`** (avec transparence alpha 8-bit — aucune bordure rose en Mode Bureau !)
- **`.gif`** (fixe **ou animé** : toutes les frames sont lues et la vitesse s'adapte à l'énergie musicale)
- **`.webp`**, **`.jpg`**, **`.jpeg`**, **`.bmp`**

## Comment importer un sprite

1. **Glisser-déposer (le plus rapide)** :
   - **En Mode Scène** : glisse le fichier image depuis l'Explorateur Windows directement sur le pet souhaité.
   - **En Mode Bureau** : glisse le fichier directement sur la fenêtre flottante du pet voulu.
2. **Via le sélecteur de fichiers** :
   - Sélectionne le pet, puis clique sur **`+ Sprite Perso`** (ou la tuile **`+ Perso`** dans la Galerie `G`).

Le chemin du sprite est automatiquement enregistré dans `settings.json` pour être rechargé au prochain lancement.

## Spritesheets horizontaux automatiques

Si tu importes un `.png` dont la **largeur est un multiple exact de la hauteur** (entre 2 et 12 frames, par ex. `192×32` pour 6 frames de `32×32`, ou `512×128` pour 4 frames de `128×128`), MusicPet le découpe automatiquement en frames animées !

### Format des mascottes intégrées (`assets/sprites/*.png`)

Les 31 spritesheets intégrés sont des PNG RGBA `192×32` composés de 6 frames horizontales de `32×32` :

| Index | Nom de pose | Utilisation |
|---|---|---|
| `0` | `idle` | Repos / écoute calme |
| `1` | `blink` | Clignement naturel aléatoire |
| `2` | `sleep` | Mode sieste après ~5 s de silence (`z Z z`) |
| `3` | `groove_left` | Danse penchée à gauche |
| `4` | `groove_right` | Danse penchée à droite |
| `5` | `hype` | Saut / bras levés sur les pics/beats |

## Pixel-Art vs Illustrations Haute Résolution

- Les images de taille `≤ 96 px` sont automatiquement détectées comme **pixel-art** et agrandies en *nearest-neighbor* (pixels parfaitement nets).
- Les images `> 96 px` sont redimensionnées avec filtrage lissé (`smoothscale`) et compositées en vrai **alpha par pixel** sur le bureau Windows.
