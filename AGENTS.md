# AGENTS.md

Instructions de travail pour les agents IA intervenant sur **MusicPet**.

## 1. Aperçu du projet
- **Nom** : MusicPet (`Kynothan/MusicPet`)
- **But** : Compagnons 2D pixel-art (1 à 6 pets indépendants) réactifs à l'audio temps réel (WASAPI Loopback global ou par fenêtre/application), avec Mode Scène, Mode Bureau transparent (per-pixel alpha Always-on-Top + Click-Through) et Mode OBS.
- **Stack** : Python 3.12, `pygame-ce`, `numpy`, `Pillow`, `pyaudiowpatch`, `comtypes`, `pycaw`, `psutil`, API Win32/COM via `ctypes` & `comtypes`.
- **OS cible** : Windows 10 / 11 (x64), distribué en `.exe` onedir PyInstaller + installeur per-user Inno Setup 6 (`MusicPet-Setup-<version>.exe`).
- **Point d'entrée** : `main.py`

## 2. Structure du dépôt
```text
.
├── main.py                      # Point d'entrée, fast-path IPC mono-instance, boucle principale MusicPetApp
├── CHANGELOG.md                 # Historique des changements (Keep a Changelog) — à mettre à jour à chaque feature
├── pyproject.toml               # Config centralisée Ruff (lint/format), Mypy et Pytest
├── requirements.txt             # Dépendances runtime (garder minimal, markers win32 pour WASAPI/COM)
├── requirements-lock.txt        # Versions exactes verrouillées pour builds .exe et CI reproductibles
├── requirements-dev.txt         # Outils dev/CI (ruff, mypy, pytest, pip-audit, pre-commit)
├── assets/
│   ├── i18n/{fr,en}.json        # Traductions UI (clés strictement identiques FR/EN)
│   ├── sprites/                 # 31 spritesheets mascottes intégrées
│   └── musicpet.ico             # Icône Windows générée par build/make_icon.py
├── src/
│   ├── logging_setup.py         # Logging rotatif (%LOCALAPPDATA%\MusicPet\logs\musicpet.log) + hooks d'exceptions
│   ├── audio_engine.py          # Capture WASAPI Loopback/Entrée + FFT + DSP par pet
│   ├── process_loopback.py      # Capture audio par processus/fenêtre Windows (WASAPI Process Loopback)
│   ├── pet_animator.py          # Physique ressort harmonique, squash/stretch, particules
│   ├── desktop_pets.py          # Fenêtres Bureau Win32 per-pixel alpha (UpdateLayeredWindow)
│   ├── win32_types.py           # Structures ctypes Win32 partagées (WNDCLASSEXW, BITMAPINFO, WNDPROC)
│   ├── win_overlay.py           # Helpers Win32 (Topmost, multi-écran, hotkeys globaux, file dialog)
│   ├── win_ipc.py               # IPC mono-instance WM_COPYDATA + AppUserModelID (stdlib uniquement !)
│   ├── jump_list.py             # Windows Taskbar / Start Jump List (ICustomDestinationList)
│   ├── tray_icon.py             # Icône & menu contextuel zone de notification Windows
│   ├── settings.py              # Dataclasses AppSettings / PetConfig + persistance JSON
│   ├── settings_ui.py           # Page Réglages, VU-mètre, EQ interactif, overlay d'aide
│   ├── stage_view.py            # Layout et rendu de la vue Scène (header, pets, badges, dock)
│   ├── obs_view.py              # Rendu épuré Chroma Key / Mode OBS
│   ├── ui.py                    # Composants UI communs, dropdown Source Audio, Galerie mascottes
│   ├── sprite_loader.py         # Chargement PNG/GIF/WEBP/JPG & spritesheets
│   ├── sprite_generator.py      # Génération pixel-art de base
│   ├── mascots_pack.py          # Définitions des mascottes intégrées
│   ├── i18n.py                  # Chargeur i18n (t(), set_language())
│   ├── paths.py                 # Résolution de chemins compatible dev & PyInstaller frozen
│   ├── updater.py               # Auto-updater GitHub Releases (vérification SHA-256 + Inno Setup)
│   ├── whats_new.py             # Parseur CHANGELOG.md & modale scrollable "What's New" après MAJ
│   └── version.py               # APP_NAME, APP_VERSION, APP_MUTEX_NAME, APP_USER_MODEL_ID
├── build/
│   ├── build.ps1                # Script de build local complet (.venv-build + PyInstaller + Inno Setup)
│   ├── check_changelog.py       # Vérification CI de CHANGELOG.md (structure, diff PR/push, release)
│   ├── musicpet.spec            # Spec PyInstaller onedir (`console=False`, exclut tkinter/etc.)
│   ├── MusicPet.iss             # Script Inno Setup 6 (per-user, AppMutex, AppUserModelID)
│   ├── make_icon.py             # Génère assets/musicpet.ico
│   └── make_version_info.py     # Génère build/version_info.txt
├── tests/                       # Suite pytest headless (DSP, physique, settings, updater, i18n, IPC, logging)
├── docs/                        # Site GitHub Pages + ARCHITECTURE.md + SETTINGS_GUIDE.md + screenshots
└── .github/
    ├── dependabot.yml           # PRs hebdomadaires groupées (pip & github-actions)
    └── workflows/
        ├── ci.yml               # Checks Ubuntu (ruff, mypy, pytest, changelog, pip-audit, PR title) + Windows smoke sur PR
        ├── release.yml          # Validation CHANGELOG + quality gates + lockfile build + Inno Setup + Release (Node 24)
        └── pages.yml            # Déploiement automatique de docs/ sur GitHub Pages à chaque push main
```

