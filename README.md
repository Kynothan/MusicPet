# MusicPet

[![Page GitHub](https://img.shields.io/badge/Page_GitHub-kynothan.github.io%2FMusicPet-7c63f6?style=for-the-badge)](https://kynothan.github.io/MusicPet/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-4ceefa?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-ff62be?style=for-the-badge&logo=windows&logoColor=white)](#installation--lancement)
[![Gratuit](https://img.shields.io/badge/100%25-gratuit%20%26%20open%20source-68f8ae?style=for-the-badge)](#soutenir-le-projet)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Soutenir%20MusicPet-ff5e5b?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/kynothan)

**MusicPet** est une application Windows en Python qui capture en temps réel l'audio de ton PC (**son système WASAPI Loopback** ou **microphone / entrée ligne**) et anime de **1 à 6 mascottes 2D** indépendantes au rythme de la musique, avec une fenêtre **Always on Top**, un **Mode Bureau transparent sans contour** (vrai alpha par pixel) et un mode **Click-Through**. L'interface est disponible en **français et anglais** (sélecteur FR / EN dans les Réglages).

> **100 % gratuit et open source** — pas de publicité, pas d'abonnement, pas de version « Pro » : toutes les mascottes, tous les effets et toutes les mises à jour sont à toi, pour toujours.
> **Tu aimes MusicPet ?** Un café sur [Ko-fi](https://ko-fi.com/kynothan) est une façon simple de dire merci et de soutenir un outil gratuit et sans pub — merci 💜

> **Site & démo interactive :** [https://kynothan.github.io/MusicPet/](https://kynothan.github.io/MusicPet/) (bilingue FR / EN)
> **Soutenir le projet :** [https://ko-fi.com/kynothan](https://ko-fi.com/kynothan) — facultatif, mais énormément apprécié !
> **Guides détaillés :** [Guide des Réglages](docs/SETTINGS_GUIDE.md) • [Sprites Personnalisés](docs/CUSTOM_SPRITES.md) • [Architecture Technique](docs/ARCHITECTURE.md)

<p align="center">
  <img src="docs/images/stage_trio.png" alt="MusicPet — Mode Scène Trio Basses / Mids / Aigus" width="760" />
</p>

<details>
  <summary><strong>Voir plus de captures d'écran (Galerie 31 mascottes &amp; Page Réglages)</strong></summary>
  <p align="center">
    <img src="docs/images/gallery_31.png" alt="Galerie des 31 mascottes pixel-art en grille 5×5" width="720" />
  </p>
  <p align="center">
    <img src="docs/images/settings_page.png" alt="Page Réglages complète par pet avec curseurs, égaliseur interactif 72 bandes et aperçu en direct" width="720" />
  </p>
</details>

---

## Sommaire

1. [Fonctionnalités principales](#fonctionnalités-principales)
2. [Installation & Lancement](#installation--lancement)
3. [Sources audio prises en charge](#sources-audio-prises-en-charge)
4. [Modes d'affichage (Scène, Bureau & Click-Through)](#modes-daffichage-scène-bureau--click-through)
5. [Les 31 mascottes intégrées & Sprites personnalisés](#les-31-mascottes-intégrées--sprites-personnalisés)
6. [Guide complet des Réglages](#guide-complet-des-réglages)
7. [Contrôles souris & Raccourcis clavier](#contrôles-souris--raccourcis-clavier)
8. [Architecture du projet](#architecture-du-projet)
9. [Soutenir le projet](#soutenir-le-projet)
10. [Dépannage](#dépannage)

---

## Fonctionnalités principales

- **Capture audio directe du PC (Windows WASAPI Loopback)** : fonctionne immédiatement avec Spotify, YouTube, Discord, jeux, DAW, carte son externe (Focusrite, etc.), casque ou enceinte Bluetooth — **sans aucun câble audio virtuel**.
- **Support des entrées audio** : sélectionne aussi n'importe quel micro ou entrée ligne (`Analogue 1 + 2`, etc.).
- **Mode Voix & VTubing (micro / amis)** : branche ton micro comme source pour un pet qui réagit quand tu parles, ou capture la fenêtre d'un appel (`Discord`, `Teams`, `Chrome`…) pour qu'il s'anime avec la voix de tes amis — comme un avatar VTuber, sans câble virtuel.
- **Conçu pour fonctionner avec OBS Studio** : chaque pet est une fenêtre transparente indépendante (vrai alpha par pixel) capturable directement en **Capture de fenêtre** OBS — méthode recommandée — avec en bonus un **Mode OBS** dédié sur fond uni pour la Clé chromatique.
- **Mode multi-pets (1 à 6 compagnons)** : chaque pet dispose de sa propre plage de fréquences (`Freq min` / `Freq max` en Hz), de sa propre détection de pics et de sa propre physique à ressorts.
- **31 mascottes pixel-art animées (6 frames chacune)** : poses `idle`, `blink`, `sleep` (avec `z Z z` après quelques secondes sans mouvement dans la bande de fréquences du pet), `groove_left`, `groove_right` et `hype` sur les beats.
- **Galerie visuelle 5×5 défilante** : 5 mascottes par ligne, 5 lignes visibles (25 tuiles) avec vignettes agrandies et défilement à la molette pour parcourir les 31 mascottes — croix **×** en haut à droite (ou `G` / `Échap`) pour refermer, et `G` l'ouvre aussi depuis les Réglages.
- **Danse vivante et expressive** : chorégraphies multiples (groove gauche/droite, salto 360° sur les gros drops), mode *Fever* sur les enchaînements de pics, particules (notes, étoiles, `z Z z`) et petite promenade de gauche à droite avant de s'endormir après quelques secondes sans mouvement dans sa propre bande de fréquences — chaque pet s'endort indépendamment, même si la musique continue ou si un autre pet danse. Le bouton **Effets** des Réglages (ou `V`) coupe l'égaliseur, les ondes au sol et les particules — les `z Z z` du dodo restent affichés — et l'interrupteur **Marche avant dodo** désactive la promenade pour tous les pets.
- **Vitesse de danse de 0.3× à 1.5× par pet** : règle l'énergie globale de chaque mascotte (`0.5×` = chill, `1.0×` = équilibré, `1.5×` = nerveux), avec boutons **Miroir** (`F`) pour retourner le sprite et **Salto** (saltos 360° ON/OFF) par pet.
- **Aperçu en direct dans les Réglages** : le pet en cours de configuration s'affiche dans un panneau live et réagit à la musique (danse, squash, notes, sommeil) pendant que tu ajustes ses paramètres.
- **Raccourcis clavier partagés Scène ↔ Réglages** : `1`–`6` (choisir un pet), `←`/`→` (mascotte), `F` (Miroir), `O`/`B` (Mode OBS), `P` (Épinglé), `C` (Click-Through), `T` (Mode Bureau), `D` (Démo), `V` (Effets), `Espace` (saut) et `G` (Galerie) fonctionnent aussi dans la page Réglages — seul `R` (groupe aléatoire) reste réservé à la Scène.
- **Interface bilingue Français / Anglais** : sélecteur `FR / EN` dans les Réglages ; tous les textes de l'application proviennent de fichiers de langue (`assets/i18n/fr.json`, `assets/i18n/en.json`), le choix est sauvegardé dans `settings.json`.
- **Sprites 2D personnalisés** : importe n'importe quel `.png`, `.gif` (même animé !), `.webp`, `.jpg` ou spritesheet horizontal par bouton ou par **glisser-déposer**.
- **Mode Bureau natif Windows (vrai alpha par pixel)** : chaque pet possède sa propre fenêtre transparente indépendante (`UpdateLayeredWindow` + `AC_SRC_ALPHA` pré-multiplié) — **zéro contour rose**, placement libre sur tout le bureau (même multi-écrans), toujours au premier plan (*Always on Top*) et option **Click-Through**.
- **8 thèmes graphiques** (`Réglages → Thème`, ou touche `M`) : **Midnight Lo-Fi**, **Cyberpunk Néon**, **Sakura Pastel**, **Sunset Synthwave**, **Forêt Matcha**, **Clair / Nord**, **Dark Minimaliste** et **Windows 95** (bordures 3D biseautées authentiques) — ils habillent toute l'interface (Scène, Réglages, Galerie, Source Audio, Nouveautés, Aide) et les particules signatures du Mode Bureau (pétales, flocons, feuilles, néons…).
- **Nouveautés intégrées (`What's New`)** : clique sur le numéro de version dans l'en-tête des Réglages (ou au lancement après une mise à jour) pour relire le changelog dans une modale déroulante.
- **Sauvegarde automatique** : tous tes réglages, mascottes, sprites personnalisés, langue et positions Scène/Bureau sont enregistrés automatiquement dans `settings.json`.

---

## Installation & Lancement

### Prérequis

- **Windows 10 / 11** (64 bits recommandé pour le Mode Bureau et WASAPI Loopback)
- **Python 3.10 à 3.15** (wheels précompilés disponibles pour toutes ces versions via `pygame-ce`)

### Installer les dépendances

```powershell
pip install -r requirements.txt
```

Dépendances installées :
- `pygame-ce` — Pygame Community Edition (compatible Python 3.10–3.15, rendu 2D, animations et interface)
- `pyaudiowpatch` — capture audio Windows WASAPI (Loopback + entrées)
- `numpy` — FFT temps réel, filtrage par bande et pré-multiplication alpha BGRA
- `Pillow` — génération des spritesheets pixel-art et chargement PNG/GIF animés

### Lancer l'application

- **Méthode rapide** : double-clique sur `Lancer_MusicPet.bat`
- **Depuis un terminal** :

```powershell
python main.py
```

---

## Sources audio prises en charge

Clique sur la barre **Source** (en bas du mode Scène) pour choisir entre **2 modes** :

### 1. Mode Global (1 source pour tous les pets)
Le Mode Global s'applique à **tous** les pets : y revenir efface les sources individuelles définies en Mode Source / Pet. Pour donner une source à **un seul pet** depuis le Mode Global, clique sur **`Source : …`** dans sa carte des Réglages (ou `A`) : l'app bascule en Mode Source / Pet, ce pet prend la nouvelle source et les autres conservent l'ancienne source globale (désormais en ciblé, ex. `[Audio PC] ...`) — la source globale elle-même n'est pas modifiée. Le bouton `Source audio...` de la Scène reste, lui, le réglage de la source globale.
- **`[Audio PC] ...`** (*WASAPI Loopback*) : capture directement ce qui sort sur tes haut-parleurs, ton casque, ton écran ou ta carte son. Tous les pets partagent ce flux et réagissent chacun sur sa plage de fréquences (`Freq min / Freq max`).
- **`[Entrée] ...`** : capture un microphone ou une entrée ligne / instrument.
- **`[Démo] Groove synthétique 124 BPM`** (touche `D`) : rythme de test multi-bandes.

### 2. Mode Source / Pet (Fenêtres WASAPI Process Loopback)
- Assigne une **source audio indépendante à chaque pet** directement depuis les onglets `Pet 1 .. Pet N` du menu Source (un clic sur une source l'applique et referme le sélecteur, comme dans la Galerie) :
  - **`[Fenêtre • Audio] ...` / `[Fenêtre] ...`** : capture le **vrai flux PCM isolé** d'une application Windows précise (**Spotify**, **Discord**, **Chrome**, un jeu...) via l'API native Windows 10/11 **WASAPI Process Loopback** (`VAD\Process_Loopback`) — avec **FFT complet** et sans câble virtuel !
  - **`[Audio PC]` / `[Entrée]`** : tu peux aussi combiner une fenêtre pour Pet 1, ton micro pour Pet 2, et le son global pour Pet 3 !
  - Ajouter un pet (1 → 6) en Mode Source / Pet le crée directement **en ciblé** sur la sortie audio par défaut (`[Audio PC] ...`), pas en Global.
  - Le sélecteur ne propose que des sources ciblées (fenêtres, périphériques, `[Démo]`) : pour revenir à une seule source pour **tous** les pets, utilise l'onglet **`Mode Global`** en haut du sélecteur (il efface les sources individuelles). Dès qu'un pet reçoit une source ciblée (fenêtre, périphérique ou démo), les pets encore sur la source globale basculent eux aussi en ciblé : ils sont épinglés sur la source globale courante (affichée `[Audio PC] ...`). Choisir le périphérique qui est déjà la source globale reste un choix de périphérique, le flux global est simplement réutilisé.

Utilise le bouton **`Rafraîchir`** (ou `↻`) si tu ouvres une nouvelle fenêtre ou branches un périphérique audio après le lancement.

### 3. Mode Voix & VTubing (micro ou voix d'un ami)
MusicPet peut aussi réagir à la **voix** au lieu de la musique, comme un avatar VTuber :

- **Ta propre voix (micro)** : dans **Source**, choisis ton microphone (`[Entrée] ...`) en Mode Global, ou clique sur **`Source audio...` → onglet `Mode Source / Pet`** puis assigne ton micro au pet de ton choix. Le pet s'anime dès que tu parles (bond, squash, pose *hype* sur les syllabes fortes).
- **La voix d'un ami (appel, stream, vocal)** : en **Mode Source / Pet**, sélectionne la fenêtre de l'application d'appel (`[Fenêtre • Audio] Discord`, `Teams`, `Chrome`, etc.) pour que le pet réagisse à ce qui sort de cet appel — même si ton propre micro est déjà pris ou si tu portes un casque.
- **Plusieurs voix en même temps** : donne à chaque pet une source différente (toi en `[Entrée]`, ton ami via `[Fenêtre • Audio]`, la musique via `[Audio PC]`) ou une bande différente (ex. `80–12000 Hz` pour la voix, `200–4000 Hz` pour la parole, `20–165 Hz` pour la musique) : chacun réagit à sa propre source.
- **Réglages conseillés pour la voix** : `Attack` court (`15–40 ms`), `Release` moyen (`120–220 ms`), `Threshold` autour de `0.10–0.18` (coupe le souffle/le bruit de fond), `Sensitivity` `1.0–1.5`, et `Spring frequency` `4–5 Hz` pour des rebonds vifs à chaque mot. Le panneau **`Aperçu en direct`** des Réglages permet de tester ton micro immédiatement.

Astuce VTubing : active **`Bureau`** (Mode Bureau) ou **`OBS`** pour afficher ton pet-avatar en overlay transparent par-dessus ton jeu ou ta capture, avec **Click-Through** activé pour continuer à jouer sans être gêné.

---

## Modes d'affichage (Scène, Bureau & Click-Through)

### 1. Mode Scène (fenêtre complète)
- Fenêtre redimensionnable avec **égaliseur 24 bandes** coloré par fréquences, VU-mètre individuel sous chaque pet et barre de contrôle complète.
- **Always on Top** actif par défaut (bouton **`Épinglé`** ou touche `P`) pour garder MusicPet visible au-dessus de tes autres applications.
- Le bouton **`Recentrer`** (dock du bas, à côté de Click-Through) remet tous les pets à leur position par défaut (Scène et Bureau).

### 2. Mode Bureau (compagnons flottants indépendants)
- Clique sur **`Bureau`** (ou appuie sur `T` / `Ctrl + Alt + T`).
- La fenêtre de contrôle se masque et **chaque pet visible devient sa propre fenêtre transparente indépendante**, toujours au premier plan (`WS_EX_TOPMOST`, sans icône supplémentaire dans la barre des tâches via `WS_EX_TOOLWINDOW`).
- **Rendu alpha par pixel** (`UpdateLayeredWindow` + BGRA pré-multiplié) : transparence parfaite sur les bords lissés, les PNG semi-transparents, les particules et l'opacité individuelle de chaque pet.
- **Placement indépendant** : maintiens **`Ctrl + Clic gauche`** pour déplacer chaque pet où tu veux sur ton ou tes écrans (et **`Ctrl + Molette`** pour changer sa taille) ; sa position est mémorisée séparément pour chaque pet.
- **Revenir en Mode Scène** : fais un **clic droit** sur n'importe quel pet ou appuie sur **`Ctrl + Alt + T`**.

### 3. Option Click-Through (`WS_EX_TRANSPARENT`)
- Active **`Click-Through`** (bouton en bas du Mode Scène, dans `Réglages`, touche `C`, ou raccourci global **`Ctrl + Alt + C`**).
- En Mode Bureau, tous tes clics souris **traversent les pets** pour interagir directement avec tes fenêtres, navigateur ou jeux situés derrière.
- **Astuce pratique** : même quand **Click-Through** est activé, maintenir **`Ctrl`** suspend temporairement le Click-Through pour te permettre de déplacer (`Ctrl + Clic-glisser`) ou redimensionner (`Ctrl + Molette`) n'importe quel pet à la volée, puis le Click-Through reprend automatiquement dès que tu relâches `Ctrl` !
- Raccourcis globaux Windows (actifs même quand une autre application a le focus) :
  - **`Ctrl + Alt + C`** : réactiver / désactiver le Click-Through
  - **`Ctrl + Alt + T`** : quitter / activer le Mode Bureau

### 4. Utiliser MusicPet dans OBS Studio

MusicPet est **conçu pour fonctionner avec OBS Studio**. Deux méthodes au choix, la première étant la plus recommandée :

- **Méthode 1 — Capturer chaque pet individuellement en Mode Bureau (recommandé)** :
  1. Vérifie que **`Bureau OBS : ON`** est actif dans **Réglages (`S`)** (activé par défaut — retire le drapeau Windows `WS_EX_TOOLWINDOW` qu'OBS ignore).
  2. Passe en **Mode Bureau (`T`)** : chaque pet devient sa propre fenêtre transparente indépendante en alpha par pixel.
  3. Dans OBS Studio : **Sources → `+` → Capture de fenêtre** → chaque pet apparaît séparément sous le nom **`MusicPet - Pet 1 (Basses)`**, **`MusicPet - Pet 2 (Mids)`**, etc. (choisis la méthode de capture **Windows 10 (1903 et ultérieures)**).
  4. Avantage : transparence **native sans Clé chromatique**, chaque pet se place et se redimensionne indépendamment dans ta scène OBS, et tu peux en superposer autant que tu veux (Basses / Mids / Aigus…).

- **Méthode 2 — Mode OBS dédié (fond uni + Clé chromatique)** :
  1. Clique sur le bouton **`OBS`** (ou touche **`O`**) dans MusicPet : la fenêtre passe sans interface sur un fond uni (**Vert `#00FF00`** par défaut ; appuie sur **`B`** pour alterner *Vert / Bleu / Magenta / Sombre* si ta mascotte est verte !).
  2. Dans OBS Studio : **Sources → `+` → Capture de fenêtre** → sélectionne **`[python.exe]: MusicPet - Capture OBS`**.
  3. Ajoute un filtre **Clé chromatique (Chroma Key)** sur la source → transparence propre sans aucun bouton ! *(Clic droit ou `O` pour quitter le Mode OBS).*

---

## Les 31 mascottes intégrées & Sprites personnalisés

### Les 31 mascottes pixel-art (`assets/sprites/`)

Ouvre la **Galerie visuelle** (bouton **`Galerie`** ou touche `G`, depuis la Scène comme depuis les Réglages) pour toutes les voir : grille **5×5 défilante** (5 mascottes par ligne, vignettes agrandies, molette pour descendre). Une croix **×** en haut à droite la referme (comme `G` ou `Échap`). Survole une tuile pour prévisualiser sa pose *hype* :

| # | Nom | Style | # | Nom | Style |
|---|---|---|---|---|---|
| 1 | **Neko Beats** | Chat avec casque DJ | 17 | **Capy Vibe** | Capybara + mandarine |
| 2 | **Robo-DJ** | Robot CRT égaliseur | 18 | **Buzzy Beat** | Abeille ronde |
| 3 | **Slime Groove** | Slime lunettes de soleil | 19 | **Champi Jam** | Champignon à pois |
| 4 | **Kero Bass** | Grenouille verte | 20 | **Pico Rock** | Cactus fleuri en pot |
| 5 | **Boo Lo-Fi** | Fantôme studio avec casque | 21 | **Boba Swing** | Bubble tea kawaii |
| 6 | **Shiba Funk** | Shiba Inu bandana rouge | 22 | **Nova Spark** | Étoile cosmique dorée |
| 7 | **Axo Pop** | Axolotl rose aux branchies | 23 | **K7 Retro** | Cassette audio années 80 |
| 8 | **Pingo Chill** | Manchot écharpe cyan | 24 | **Coin-Coin** | Canard pixel-art au bec animé |
| 9 | **Pando Drum** | Panda batteur | 25 | **Félix** | Chat roux |
| 10 | **Zorg Synth** | Alien à 3 yeux | 26 | **Mimi** | Chat calico |
| 11 | **Mochi Hop** | Lapin aux longues oreilles | 27 | **Loulou** | Canard jaune |
| 12 | **Kitsu Vinyl** | Renard casque doré | 28 | **Daisy** | Canard blanc |
| 13 | **Octo Dub** | Poulpe à casquette | 29 | **Lino** | Lapin brun |
| 14 | **Couac Disco** | Canard coupe afro disco | 30 | **Lily** | Lapin blanc à nœud rose |
| 15 | **Rex Stomp** | Petit T-Rex pixel | 31 | **Floflo** | Fleur souriante jaune & orange |
| 16 | **Hibou Night** | Chouette violette | | | |

### Importer tes propres sprites 2D

Formats acceptés : **`.png`**, **`.gif`** (animés ou fixes), **`.webp`**, **`.jpg`**, **`.bmp`**.

- **Glisser-déposer** : glisse un fichier image directement sur un pet (en Mode Scène **ou** directement sur un pet flottant en Mode Bureau).
- **Via bouton** : sélectionne un pet puis clique sur **`+ Sprite Perso`** (ou la tuile **`+ Perso`** dans la Galerie).
- **Détection automatique** :
  - **GIF animé** : toutes les frames sont extraites et la vitesse d'animation s'accélère avec la musique.
  - **Spritesheet horizontal PNG** (largeur multiple exacte de la hauteur, 2 à 12 frames) : découpé automatiquement.
  - **Image fixe PNG/JPG** : animée automatiquement avec squash & stretch, rebonds, inclinaison et retournement sur les forts beats.

---

## Guide complet des Réglages

Clique sur **`Réglages`** (ou touche `S`) pour ouvrir la page de configuration complète. Le bouton **`?`** de l'en-tête ouvre l'**aide** : raccourcis clavier (Scène & Réglages), raccourcis globaux, souris et astuces (fermeture par `×`, `Échap` ou clic à l'extérieur). Les raccourcis de la Scène (`1`–`6`, `←`/`→`, `F`, `M`, `V`, `P`, `C`, `D`, `T`, `O`, `Espace`, `G`) restent actifs dans cette page (sauf `R`, réservé à la Scène). Un clic sur le **numéro de version** (en-tête, à côté de **♥ Soutenir**) rouvre la modale **Nouveautés** (changelog), et le bouton **♥ Soutenir** ouvre directement [ko-fi.com/kynothan](https://ko-fi.com/kynothan).

### Réglages globaux (dans l'ordre de la carte du haut)

| Paramètre | Description |
|---|---|
| **Langue (`FR` / `EN`)** | En-tête : bascule instantanément toute l'interface entre français et anglais (choix sauvegardé dans `settings.json`). |
| **Nombre de pets (`1` à `6`)** | Choisit combien de mascottes dansent en simultané (répartition automatique des bandes de fréquences par défaut). |
| **Frame rate** | Fréquence de rafraîchissement : `30`, `60`, `90`, `120`, `144` ou `240 fps`. |
| **Reset all** | Restaure les valeurs par défaut pour le nombre de pets actuel (les sprites choisis sont conservés) — chaque pet revient sur la source audio globale. |
| **Click-Through (`ON`/`OFF`)** | Laisse passer les clics à travers les pets en Mode Bureau (`Ctrl + Alt + C`). |
| **Topmost (`ON`/`OFF`)** | Maintient la fenêtre Scène au-dessus de toutes les autres applications (`P`). |
| **Bureau OBS (`ON`/`OFF`)** | Rend chaque fenêtre de pet visible dans la Capture de fenêtre d'OBS. |
| **Auto Bureau (`ON`/`OFF`)** | Lance directement MusicPet en Mode Bureau transparent au prochain démarrage. |
| **Effets (`ON`/`OFF`)** | Active / désactive les effets visuels : égaliseur, ondes au sol et particules (notes, cœurs, étoiles, confettis) — les « zzz » du dodo restent affichés (`V`). |
| **Marche avant dodo (`ON`/`OFF`)** | Autorise **tous les pets** à faire leur petite marche de gauche à droite avant de s'endormir quand leur bande est silencieuse (`OFF` : ils restent sur place avant le dodo). |
| **Onde de choc (`ON`/`OFF`)** | Affiche l'onde de choc (anneau au sol) sous chaque pet en **Mode Bureau** lorsqu'un son déclenche un pic (`OFF` : aucun anneau sous les pets sur le bureau ; la Scène reste inchangée). |
| **Thème** | Liste déroulante des 8 thèmes graphiques (Midnight Lo-Fi, Cyberpunk Néon, Sakura Pastel, Sunset Synthwave, Forêt Matcha, Clair / Nord, Dark Minimaliste, Windows 95) — habille toute l'interface ; touche `M` pour passer au suivant. |
| **Mise à jour** | En-tête : vérifie et installe automatiquement les nouvelles versions depuis GitHub Releases. |
| **Numéro de version** *(en-tête)* | Clique sur `vX.Y.Z` pour rouvrir la modale **Nouveautés** (changelog de la version en cours). |
| **♥ Soutenir** *(en-tête)* | Bouton corail à côté du numéro de version : ouvre `ko-fi.com/kynothan` dans le navigateur — MusicPet est 100 % gratuit, un café encourage l'équipe. |
| **Presets (`1` à `4`)** *(dans la Galerie)* | 4 emplacements pour sauvegarder/restaurer ta configuration complète : nombre de pets, mascottes/sprites et tous les réglages audio, physique et position de chaque pet. |

### Réglages par pet

Sélectionne un onglet (`Pet 1`, `Pet 2`, ...) puis ajuste chaque valeur :

- **Clic simple** dans un champ : focus pour taper un nombre exact (`Entrée` valide, `Tab` passe au champ suivant).
- **Double-clic** dans un champ : sélectionne toute la valeur pour la **remplacer directement** dès la première touche tapée.
- **Boutons `-` / `+`** : un clic ajuste d'un pas ; **maintiens le bouton appuyé** pour faire varier la valeur en continu (délai initial puis répétition rapide).
- **Molette** en survolant la ligne : ajuste aussi la valeur.

Un **VU-mètre temps réel** affiche le niveau de la bande choisie avec deux repères verticaux : **or** = `Threshold`, **cyan** = `Peak threshold`.

Les 5 presets **`Basses`**, **`Mids`**, **`Aigus`**, **`Full`** et **`Voix`** (micro / VTubing) appliquent **toutes les valeurs audio & physique** du pet en cours (fréquences, sensitivity, threshold, attack, release, peak, min. peak gap, squash, horizontal link, spring freq/damping, vitesse danse, timing offset) avec un réglage cohérent par bande (la taille d'image, l'opacité et la position sont conservées). Les boutons **`Miroir`** (raccourci `F`) et **`Salto`** activent/désactivent le retournement horizontal et les saltos 360° du pet en cours. Le bouton **`Source : …`** (raccourci `A`) ouvre le sélecteur **Source Audio** — onglets *Mode Global* (1 source pour tous) et *Mode Source / Pet* (fenêtre d'appli, périphérique/micro ou démo pour ce pet) — avec une croix **×** en haut à droite pour le fermer. L'import de sprite perso se fait depuis la Scène (`+ Sprite Perso`) ou la Galerie (tuile `+ Perso`). **`Reset pet`** restaure les réglages audio & physique du pet et remet sa source sur la source globale (sprite et position conservés).

Un panneau **`Aperçu en direct`** en bas de la carte montre le **pet sélectionné en train de réagir à la musique** (même animator, mêmes effets que sur la Scène) avec un badge **Réaction** : *Repos*, *Clignement*, *Endormi*, *Danse*, *Hype !*.

| Paramètre | Plage | Effet |
|---|---|---|
| **Freq min / Freq max (Hz)** | `20` ~ `20000 Hz` | Plage de fréquences écoutée par ce pet (presets complets : *Basses* `20-165`, *Mids* `165-2000`, *Aigus* `2000-14000`, *Full* `20-16000`). |
| **Sensitivity** | `0.1` ~ `10×` | Multiplicateur d'amplitude du signal sur cette bande. |
| **Threshold** | `0` ~ `0.95` | Seuil minimal (noise gate) : tout signal en dessous est ignoré. |
| **Attack (ms)** | `1` ~ `2000 ms` | Vitesse de montée de la réaction (plus petit = plus nerveux/instantané). |
| **Release (ms)** | `1` ~ `5000 ms` | Vitesse de relâchement / retour au repos (plus grand = mouvement plus fluide). |
| **Peak threshold** | `0` ~ `1` | Sensibilité de déclenchement des pics/beats (sauts, pose *hype*, notes de musique). |
| **Min. peak gap (ms)** | `20` ~ `2000 ms` | Délai minimal entre deux pics consécutifs (évite les doubles déclenchements sur un même kick). |
| **Squash amount (%)** | `0` ~ `60 %` | Amplitude de l'écrasement vertical sur les basses et les réceptions de saut. |
| **Horizontal link (%)** | `0` ~ `150 %` | Couplage de l'élargissement horizontal quand le pet s'écrase (`100 %` = conservation du volume cartoon, `0 %` = aucun étirement horizontal). |
| **Spring frequency (Hz)** | `1` ~ `12 Hz` | Fréquence propre du ressort physique (plus élevée = rebond plus rapide et nerveux). |
| **Spring damping** | `1` ~ `40` | Amortissement du ressort (faible = très gélatineux/rebondissant, élevé = sec et contrôlé). |
| **Dance speed** | `0.3` ~ `1.5×` | Vitesse et énergie globale de la danse de ce pet (`0.5×` = doux/chill, `1.0×` = équilibré, `1.5×` = nerveux). |
| **Image size (px)** | `64` ~ `1024 px` | Taille d'affichage du pet en pixels (aussi réglable à la molette). |
| **Opacity (%)** | `6` ~ `100 %` | Transparence individuelle du pet (fonctionne en Scène **et** en Mode Bureau). |
| **Timing offset (ms)** | `-500` ~ `+500 ms` | Décalage temporel audio (une valeur positive retarde la réaction du pet pour compenser une latence d'enceinte Bluetooth ou de sortie audio). |

---

## Contrôles souris & Raccourcis clavier

### Souris

| Action | Mode Scène | Mode Bureau |
|---|---|---|
| **Clic gauche** sur un pet | Sélectionne & fait sauter le pet | Fait sauter le pet (hors Click-Through) |
| **Déplacer un pet** | Cliquer-glisser sur le pet | **`Ctrl + Clic gauche`** (glisser) — fonctionne même en Click-Through ! |
| **Redimensionner** | Molette sur le pet (`±16 px`) | **`Ctrl + Molette`** sur le pet (`±16 px`) — fonctionne même en Click-Through ! |
| **Poignée coin haut-droit** | Redimensionne le pet sélectionné | — |
| **Glisser-déposer PNG/GIF** | Change le sprite du pet ciblé | Change le sprite du pet ciblé |
| **Clic droit** sur un pet | — | Quitte le Mode Bureau (retour Scène) |
| **Bouton `Recentrer`** (dock Scène) | Replace tous les pets à leur position par défaut (Scène & Bureau) | — |

### Clavier

> Ces raccourcis fonctionnent en **vue Scène** et dans la page **Réglages** (sauf `R`, réservé à la Scène) ; dans les Réglages ils sont ignorés pendant la saisie d'un champ numérique.

| Raccourci | Action |
|---|---|
| `S` | Ouvrir / fermer la page **Réglages** |
| `G` | Ouvrir / fermer la **Galerie visuelle (31 mascottes)** |
| `A` | Ouvrir / fermer le sélecteur **Source audio** (Mode Global ou Source / Pet) |
| `M` | Passer au **thème graphique** suivant (8 thèmes) |
| `1` à `6` | Sélectionner rapidement le Pet 1 à 6 |
| `←` / `→` | Changer de mascotte pour le pet sélectionné |
| `R` | Tirer un groupe **Aléatoire** parmi les 31 mascottes |
| `F` | Retourner horizontalement (**Miroir**) le sprite du pet sélectionné |
| `Espace` | Faire sauter tous les pets |
| `P` | Activer / désactiver **Always on Top** (*Épinglé*) |
| `V` | Afficher / masquer les effets visuels (égaliseur, ondes au sol, particules — les « zzz » du dodo restent) |
| `D` | Activer / désactiver le **Mode Démo (124 BPM)** |
| `C` | Activer / désactiver **Click-Through** |
| `O` | Activer / quitter le **Mode OBS** (fond vert sans interface ; `B` change la couleur du fond) |
| `T` | Activer / quitter le **Mode Bureau** |
| `Échap` | Fermer la fenêtre modale / Réglages / quitter |
| **`Ctrl + Alt + C`** *(global)* | Activer / désactiver **Click-Through** depuis n'importe quelle application |
| **`Ctrl + Alt + T`** *(global)* | Entrer / quitter le **Mode Bureau** depuis n'importe quelle application |

---

## Architecture du projet

```text
MusicPet\
├── main.py                  # Boucle principale, événements Scène / Réglages / Mode Bureau
├── Lancer_MusicPet.bat      # Lanceur Windows par double-clic
├── requirements.txt         # Dépendances Python
├── settings.json            # Configuration sauvegardée automatiquement (dont la langue)
├── README.md                # Documentation complète
├── assets/
│   ├── i18n/
│   │   ├── fr.json          # Textes français de l'interface
│   │   └── en.json          # Textes anglais de l'interface
│   └── sprites/             # 31 spritesheets pixel-art PNG (192x32, 6 frames)
├── docs/                    # Site GitHub Pages bilingue (index.html, i18n.js, app.js, style.css, images)
└── src/
    ├── audio_engine.py      # Capture WASAPI Loopback/Entrée, FFT, buffer Timing Offset & DSP par pet
    ├── desktop_pets.py      # Fenêtres Windows indépendantes per-pixel alpha (UpdateLayeredWindow)
    ├── i18n.py              # Chargeur de traductions JSON (t(), set_language())
    ├── mascots_pack.py      # Générateurs pixel-art des 28 mascottes additionnelles (dont Floflo)
    ├── pet_animator.py      # Oscillateur à ressort (Spring freq/damping), squash/stretch & particules
    ├── settings.py          # Modèles AppSettings / PetConfig et persistance JSON
    ├── settings_ui.py       # Page Réglages : langue, champs numériques, presets, VU-mètre & aperçu en direct
    ├── sprite_generator.py  # Canvas pixel-art + 3 mascottes de base + export PNG
    ├── sprite_loader.py     # Chargement spritesheets, PNG, GIF animés & rognage alpha
    ├── ui.py                # Composants UI (boutons, égaliseur, sélecteur audio, Galerie 5×5 des 31 mascottes)
    └── win_overlay.py       # Helpers Win32 (Always on Top, raccourcis globaux, visibilité fenêtre)
```

---

## Soutenir le projet

**MusicPet est 100 % gratuit et open source** : pas de publicité, pas d'abonnement, pas de version « Pro » limitée. Les 31 mascottes, les sprites personnalisés, les modes Bureau / OBS / VTubing et toutes les mises à jour sont accessibles à tout le monde, gratuitement.

MusicPet est un projet passion, développé sur notre temps libre par une petite équipe et partagé gratuitement. Si les mascottes t'accompagnent au quotidien, tu peux soutenir le projet sur Ko-fi : chaque café est un encouragement concret à poursuivre cet outil gratuit, indépendant et sans publicité. Un petit geste, jamais une obligation — et partager MusicPet autour de toi aide tout autant 💜

<p align="center">
  <a href="https://ko-fi.com/kynothan" target="_blank" rel="noopener">
    <img src="https://img.shields.io/badge/%E2%98%95_Offrir_un_caf%C3%A9_%C3%A0_Kynothan-ko--fi.com%2Fkynothan-ff5e5b?style=for-the-badge&logo=kofi&logoColor=white" alt="Soutenir MusicPet sur Ko-fi" />
  </a>
</p>

- **Gratuit, sans piège** : aucune inscription, aucune limite de fonctionnalités, aucun filigrane.
- **Soutien 100 % facultatif** : un café, un abonnement mensuel ou simplement partager le projet autour de toi — chaque geste compte 💜
- **Idées & retours** : ouvre une [issue sur GitHub](https://github.com/Kynothan/MusicPet/issues) ou propose ta propre mascotte !

Merci d'utiliser MusicPet — et fais bien danser tes compagnons ! 🎶

---

## Dépannage

- **Les pets ne bougent pas quand je lance une musique :**
  - Vérifie dans la barre **Source** que le bon périphérique `[Audio PC]` correspondant à ta sortie Windows active (ex. Focusrite, Bose, casque) est bien sélectionné.
  - Clique sur **`Démo`** (`D`) pour confirmer que les animations fonctionnent, puis reviens sur ta source audio.
  - Dans **Réglages (`S`)**, vérifie que `Sensitivity` n'est pas trop bas et que `Threshold` est inférieur au niveau affiché sur le VU-mètre de la bande (et observe l'**Aperçu en direct** en bas de la page).
- **Je suis bloqué en Click-Through en Mode Bureau :**
  - Appuie sur **`Ctrl + Alt + C`** pour désactiver le Click-Through, ou **`Ctrl + Alt + T`** pour revenir immédiatement en Mode Scène.
- **Un pet est parti hors de l'écran :**
  - Reviens en Mode Scène (`Ctrl + Alt + T`) et clique sur **`Recentrer`** dans le dock du bas (à côté de Click-Through) pour remettre tous les pets à leur position par défaut.
- **Je veux changer la langue de l'application :**
  - Ouvre **`Réglages`** (`S`) et clique sur **`FR`** ou **`EN`** en haut à droite (à côté de « Retour Scène »). Le changement est immédiat et mémorisé.
- **Erreur `Failed to build 'pygame'` sur Python 3.14 / 3.15 :**
  - Le projet utilise **`pygame-ce`** (Pygame Community Edition) qui fournit des wheels précompilés jusqu'à Python 3.15. Fais simplement `git pull` puis `pip install -r requirements.txt` (si l'ancien `pygame` était déjà installé, lance `pip uninstall -y pygame && pip install -r requirements.txt`).
- **Erreur au lancement sur `pyaudiowpatch` :**
  - Réinstalle les dépendances avec `pip install -r requirements.txt` (sur Windows, `pyaudiowpatch` s'installe directement via wheel précompilé).
