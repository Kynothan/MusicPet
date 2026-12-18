# Architecture Technique — MusicPet

## Vue d'ensemble des modules

```text
main.py
 ├── src/settings.py          # Dataclasses AppSettings / PetConfig + persistance settings.json
 ├── src/audio_engine.py      # Capture WASAPI Loopback / Entrée + FFT + buffer Timing Offset + DSP par pet
 ├── src/sprite_generator.py  # PixelCanvas + 3 mascottes de base + export PNG 192x32
 ├── src/i18n.py             # Traductions JSON (assets/i18n/fr.json & en.json) + t()/set_language()
 ├── src/mascots_pack.py      # 28 mascottes pixel-art additionnelles (total : 31, dont Floflo)
 ├── src/sprite_loader.py     # Chargeur PNG / GIF animés / spritesheets horizontaux
 ├── src/pet_animator.py      # Oscillateur harmonique (Spring freq/damping), squash/stretch & particules
 ├── src/ui.py                # Composants Scène, égaliseur 24 bandes, menu audio & Galerie 5x5 (31 mascottes)
 ├── src/settings_ui.py       # Page Réglages (langue FR/EN, presets complets, double-clic & appui maintenu, VU-mètre, aperçu en direct)
 ├── src/win_overlay.py       # Win32 Always-on-Top (WS_EX_TOPMOST) & raccourcis globaux (GetAsyncKeyState)
 └── src/desktop_pets.py      # Fenêtres Windows indépendantes per-pixel alpha (UpdateLayeredWindow)
```

## Pipeline Audio Temps Réel (`src/audio_engine.py`)

1. **Capture non-bloquante** via callback `pyaudiowpatch` (WASAPI Loopback pour l'audio système ou entrée standard) alimentant un ring buffer de `2048` échantillons (`float32` mono mixé).
2. **Fenêtrage Hanning + `rfft`** pour obtenir le spectre en magnitudes normalisé avec auto-gain adaptatif et noise gate.
3. **Historique horodaté (`_history`)** : conserve ~1,5 s de spectres pour appliquer le **`Timing offset (ms)`** de chaque pet.
4. **DSP indépendant par pet** :
   - Extraction des bins FFT `[freq_min, freq_max]` avec compensation perceptuelle en fréquence.
   - Application de `sensitivity` puis `threshold`.
   - Suiveur d'enveloppe exponentiel `attack_ms` / `release_ms`.
   - Détecteur de pic contrôlé par `peak_threshold` et `min_peak_gap_ms`.

## Physique Harmonique (`src/pet_animator.py`)

Le squash/stretch et le balancement utilisent un véritable oscillateur harmonique amorti intégré par sous-pas (`2` à `4` sous-pas par frame pour rester inconditionnellement stable de `30` à `240 fps` jusqu'à `spring_freq = 12 Hz`) :

$$\omega = 2\pi \cdot f_{\text{spring}}, \quad a = \omega^2 (x_{\text{cible}} - x) - c_{\text{damping}} \cdot v$$

Le couplage horizontal suit `scale_x = 1 - squash * (horizontal_link / 100)`.

## Mode Bureau Per-Pixel Alpha (`src/desktop_pets.py`)

Au lieu d'une fenêtre unique avec couleur-clé (`LWA_COLORKEY`) qui génère des contours roses sur les bords anti-aliasés, chaque pet visible possède sa propre fenêtre native Win32 (`WS_POPUP | WS_EX_LAYERED | WS_EX_TOPMOST | WS_EX_TOOLWINDOW`) :

1. Rendu du pet sur une surface Pygame `SRCALPHA` remplie de `(0, 0, 0, 0)`.
2. Conversion vectorisée NumPy `RGBA -> BGRA pré-multiplié`.
3. Copie dans un `DIBSection` 32-bit top-down et présentation directe au compositeur Windows (DWM) via `UpdateLayeredWindow(..., ULW_ALPHA, AC_SRC_ALPHA)`.
4. Les pixels d'alpha `0` sont automatiquement transparents aux clics, chaque pet gère ses propres événements `WM_LBUTTONDOWN` (`Ctrl+Glisser`), `WM_MOUSEWHEEL` (`Ctrl+Molette`), `WM_DROPFILES` et `WM_RBUTTONUP`.
5. Lorsque **Click-Through** (`WS_EX_TRANSPARENT`) est actif, maintenir `Ctrl` (sans `Alt`) suspend temporairement `WS_EX_TRANSPARENT` le temps du geste pour déplacer ou redimensionner à la volée.