## 3. Commandes essentielles
```powershell
# Lancer en développement
python main.py

# Smoke test headless (utilisé aussi par la CI sur MusicPet.exe)
python main.py --smoke-test

# Vérifier la parité des clés i18n FR / EN
python -c "import json; fr=json.load(open('assets/i18n/fr.json', encoding='utf-8')); en=json.load(open('assets/i18n/en.json', encoding='utf-8')); assert set(fr)==set(en); print('i18n OK:', len(fr))"

# Vérifier que CHANGELOG.md est valide et à jour
python build/check_changelog.py --release-version 1.0.14

# Lint, format, types, tests unitaires et audit CVE
ruff check .
ruff format --check .
mypy main.py src build/check_changelog.py tests
python -m pytest --cov=src --cov-report=term-missing
python -m pip_audit -r requirements-lock.txt

# Build local PyInstaller uniquement (sans Inno Setup)
.\build\build.ps1 -SkipInstaller

# Build complet (PyInstaller + Inno Setup 6 + SHA256SUMS.txt)
.\build\build.ps1
```

## 4. Conventions de code
- **Dépendances** : éviter d'ajouter de nouvelles dépendances externes ; privilégier `ctypes` / `comtypes` / stdlib ou les libs déjà dans `requirements.txt`.
- **Fast-path mono-instance** : `src/win_ipc.py` doit rester **100 % stdlib** (aucun import `pygame`, `numpy`, `PIL`, `comtypes`, `pycaw`) car il s'exécute en tête de `main.py` avant les imports lourds pour relayer instantanément les clics Jump List (`--action <...>`) à l'instance active.
- **Chemins frozen-safe** : toujours passer par `src/paths.py` (`get_assets_dir()`, `get_changelog_path()`, `get_settings_path()`, `is_frozen()`). En mode `.exe`, les assets et `CHANGELOG.md` (embarqué par `build/musicpet.spec`) sont en lecture seule dans `sys._MEIPASS` et les données utilisateur vont dans `%APPDATA%\MusicPet` (et logs/caches locaux dans `%LOCALAPPDATA%\MusicPet`).
- **Modale "What's New" (`src/whats_new.py`)** : `CHANGELOG.md` est parsé directement dans l'application pour afficher les nouveautés après chaque mise à jour (`settings.last_seen_version < APP_VERSION`, ignoré lors d'une première installation fraîche) et au clic sur le badge de version dans les Réglages. Toujours rédiger les puces `CHANGELOG.md` de façon claire, lisible et orientée utilisateur, en respectant strictement la syntaxe Keep a Changelog (`## [X.Y.Z] - YYYY-MM-DD`, `### Added|Changed|Fixed|Security & CI/CD|Removed`, `- ...`).
- **i18n obligatoire** : toute nouvelle chaîne visible par l'utilisateur doit passer par `t("cle")` et être ajoutée dans `assets/i18n/fr.json` **et** `assets/i18n/en.json` avec exactement les mêmes clés.
- **Fluidité du rendu** : ne jamais bloquer la boucle Pygame (60–240 fps) avec du réseau, des appels COM lents (`ICustomDestinationList.CommitList`) ou des téléchargements — exécuter ces opérations dans un thread daemon dédié.
- **Compatibilité packaging** : `build/musicpet.spec` exclut `tkinter` ; utiliser les API natives Win32 (ex. `open_image_file_dialog_win32`) et vérifier si un nouveau module dynamique nécessite un ajout dans `hiddenimports`.
- **Ne pas commiter** : `dist/`, `build/work/`, `.venv-build/`, `__pycache__/`, ni de modifications locales personnelles de `settings.json`.

