# Changelog

Toutes les modifications notables de **MusicPet** sont documentées dans ce fichier.

Le format suit [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le projet respecte [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.18] - 2026-12-21

### Added
- **Réglages → deux nouveaux interrupteurs globaux (pour tous les pets)** : **Marche avant dodo** (`ON`/`OFF`) pour autoriser ou couper la petite marche de gauche à droite avant l'endormissement, et **Onde de choc** (`ON`/`OFF`) pour afficher ou masquer l'onde de choc (anneau au sol) sous les pets en Mode Bureau quand un pic sonore est détecté. Les deux choix sont sauvegardés dans `settings.json`.

### Fixed
- Les barres de défilement des fenêtres **Nouveautés** (clic sur la version dans les Réglages), **Mascottes** (Galerie) et **Source Audio** sont désormais cliquables et déplaçables : un clic sur la piste saute directement à la position visée, le curseur peut être glissé pour faire défiler la liste (en plus de la molette et des flèches du clavier).
- **Mode Bureau** : les thèmes n'affichent plus aucun décor sous ni derrière les pets — plus d'égaliseur « waveform » Cyberpunk Néon, plus de « zone de présence » (ellipse, barre néon, rayures Synthwave, socle Windows 95, ligne minimaliste) ni d'aura colorée. La mascotte flotte désormais seule sur le bureau ; les particules signatures (notes, étoiles, pétales, flocons, « zzz ») restent affichées, et les ondes de beat ne s'y dessinent que si **Effets** (`V`) et le nouvel interrupteur **Onde de choc** sont activés.

## [1.0.17] - 2026-12-21

### Changed
- Le sélecteur de thèmes dans les Réglages est désormais une **liste déroulante (dropdown)** compacte avec pastilles bicolores, coche sur le thème actif, navigation clavier (`↑`/`↓`/`Échap`) et molette.
- Harmonisation complète des couleurs d'accentuation et des boutons actifs pour **Dark Minimaliste** (palette 100 % monochrome sur onglets, sliders, EQ et toggles) et **Windows 95** (bordures 3D biseautées sur inputs, boutons `-`/`+`, EQ CRT, aperçu en direct, sliders carrés, contraste blanc sur fond sarcelle et couleurs VGA classiques).

## [1.0.16] - 2026-12-20

### Added
- **8 thèmes graphiques** (`src/themes.py`) personnalisant toute l'interface (Scène avec décors dynamiques, Réglages, EQ, Galerie, Source Audio, Nouveautés, Aide) ainsi que les **effets visuels du Mode Bureau transparent** (auras réactives, ornements de sol thématiques, anneaux de beat et particules signatures : pétales Sakura, flocons Nord, feuilles Matcha, néons Cyberpunk, barres rétro Synthwave, ligne minimaliste Dark Minimaliste, socle 3D Windows 95 à LEDs) : **Midnight Lo-Fi**, **Cyberpunk Néon**, **Sakura Pastel**, **Sunset Synthwave**, **Forêt Matcha**, **Clair / Nord**, **Dark Minimaliste** et **Windows 95** (avec bordures 3D biseautées authentiques).
- Sélecteur de thème avec pastilles bicolores dans les Réglages, sous-menu **Thème graphique** dans l'icône de la barre des tâches (changement en direct même en Mode Bureau), raccourci clavier `M` et persistance dans `settings.json`.

## [1.0.15] - 2026-12-20

### Added
- **Modale "Nouveautés / What's New"** (`src/whats_new.py`) affichant automatiquement le `CHANGELOG.md` (scrollable, multi-versions manquées, traductions FR/EN) après chaque mise à jour de MusicPet, et ré-ouvrable à tout moment en cliquant sur le badge de version dans les Réglages.
- Packaging de `CHANGELOG.md` dans `build/musicpet.spec` + `get_changelog_path()` (`src/paths.py`) et persistance `last_seen_version` dans `settings.json`.

## [1.0.14] - 2026-12-20

### Added
- Fichier `AGENTS.md` (conventions projet, Conventional Commits, rebase obligatoire avant push sur `main`, règles de release) et `CHANGELOG.md`.
- Check CI automatique (`build/check_changelog.py`, `.github/workflows/ci.yml` et `.github/workflows/release.yml`) vérifiant que `CHANGELOG.md` est bien mis à jour sur chaque feature/fix et finalisé pour chaque release.
- Socle qualité & outillage dev (`pyproject.toml` avec Ruff + Mypy + Pytest, `.gitattributes`, `.pre-commit-config.yaml`, `requirements-dev.txt`), déduplication des helpers mutex dans `src/win_overlay.py`, et mise au vert complète `ruff check` / `ruff format` / `mypy` sur les 21 modules Python.
- Logging rotatif structuré (`src/logging_setup.py`, `%LOCALAPPDATA%\MusicPet\logs\musicpet.log`, support `--debug` / `MUSICPET_DEBUG=1`, hooks `sys.excepthook` / `threading.excepthook`) remplaçant les `except Exception: pass` silencieux dans les modules cœur.
- Suite de tests unitaires headless `pytest` (`tests/`, 49 tests couvrant `version`, `settings`, `i18n` clés+placeholders, `updater` SHA-256, `win_ipc` stdlib-only, `pet_animator` 30–240 fps, `audio_engine` DSP/FFT, `logging_setup` et `check_changelog`).
- Verrouillage reproductible des dépendances (`requirements-lock.txt` + markers `sys_platform == "win32"` dans `requirements.txt`) et configuration `.github/dependabot.yml` (mises à jour hebdomadaires groupées `pip` & `github-actions`).

### Security & CI/CD
- **Durcissement `AutoUpdater` (`src/updater.py`)** : vérification SHA-256 obligatoire en mode fail-closed (rejet si `SHA256SUMS.txt` ou l'entrée est absente) + allowlist stricte des domaines HTTPS GitHub (`github.com`, `api.github.com`, `objects.githubusercontent.com`, `release-assets.githubusercontent.com`), y compris après redirection.
- **Industrialisation CI/CD (`.github/workflows/ci.yml`, `release.yml`, `build/build.ps1`)** : migration sur actions Node 24 (`checkout@v7`, `setup-python@v7`, `upload-artifact@v7`, `action-gh-release@v3`), pipeline hybride Ubuntu (Ruff, Mypy `platform=win32`, Pytest + coverage, Changelog, Conventional Commits PR, `pip-audit`) + job `windows-smoke` sur PR vers `main`, et quality gates complets avant chaque build PyInstaller / release.

### Changed
- **Refactoring architectural (Phase 4)** :
  - Factorisation des structures Win32 communes (`WNDCLASSEXW`, `BITMAPINFO`, `BITMAPINFOHEADER`, `WNDPROC`) dans `src/win32_types.py` (réutilisé par `tray_icon.py` et `desktop_pets.py`, `win_ipc.py` reste 100 % stdlib).
  - Découpage de `PetAnimator.update()` (411 → ~80 lignes) en sous-méthodes dédiées (`_step_peak_choreography`, `_step_idle_behavior`, `_step_spring_physics`, `_step_pose_state`, `_step_effects`).
  - Découpage de `SettingsPage.draw()` (447 → ~75 lignes) et `handle_event()` (279 → ~60 lignes) en sections cohésives (`_draw_header`, `_draw_global_card`, `_draw_pet_tabs`, `_draw_pet_quick_rows`, `_draw_fields_grid`, `_handle_key_down`, `_handle_left_click`).
  - Extraction des vues `src/stage_view.py` et `src/obs_view.py` et découpage de `_handle_events()` dans `main.py` (-327 lignes dans `main.py`), accompagnés de tests headless (`tests/test_views.py`).

### Fixed
- Protection des déclarations `ctypes.WINFUNCTYPE` hors Windows (`win_ipc.py`, `tray_icon.py`, `desktop_pets.py`, `win_overlay.py`) pour permettre les imports et tests headless sur Linux CI.

## [1.0.13] - 2026-12-20

### Added
- **Windows Jump List** (`ICustomDestinationList`) au clic droit sur la tuile MusicPet (barre des tâches & menu Démarrer) avec icônes dédiées : Afficher la Scène, Réglages, Mode Bureau, Click-Through, Mode OBS, Mode Démo, Recentrer les pets, Mises à jour et Quitter.
- IPC mono-instance rapide (`WM_COPYDATA`, 100 % stdlib dans `src/win_ipc.py`) pour relayer instantanément les actions Jump List vers l'instance active ou démarrer directement dans le mode demandé.
- `AppUserModelID` explicite (`Kynothan.MusicPet`) sur le processus, la fenêtre et les raccourcis Inno Setup.
- Ajout de **Réglages** et **Mode OBS** dans le menu de la zone de notification (`tray_icon.py`).

## [1.0.12] - 2026-12-20

### Fixed
- Les nouveaux pets ajoutés en mode Source/Pet se branchent automatiquement sur la sortie audio par défaut.

## [1.0.11] - 2026-12-20

### Fixed
- Ciblage des sources audio par pet et corrections d'animation de sommeil.

## [1.0.10] - 2026-12-20

### Added
- Overlay d'aide `?` dans les Réglages listant tous les raccourcis clavier, globaux, souris et astuces.
- Sélecteur `Source : ...` par pet (raccourci `A`) directement accessible depuis la page Réglages.

### Fixed
- `Reset pet` et `Reset all` réinitialisent également la source audio vers la source globale.
- L'aperçu en direct des Réglages respecte le toggle Effets (en conservant les « zzz » du sommeil).
- Le premier clic sur la fenêtre inactive n'est plus ignoré (`SDL_MOUSE_FOCUS_CLICKTHROUGH`).

## [1.0.9] - 2026-12-20

### Added
- Raccourcis de la Scène utilisables directement dans la page Réglages (`1-6`, flèches, `F`, `O`, `P`, `C`, `T`, `D`, `V`, `Espace`, `G`).
- Toggle **Effets** (`V`) dans la carte globale des Réglages.

## [1.0.8] - 2026-12-20

### Added
- Bouton de fermeture `×` sur la Galerie et bascule `G` fonctionnelle depuis la Scène, les Réglages et la Galerie.

## [1.0.7] - 2026-12-20

### Added
- Bouton `♥ Soutenir` (Ko-fi) dans la page Réglages.

## [1.0.6] - 2026-12-20

### Fixed
- Restauration fiable (`SW_RESTORE`) de la fenêtre Scène depuis le Mode Bureau via `Ctrl+Alt+T`.

## [1.0.5] - 2026-12-19

### Added
- Animation de petite marche gauche/droite au repos avant que le pet ne s'endorme.

## [1.0.4] - 2026-12-19

### Fixed
- Sauvegarde complète des presets de pets, écriture atomique de `settings.json` et mise à l'échelle des particules notes/`zZz`.

## [1.0.3] - 2026-12-19

### Added
- Égaliseur interactif 72 bandes dans les Réglages, sliders de paramètres, vitesse de danse, toggle Salto 360° et bornage multi-écran.

## [1.0.2] - 2026-12-19

### Added
- Chorégraphies multi-mouvements, saltos 360°, mode Fever et nouvelles particules.

## [1.0.1] - 2026-12-19

### Changed
- Physique de danse plus réactive, latence audio réduite et groove synchronisé au BPM.

## [1.0.0] - 2026-12-19

### Added
- Packaging Windows `.exe` (PyInstaller), installeur per-user Inno Setup 6, auto-updater GitHub Releases (SHA-256) et site GitHub Pages.

[Unreleased]: https://github.com/Kynothan/MusicPet/compare/v1.0.18...HEAD
[1.0.18]: https://github.com/Kynothan/MusicPet/compare/v1.0.17...v1.0.18
[1.0.17]: https://github.com/Kynothan/MusicPet/compare/v1.0.16...v1.0.17
[1.0.16]: https://github.com/Kynothan/MusicPet/compare/v1.0.15...v1.0.16
[1.0.15]: https://github.com/Kynothan/MusicPet/compare/v1.0.14...v1.0.15
[1.0.14]: https://github.com/Kynothan/MusicPet/compare/v1.0.13...v1.0.14
[1.0.13]: https://github.com/Kynothan/MusicPet/compare/v1.0.12...v1.0.13
[1.0.12]: https://github.com/Kynothan/MusicPet/compare/v1.0.11...v1.0.12
[1.0.11]: https://github.com/Kynothan/MusicPet/compare/v1.0.10...v1.0.11
[1.0.10]: https://github.com/Kynothan/MusicPet/compare/v1.0.9...v1.0.10
[1.0.9]: https://github.com/Kynothan/MusicPet/compare/v1.0.8...v1.0.9
[1.0.8]: https://github.com/Kynothan/MusicPet/compare/v1.0.7...v1.0.8
[1.0.7]: https://github.com/Kynothan/MusicPet/compare/v1.0.6...v1.0.7
[1.0.6]: https://github.com/Kynothan/MusicPet/compare/v1.0.5...v1.0.6
[1.0.5]: https://github.com/Kynothan/MusicPet/compare/v1.0.4...v1.0.5
[1.0.4]: https://github.com/Kynothan/MusicPet/compare/v1.0.3...v1.0.4
[1.0.3]: https://github.com/Kynothan/MusicPet/compare/v1.0.2...v1.0.3
[1.0.2]: https://github.com/Kynothan/MusicPet/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/Kynothan/MusicPet/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/Kynothan/MusicPet/releases/tag/v1.0.0
