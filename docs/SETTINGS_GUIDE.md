# Guide complet des Réglages — MusicPet

Ce guide détaille chaque paramètre disponible dans la page **Réglages** (`S`) afin de régler finement le comportement de tes 1 à 6 mascottes selon ton style de musique (EDM, Lo-Fi, Rock, Rap, Synthwave...).

> **Astuce :** les raccourcis clavier de la Scène (`1`–`6`, `←`/`→`, `F`, `V`, `P`, `C`, `D`, `T`, `O`, `Espace`, `G`) restent actifs sur la page Réglages (sauf `R`, réservé à la Scène) ; ils sont ignorés pendant la saisie d'un champ numérique.

## Réglages globaux

- **Bouton `?` (en-tête)** : ouvre l'**aide** — raccourcis clavier (Scène & Réglages), raccourcis globaux (`Ctrl+Alt+C` / `Ctrl+Alt+T`), souris & fichiers, astuces. Fermeture par `×`, `Échap` ou clic à l'extérieur.
- **Langue (`FR` / `EN`)** : sélecteur dans l'en-tête (à gauche de « Retour Scène »). Bascule instantanément toute l'interface entre français et anglais ; le choix est mémorisé dans `settings.json`. Tous les textes proviennent de `assets/i18n/fr.json` et `assets/i18n/en.json`.
- **Reset all** (à droite du Frame rate) : restaure les valeurs par défaut pour le nombre de pets actuel (les sprites choisis sont conservés) — chaque pet revient sur la source audio globale (les flux Source / Pet sont resynchronisés).
- **Nombre de pets (`1` à `6`)** : ajoute ou retire des compagnons. MusicPet crée automatiquement des bandes de fréquences équilibrées :
  - `1 pet` : Full (`20 – 16 000 Hz`)
  - `2 pets` : Basses (`20 – 220 Hz`) + Mids/Aigus (`220 – 14 000 Hz`)
  - `3 pets` : Basses (`20 – 165 Hz`) + Mids (`165 – 2 000 Hz`) + Aigus (`2 000 – 14 000 Hz`)
  - `4 à 6 pets` : découpage fin jusqu'à Sub / Kick / Low-Mid / Vocals / Presence / Air.