## 5. Pièges connus & contraintes Windows
- **Guards Win32** : entourer tout appel `ctypes.WinDLL` / `comtypes` d'un guard `sys.platform == "win32"`.
- **AppUserModelID** : `set_process_app_user_model_id(APP_USER_MODEL_ID)` doit être appelé **avant** `pygame.display.set_mode()`. La valeur `Kynothan.MusicPet` doit rester synchronisée entre `src/version.py` et `build/MusicPet.iss`.
- **Mode Bureau & Click-Through** : les pets utilisent `UpdateLayeredWindow` (BGRA prémultiplié) ; la fenêtre Scène est cachée (`SW_HIDE`) en Mode Bureau et restaurée avec `SW_RESTORE` si réduite (`IsIconic`).
- **Premier clic sur fenêtre inactive** : conserver `SDL_MOUSE_FOCUS_CLICKTHROUGH=1` avant `import pygame` dans `main.py`.
- **Instance déjà ouverte en local** : l'utilisateur a souvent MusicPet lancé pendant le dev (`MusicPet_SingleInstance_Mutex` déjà pris) — en tenir compte lors des tests locaux.

## 6. Workflow Git, Conventional Commits & Releases
- **Branche de prod** : `main`.
- **Rebase obligatoire avant tout push en prod (`main`)** :
  ```powershell
  git fetch origin --tags
  git rebase origin/main
  ```
  Toujours rebaser proprement sur `origin/main` avant de pousser vers `main` (historique linéaire, pas de merge commit inutile, jamais de force-push sur `main`).
- **Conventional Commits obligatoires** : chaque commit doit respecter le format [Conventional Commits](https://www.conventionalcommits.org/) `<type>(<scope optionnel>): <description impérative courte>` :
  - `feat:` nouvelle fonctionnalité (bump **minor** ou patch selon portée)
  - `fix:` correction de bug (bump **patch**)
  - `docs:` documentation uniquement (`README.md`, `docs/`, `AGENTS.md`, `CHANGELOG.md`)
  - `refactor:` refactorisation sans changement fonctionnel
  - `perf:` amélioration de performances
  - `build:` / `ci:` packaging (`PyInstaller`, `Inno Setup`, `.github/workflows/`)
  - `chore:` maintenance, release (`chore(release): vX.Y.Z`)
  - `test:` ajout/modification de tests
  - Utiliser `!` après le type/scope (ex. `feat!: ...`) et un footer `BREAKING CHANGE:` en cas de changement cassant.
- **Mise à jour obligatoire de `CHANGELOG.md` (alimente aussi la modale "What's New")** :
  - À **chaque nouvelle feature** (ou correction/changement notable), ajouter une entrée concise et compréhensible pour l'utilisateur dans `CHANGELOG.md` sous `## [Unreleased]` (`Added`, `Changed`, `Fixed`, `Security & CI/CD`, `Removed`).
  - Lors d'une release, déplacer le contenu de `## [Unreleased]` sous une nouvelle section `## [X.Y.Z] - YYYY-MM-DD` et mettre à jour les liens de comparaison en bas du fichier — cette section est directement affichée dans la modale **What's New** lors de la mise à jour vers `vX.Y.Z`.
  - Conserver `CHANGELOG.md` dans `datas` de `build/musicpet.spec` pour qu'il soit disponible hors ligne dans `MusicPet.exe`.
- **Site web** : tout push sur `main` redéploie automatiquement `docs/` via `.github/workflows/pages.yml`.
- **Procédure de release** :
  1. Faire `git fetch origin --tags` et `git rebase origin/main`.
  2. Vérifier le dernier tag distant (`git tag --sort=-v:refname`), incrémenter `APP_VERSION` dans `src/version.py` et finaliser la section `## [X.Y.Z] - YYYY-MM-DD` dans `CHANGELOG.md`.
  3. Lancer `python main.py --smoke-test` et le check de parité i18n.
  4. Commiter sur `main` en Conventional Commit (ex. `feat(jumplist): ...` ou `chore(release): vX.Y.Z`), créer un tag annoté `vX.Y.Z` (doit correspondre **exactement** à `APP_VERSION`), puis pousser :
     ```powershell
     git tag -a vX.Y.Z -m "Release vX.Y.Z"
     git push origin main vX.Y.Z
     ```
  5. Vérifier le workflow GitHub Actions `.github/workflows/release.yml` (`gh run list --workflow=release.yml` / `gh run watch <id>`), qui compile `MusicPet.exe`, passe le smoke-test, génère `MusicPet-Setup-X.Y.Z.exe` + `SHA256SUMS.txt` et publie la GitHub Release.

## 7. Checklist avant de conclure une tâche
- [ ] `ruff check .`, `ruff format --check .` et `mypy main.py src build/check_changelog.py tests` passent sans erreur
- [ ] `python -m pytest` et `python main.py --smoke-test` passent (code de sortie 0)
- [ ] Parité FR/EN vérifiée dans `assets/i18n/fr.json` et `assets/i18n/en.json`
- [ ] `CHANGELOG.md` mis à jour sous `## [Unreleased]` (ou section de version si release) pour toute feature / fix notable
- [ ] Nouvelle fonctionnalité / raccourci documenté si pertinent (`README.md`, `docs/`)
- [ ] Messages de commit conformes à **Conventional Commits** et branche rebasée sur `origin/main` avant push
- [ ] `git status` et `git diff` propres (aucun fichier temporaire, log ou artefact de build inclus)
