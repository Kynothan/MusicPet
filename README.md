# MusicPet

[![Page GitHub](https://img.shields.io/badge/Page_GitHub-kynothan.github.io%2FMusicPet-7c63f6?style=for-the-badge)](https://kynothan.github.io/MusicPet/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-4ceefa?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Windows](https://img.shields.io/badge/Windows-10%20%2F%2011-ff62be?style=for-the-badge&logo=windows&logoColor=white)](#installation--lancement)

**MusicPet** est une application Windows en Python qui capture en temps réel l'audio de ton PC (**son système WASAPI Loopback** ou **microphone / entrée ligne**) et anime de **1 à 6 mascottes 2D** indépendantes au rythme de la musique, avec une fenêtre **Always on Top**, un **Mode Bureau transparent sans contour** (vrai alpha par pixel) et un mode **Click-Through**.

> **Site & démo interactive :** [https://kynothan.github.io/MusicPet/](https://kynothan.github.io/MusicPet/)
> **Guides détaillés :** [Guide des Réglages](docs/SETTINGS_GUIDE.md) • [Sprites Personnalisés](docs/CUSTOM_SPRITES.md) • [Architecture Technique](docs/ARCHITECTURE.md)

<p align="center">
  <img src="docs/images/stage_trio.png" alt="MusicPet — Mode Scène Trio Basses / Mids / Aigus" width="760" />
</p>

<details>
  <summary><strong>Voir plus de captures d'écran (Galerie 23 mascottes &amp; Page Réglages)</strong></summary>
  <p align="center">
    <img src="docs/images/gallery_23.png" alt="Galerie des 23 mascottes pixel-art" width="720" />
  </p>
  <p align="center">
    <img src="docs/images/settings_page.png" alt="Page Réglages complète par pet" width="720" />
  </p>
</details>

---

## Sommaire

1. [Fonctionnalités principales](#fonctionnalités-principales)
2. [Installation & Lancement](#installation--lancement)
3. [Sources audio prises en charge](#sources-audio-prises-en-charge)
4. [Modes d'affichage (Scène, Bureau & Click-Through)](#modes-daffichage-scène-bureau--click-through)
5. [Les 23 mascottes intégrées & Sprites personnalisés](#les-23-mascottes-intégrées--sprites-personnalisés)
6. [Guide complet des Réglages](#guide-complet-des-réglages)
7. [Contrôles souris & Raccourcis clavier](#contrôles-souris--raccourcis-clavier)
8. [Architecture du projet](#architecture-du-projet)
9. [Dépannage](#dépannage)

---

## Fonctionnalités principales

- **Capture audio directe du PC (Windows WASAPI Loopback)** : fonctionne immédiatement avec Spotify, YouTube, Discord, jeux, DAW, carte son externe (Focusrite, etc.), casque ou enceinte Bluetooth — **sans aucun câble audio virtuel**.
- **Support des entrées audio** : sélectionne aussi n'importe quel micro ou entrée ligne (`Analogue 1 + 2`, etc.).
- **Mode multi-pets (1 à 6 compagnons)** : chaque pet dispose de sa propre plage de fréquences (`Freq min` / `Freq max` en Hz), de sa propre détection de pics et de sa propre physique à ressorts.
- **23 mascottes pixel-art animées (6 frames chacune)** : poses `idle`, `blink`, `sleep` (avec `z Z z` après quelques secondes de silence), `groove_left`, `groove_right` et `hype` sur les beats.
- **Sprites 2D personnalisés** : importe n'importe quel `.png`, `.gif` (même animé !), `.webp`, `.jpg` ou spritesheet horizontal par bouton ou par **glisser-déposer**.
- **Mode Bureau natif Windows (vrai alpha par pixel)** : chaque pet possède sa propre fenêtre transparente indépendante (`UpdateLayeredWindow` + `AC_SRC_ALPHA` pré-multiplié) — **zéro contour rose**, placement libre sur tout le bureau (même multi-écrans), toujours au premier plan (*Always on Top*) et option **Click-Through**.
- **Sauvegarde automatique** : tous tes réglages, mascottes, sprites personnalisés et positions Scène/Bureau sont enregistrés automatiquement dans `settings.json`.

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
- **`[Audio PC] ...`** (*WASAPI Loopback*) : capture directement ce qui sort sur tes haut-parleurs, ton casque, ton écran ou ta carte son. Tous les pets partagent ce flux et réagissent chacun sur sa plage de fréquences (`Freq min / Freq max`).
- **`[Entrée] ...`** : capture un microphone ou une entrée ligne / instrument.
- **`[Démo] Groove synthétique 124 BPM`** (touche `D`) : rythme de test multi-bandes.

### 2. Mode Source / Pet (Fenêtres WASAPI Process Loopback)
- Assigne une **source audio indépendante à chaque pet** directement depuis les onglets `Pet 1 .. Pet N` du menu Source :
  - **`[Fenêtre • Audio] ...` / `[Fenêtre] ...`** : capture le **vrai flux PCM isolé** d'une application Windows précise (**Spotify**, **Discord**, **Chrome**, un jeu...) via l'API native Windows 10/11 **WASAPI Process Loopback** (`VAD\Process_Loopback`) — avec **FFT complet** et sans câble virtuel !
  - **`[Audio PC]` / `[Entrée]`** : tu peux aussi combiner une fenêtre pour Pet 1, ton micro pour Pet 2, et le son global pour Pet 3 !

Utilise le bouton **`Rafraîchir`** (ou `↻`) si tu ouvres une nouvelle fenêtre ou branches un périphérique audio après le lancement.

---

## Modes d'affichage (Scène, Bureau & Click-Through)

### 1. Mode Scène (fenêtre complète)
- Fenêtre redimensionnable avec **égaliseur 24 bandes** coloré par fréquences, VU-mètre individuel sous chaque pet et barre de contrôle complète.
- **Always on Top** actif par défaut (bouton **`Épinglé`** ou touche `P`) pour garder MusicPet visible au-dessus de tes autres applications.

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

Deux méthodes au choix :

- **Méthode 1 — Mode OBS dédié (recommandé, 100 % compatible toutes versions OBS)** :
  1. Clique sur le bouton **`OBS`** (ou touche **`O`**) dans MusicPet : la fenêtre passe sans interface sur un fond uni (**Vert `#00FF00`** par défaut ; appuie sur **`B`** pour alterner *Vert / Bleu / Magenta / Sombre* si ta mascotte est verte !).
  2. Dans OBS Studio : **Sources → `+` → Capture de fenêtre** → sélectionne **`[python.exe]: MusicPet - Capture OBS`**.
  3. Ajoute un filtre **Clé chromatique (Chroma Key)** sur la source → transparence propre sans aucun bouton ! *(Clic droit ou `O` pour quitter le Mode OBS).*

- **Méthode 2 — Capturer chaque pet individuellement en Mode Bureau** :
  1. Vérifie que **`Bureau OBS : ON`** est actif dans **Réglages (`S`)** (activé par défaut — retire le drapeau Windows `WS_EX_TOOLWINDOW` qu'OBS ignore).
  2. Passe en **Mode Bureau (`T`)**.
  3. Dans OBS Studio : **Capture de fenêtre** → chaque pet apparaît séparément sous le nom **`MusicPet - Pet 1 (Basses)`**, **`MusicPet - Pet 2 (Mids)`**, etc. (choisis la méthode de capture **Windows 10 (1903 et ultérieures)**).

---

## Les 23 mascottes intégrées & Sprites personnalisés

### Les 23 mascottes pixel-art (`assets/sprites/`)

Ouvre la **Galerie visuelle** (bouton **`Galerie`** ou touche `G`) pour toutes les voir en grille 6×4 — survole une tuile pour prévisualiser sa pose *hype* :

| # | Nom | Style | # | Nom | Style |
|---|---|---|---|---|---|
| 1 | **Neko Beats** | Chat avec casque DJ | 13 | **Octo Dub** | Poulpe à casquette |
| 2 | **Robo-DJ** | Robot CRT égaliseur | 14 | **Couac Disco** | Canard coupe afro disco |
| 3 | **Slime Groove** | Slime lunettes de soleil | 15 | **Rex Stomp** | Petit T-Rex pixel |
| 4 | **Kero Bass** | Grenouille verte | 16 | **Hibou Night** | Chouette violette |
| 5 | **Boo Lo-Fi** | Fantôme studio avec casque | 17 | **Capy Vibe** | Capybara + mandarine |
| 6 | **Shiba Funk** | Shiba Inu bandana rouge | 18 | **Buzzy Beat** | Abeille ronde |
| 7 | **Axo Pop** | Axolotl rose aux branchies | 19 | **Champi Jam** | Champignon à pois |
| 8 | **Pingo Chill** | Manchot écharpe cyan | 20 | **Pico Rock** | Cactus fleuri en pot |
| 9 | **Pando Drum** | Panda batteur | 21 | **Boba Swing** | Bubble tea kawaii |
| 10 | **Zorg Synth** | Alien à 3 yeux | 22 | **Nova Spark** | Étoile cosmique dorée |
| 11 | **Mochi Hop** | Lapin aux longues oreilles | 23 | **K7 Retro** | Cassette audio années 80 |
| 12 | **Kitsu Vinyl** | Renard casque doré | | | |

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

Clique sur **`Réglages`** (ou touche `S`) pour ouvrir la page de configuration complète.

### Réglages globaux

| Paramètre | Description |
|---|---|
| **Nombre de pets (`1` à `6`)** | Choisit combien de mascottes dansent en simultané (répartition automatique des bandes de fréquences par défaut). |
| **Frame rate** | Fréquence de rafraîchissement : `30`, `60`, `90`, `120`, `144` ou `240 fps`. |
| **Click-Through (`ON`/`OFF`)** | Laisse passer les clics à travers les pets en Mode Bureau (`Ctrl + Alt + C`). |
| **Always on Top (`ON`/`OFF`)** | Maintient la fenêtre Scène au-dessus de toutes les autres applications (`P`). |

### Réglages par pet

Sélectionne un onglet (`Pet 1`, `Pet 2`, ...) puis ajuste chaque valeur en **cliquant dans le champ pour taper un nombre exact** (`Entrée` valide, `Tab` passe au champ suivant), via les boutons **`-` / `+`**, ou avec la **molette** en survolant la ligne.

Un **VU-mètre temps réel** affiche le niveau de la bande choisie avec deux repères verticaux : **or** = `Threshold`, **cyan** = `Peak threshold`.

| Paramètre | Plage | Effet |
|---|---|---|
| **Freq min / Freq max (Hz)** | `20` ~ `20000 Hz` | Plage de fréquences écoutée par ce pet (presets rapides : *Basses* `20-165`, *Mids* `165-2000`, *Aigus* `2000-14000`, *Full* `20-16000`). |
| **Sensitivity** | `0.1` ~ `10×` | Multiplicateur d'amplitude du signal sur cette bande. |
| **Threshold** | `0` ~ `0.95` | Seuil minimal (noise gate) : tout signal en dessous est ignoré. |
| **Attack (ms)** | `1` ~ `2000 ms` | Vitesse de montée de la réaction (plus petit = plus nerveux/instantané). |
| **Release (ms)** | `1` ~ `5000 ms` | Vitesse de relâchement / retour au repos (plus grand = mouvement plus fluide). |
| **Squash amount (%)** | `0` ~ `60 %` | Amplitude de l'écrasement vertical sur les basses et les réceptions de saut. |
| **Horizontal link (%)** | `0` ~ `150 %` | Couplage de l'élargissement horizontal quand le pet s'écrase (`100 %` = conservation du volume cartoon, `0 %` = aucun étirement horizontal). |
| **Spring frequency (Hz)** | `1` ~ `12 Hz` | Fréquence propre du ressort physique (plus élevée = rebond plus rapide et nerveux). |
| **Spring damping** | `1` ~ `40` | Amortissement du ressort (faible = très gélatineux/rebondissant, élevé = sec et contrôlé). |
| **Peak threshold** | `0` ~ `1` | Sensibilité de déclenchement des pics/beats (sauts, pose *hype*, notes de musique). |
| **Min. peak gap (ms)** | `20` ~ `2000 ms` | Délai minimal entre deux pics consécutifs (évite les doubles déclenchements sur un même kick). |
| **Image size (px)** | `64` ~ `1024 px` | Taille d'affichage du pet en pixels (aussi réglable à la molette). |
| **Opacity (%)** | `6` ~ `100 %` | Transparence individuelle du pet (fonctionne en Scène **et** en Mode Bureau). |
| **Timing offset (ms)** | `-500` ~ `+500 ms` | Décalage temporel audio (une valeur positive retarde la réaction du pet pour compenser une latence d'enceinte Bluetooth ou de sortie audio). |

- **`Recentrer les pets`** : remet tous les pets à leurs positions par défaut (Scène et Mode Bureau).
- **`Reset`** : restaure les valeurs par défaut pour le nombre de pets actuel.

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

### Clavier

| Raccourci | Action |
|---|---|
| `S` | Ouvrir / fermer la page **Réglages** |
| `G` | Ouvrir / fermer la **Galerie visuelle (23 mascottes)** |
| `1` à `6` | Sélectionner rapidement le Pet 1 à 6 |
| `←` / `→` | Changer de mascotte pour le pet sélectionné |
| `R` | Tirer un groupe **Aléatoire** parmi les 23 mascottes |
| `Espace` | Faire sauter tous les pets |
| `P` | Activer / désactiver **Always on Top** (*Épinglé*) |
| `V` | Afficher / masquer l'égaliseur et les particules |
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
D:\MusicPet\
├── main.py                  # Boucle principale, événements Scène / Réglages / Mode Bureau
├── Lancer_MusicPet.bat      # Lanceur Windows par double-clic
├── requirements.txt         # Dépendances Python
├── settings.json            # Configuration sauvegardée automatiquement
├── README.md                # Documentation complète
├── assets/
│   └── sprites/             # 23 spritesheets pixel-art PNG (192x32, 6 frames)
└── src/
    ├── audio_engine.py      # Capture WASAPI Loopback/Entrée, FFT, buffer Timing Offset & DSP par pet
    ├── desktop_pets.py      # Fenêtres Windows indépendantes per-pixel alpha (UpdateLayeredWindow)
    ├── mascots_pack.py      # Générateurs pixel-art des 20 mascottes additionnelles
    ├── pet_animator.py      # Oscillateur à ressort (Spring freq/damping), squash/stretch & particules
    ├── settings.py          # Modèles AppSettings / PetConfig et persistance JSON
    ├── settings_ui.py       # Interface de la page Réglages avec saisie numérique & VU-mètre live
    ├── sprite_generator.py  # Canvas pixel-art + 3 mascottes de base + export PNG
    ├── sprite_loader.py     # Chargement spritesheets, PNG, GIF animés & rognage alpha
    ├── ui.py                # Composants UI (boutons, égaliseur, sélecteur audio, Galerie 23 mascottes)
    └── win_overlay.py       # Helpers Win32 (Always on Top, raccourcis globaux, visibilité fenêtre)
```

---

## Dépannage

- **Les pets ne bougent pas quand je lance une musique :**
  - Vérifie dans la barre **Source** que le bon périphérique `[Audio PC]` correspondant à ta sortie Windows active (ex. Focusrite, Bose, casque) est bien sélectionné.
  - Clique sur **`Démo`** (`D`) pour confirmer que les animations fonctionnent, puis reviens sur ta source audio.
  - Dans **Réglages (`S`)**, vérifie que `Sensitivity` n'est pas trop bas et que `Threshold` est inférieur au niveau affiché sur le VU-mètre de la bande.
- **Je suis bloqué en Click-Through en Mode Bureau :**
  - Appuie sur **`Ctrl + Alt + C`** pour désactiver le Click-Through, ou **`Ctrl + Alt + T`** pour revenir immédiatement en Mode Scène.
- **Un pet est parti hors de l'écran :**
  - Reviens en Mode Scène (`Ctrl + Alt + T`), ouvre **`Réglages`** (`S`) et clique sur **`Recentrer les pets`**.
- **Erreur `Failed to build 'pygame'` sur Python 3.14 / 3.15 :**
  - Le projet utilise **`pygame-ce`** (Pygame Community Edition) qui fournit des wheels précompilés jusqu'à Python 3.15. Fais simplement `git pull` puis `pip install -r requirements.txt` (si l'ancien `pygame` était déjà installé, lance `pip uninstall -y pygame && pip install -r requirements.txt`).
- **Erreur au lancement sur `pyaudiowpatch` :**
  - Réinstalle les dépendances avec `pip install -r requirements.txt` (sur Windows, `pyaudiowpatch` s'installe directement via wheel précompilé).