- **Frame rate** : `30`, `60`, `90`, `120`, `144` ou `240 fps`. L'intégrateur physique à sous-pas garantit la même sensation de ressort quel que soit le framerate.
- **Click-Through** : active `WS_EX_TRANSPARENT` en Mode Bureau pour que tes clics traversent vers tes applis/jeux. Maintenir **`Ctrl`** suspend temporairement le Click-Through pour déplacer (`Ctrl + Clic`) ou redimensionner (`Ctrl + Molette`).
- **Always on Top** : maintient la fenêtre principale au-dessus des autres fenêtres (`WS_EX_TOPMOST`).
- **Bureau OBS** : rend les fenêtres de pets visibles dans la Capture de fenêtre d'OBS.
- **Auto Bureau** : lance directement MusicPet en Mode Bureau transparent au prochain démarrage.
- **Effets (`ON`/`OFF`, touche `V`)** : active ou désactive les effets visuels — égaliseur de la Scène, ondes au sol et particules autour des pets (notes, cœurs, étoiles, confettis). Les **« zzz » du dodo** restent affichés même effets coupés.
- **Marche avant dodo (`ON`/`OFF`)** : autorise **tous les pets** à faire leur petite marche de gauche à droite avant de s'endormir quand leur bande est silencieuse (`OFF` : ils restent sur place avant le dodo).
- **Onde de choc (`ON`/`OFF`)** : affiche ou masque l'onde de choc (anneau au sol) sous chaque pet en **Mode Bureau** lorsqu'un son déclenche un pic (`OFF` : aucun anneau sur le bureau ; la Scène reste inchangée).
- **Thème** : sélecteur des **8 thèmes graphiques** (Midnight Lo-Fi, Cyberpunk Néon, Sakura Pastel, Sunset Synthwave, Forêt Matcha, Clair / Nord, Dark Minimaliste, Windows 95) — habille la Scène, les Réglages, les modales et les particules signatures. Touche `M` pour passer au suivant.
- **Numéro de version** (en-tête) : un clic rouvre la modale **Nouveautés** (changelog de la version en cours).
- **MAJ** : vérifie et installe les mises à jour depuis GitHub Releases.
- **♥ Soutenir** (bouton corail dans l'en-tête, à côté du numéro de version) : ouvre [ko-fi.com/kynothan](https://ko-fi.com/kynothan) dans le navigateur — MusicPet est 100 % gratuit, un café encourage l'équipe.

## Manipuler les valeurs

- **Clic simple** dans un champ : saisie clavier (`Entrée` valide, `Tab` champ suivant).
- **Double-clic** dans un champ : sélectionne toute la valeur pour la remplacer directement dès la première touche tapée.
- **Boutons `-` / `+`** : un clic ajuste d'un pas ; **appui maintenu** = variation continue (délai d'environ 0,4 s puis répétition rapide).
- **Molette** sur une ligne : ajuste la valeur.
- **Presets `Basses` / `Mids` / `Aigus` / `Full` / `Voix`** : appliquent un jeu complet de valeurs audio & physique au pet en cours (fréquences, enveloppe, peak, squash, horizontal link, spring frequence/damping, timing offset) ; la taille d'image, l'opacité et la position sont conservées. Le preset **Voix** cible le micro / VTubing (`85–4000 Hz`).
- **Boutons `Miroir` / `Salto` / `Reset pet`** : retournent horizontalement le sprite (`F`), activent ou désactivent les saltos 360° sur les gros drops et au clic, ou restaurent les réglages audio & physique de ce pet et remettent sa source audio sur la source globale (sprite et position conservés).
- **Bouton `Source : …`** (raccourci `A`) : ouvre le sélecteur **Source Audio** (onglet *Mode Global* ou *Mode Source / Pet* — fenêtre d'appli, périphérique/micro ou démo pour ce pet), avec une croix **×** en haut à droite pour le fermer. En *Mode Source / Pet*, un pet ajouté (nombre de pets 1 → 6) arrive directement en ciblé sur la sortie audio par défaut (`[Audio PC] ...`) ; le sélecteur ne liste que des sources ciblées ; le retour en onglet *Mode Global* remet **tous** les pets sur la source globale, et dès qu'un pet reçoit une source ciblée, les pets encore sur la source globale basculent eux aussi en ciblé (épinglés sur la source globale courante, `[Audio PC] ...`) ; choisir le périphérique qui est la source globale reste un choix de périphérique. En **Mode Global**, ouvrir ce sélecteur depuis la carte d'un pet (bouton `Source : …` ou `A`) cible ce pet : l'app passe en Mode Source / Pet, seul ce pet prend la nouvelle source et les autres gardent l'ancienne source globale en ciblé (`[Audio PC] ...`) — la source globale ne change pas. Un clic sur une source l'applique et referme le sélecteur (comme dans la Galerie).
- **Aperçu en direct** : panneau en bas de la carte montrant le pet sélectionné réagir à la musique avec un badge d'état (*Repos*, *Clignement*, *Endormi*, *Danse*, *Hype !*).

---

## Détail des 16 paramètres par pet

### 1. Audio & Enveloppe

| Paramètre | Plage | Conseil de réglage |
|---|---|---|
| **Freq min / Freq max** | `20` ~ `20 000 Hz` | Isole un instrument : Kick `35–120 Hz`, Basse `60–200 Hz`, Voix/Snare `250–2500 Hz`, Hi-Hats `4000–14000 Hz`. |
| **Sensitivity** | `0.1` ~ `10×` | Augmente si tu écoutes à volume faible ; diminue (`0.3`–`0.7`) sur de l'EDM très compressé. |
| **Threshold** | `0` ~ `0.95` | Élimine le bruit de fond ou les instruments faibles (ligne verticale **or** sur le VU-mètre live). |
| **Attack (ms)** | `1` ~ `2000 ms` | `10–40 ms` pour des kicks/percussions nerveux ; `80–150 ms` pour un balancement lo-fi doux. |
| **Release (ms)** | `1` ~ `5000 ms` | `90–160 ms` pour retomber vite entre les beats ; `250–500 ms` pour un effet fluide. |
| **Peak threshold** | `0` ~ `1` | Seuil de déclenchement des sauts & particules (ligne verticale **cyan** sur le VU-mètre live). Plus bas = plus de sauts. |
| **Min. peak gap (ms)** | `20` ~ `2000 ms` | Empêche un double saut sur le même beat (`180–250 ms` pour des kicks, `65–120 ms` pour des hi-hats rapides). |
| **Timing offset (ms)** | `-500` ~ `+500 ms` | Si tu utilises une enceinte Bluetooth (ex. Bose) avec ~120 ms de latence audio, mets `120` pour retarder l'animation et la synchroniser parfaitement au son perçu ! |

### 2. Physique & Visuel

| Paramètre | Plage | Conseil de réglage |
|---|---|---|
| **Squash amount (%)** | `0` ~ `60 %` | `40–60 %` pour un effet cartoon très rebondissant (idéal pour les slimes/basses) ; `15–25 %` pour un mouvement subtil. |
| **Horizontal link (%)** | `0` ~ `150 %` | `75–100 %` conserve le volume naturel quand le sprite s'écrase ; `120–150 %` exagère l'effet gélatineux. |
| **Spring frequency (Hz)** | `1` ~ `12 Hz` | `2.5–3.5 Hz` = lourd et souple (basses) ; `5–8 Hz` = vif et dynamique (aigus). |
| **Spring damping** | `1` ~ `40` | `6–10` = rebonds multiples très élastiques ; `12–18` = équilibré ; `25+` = net sans oscillation. |
| **Dance speed** | `0.3` ~ `1.5×` | Vitesse et énergie globale de la danse de ce pet : `0.5×` = chill, `1.0×` = équilibré, `1.5×` = nerveux. |
| **Image size (px)** | `64` ~ `1024 px` | Taille exacte du sprite (modifiable à la volée avec `Ctrl + Molette` en Mode Bureau). |
| **Opacity (%)** | `6` ~ `100 %` | Parfait pour rendre un pet discret (ex. `65 %`) par-dessus un jeu ou un éditeur de code. |

---

## Exemples de profils rapides

### Profil « Basses Punchy (EDM / Rap) »
- `Freq`: `20 – 150 Hz` | `Sensitivity`: `0.8` | `Threshold`: `0.10`
- `Attack`: `25 ms` | `Release`: `135 ms`
- `Squash amount`: `55 %` | `Horizontal link`: `80 %`
- `Spring frequency`: `3.5 Hz` | `Spring damping`: `11`
- `Peak threshold`: `0.15` | `Min. peak gap`: `190 ms`

### Profil « Lo-Fi Chill (Mids) »
- `Freq`: `165 – 2000 Hz` | `Sensitivity`: `1.1` | `Threshold`: `0.08`
- `Attack`: `90 ms` | `Release`: `240 ms`
- `Squash amount`: `25 %` | `Horizontal link`: `70 %`
- `Spring frequency`: `2.8 Hz` | `Spring damping`: `14`
- `Peak threshold`: `0.20` | `Min. peak gap`: `260 ms`

### Profil « Hi-Hats Nerveux (Aigus) »
- `Freq`: `2500 – 14000 Hz` | `Sensitivity`: `1.2` | `Threshold`: `0.08`
- `Attack`: `18 ms` | `Release`: `85 ms`
- `Squash amount`: `28 %` | `Horizontal link`: `65 %`
- `Spring frequency`: `5.5 Hz` | `Spring damping`: `14`
- `Peak threshold`: `0.14` | `Min. peak gap`: `75 ms`

### Profil « Voix / VTubing (Micro ou voix d'un ami) »
- **Source** : `[Entrée]` (ton micro) en Mode Global, ou en Mode Source / Pet : `[Entrée]` pour toi et `[Fenêtre • Audio] Discord / Teams / Chrome` pour la voix d'un ami.
- `Freq`: `80 – 12 000 Hz` (ou `200 – 4 000 Hz` pour cibler la parole) | `Sensitivity`: `1.0 – 1.5` | `Threshold`: `0.10 – 0.18` (coupe souffle et bruit de fond)
- `Attack`: `15 – 40 ms` | `Release`: `120 – 220 ms`
- `Squash amount`: `35 – 45 %` | `Horizontal link`: `75 %`
- `Spring frequency`: `4 – 5 Hz` | `Spring damping`: `12`
- `Peak threshold`: `0.15` | `Min. peak gap`: `120 ms`
