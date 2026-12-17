# Guide complet des Réglages — MusicPet

Ce guide détaille chaque paramètre disponible dans la page **Réglages** (`S`) afin de régler finement le comportement de tes 1 à 6 mascottes selon ton style de musique (EDM, Lo-Fi, Rock, Rap, Synthwave...).

## Réglages globaux

- **Nombre de pets (`1` à `6`)** : ajoute ou retire des compagnons. MusicPet crée automatiquement des bandes de fréquences équilibrées :
  - `1 pet` : Full (`20 – 16 000 Hz`)
  - `2 pets` : Basses (`20 – 220 Hz`) + Mids/Aigus (`220 – 14 000 Hz`)
  - `3 pets` : Basses (`20 – 165 Hz`) + Mids (`165 – 2 000 Hz`) + Aigus (`2 000 – 14 000 Hz`)
  - `4 à 6 pets` : découpage fin jusqu'à Sub / Kick / Low-Mid / Vocals / Presence / Air.
- **Frame rate** : `30`, `60`, `90`, `120`, `144` ou `240 fps`. L'intégrateur physique à sous-pas garantit la même sensation de ressort quel que soit le framerate.
- **Click-Through** : active `WS_EX_TRANSPARENT` en Mode Bureau pour que tes clics traversent vers tes applis/jeux. Maintenir **`Ctrl`** suspend temporairement le Click-Through pour déplacer (`Ctrl + Clic`) ou redimensionner (`Ctrl + Molette`).
- **Always on Top** : maintient la fenêtre principale au-dessus des autres fenêtres (`WS_EX_TOPMOST`).

---

## Détail des 15 paramètres par pet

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
