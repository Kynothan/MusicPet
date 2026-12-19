// MusicPet website translations — one dictionary per language (fr / en)
const I18N = {
  fr: {
    strings: {
      "meta.title": "MusicPet — Compagnons 2D Réactifs à la Musique sur Windows",
      "meta.desc": "Application Windows Python qui capture l'audio de ton PC (WASAPI Loopback ou micro) et fait danser de 1 à 6 mascottes 2D en temps réel par-dessus tes fenêtres.",
      "nav.features": "Fonctionnalités",
      "nav.mascots": "31 Mascottes",
      "nav.screens": "Aperçu",
      "nav.settings": "Réglages",
      "nav.controls": "Raccourcis",
      "nav.install": "Installer",
      "hero.pill3": "31 Mascottes Pixel-Art",
      "hero.pill4": "FR / EN",
      "hero.pill5": "Voix / VTubing",
      "hero.pill6": "Compatible OBS",
      "hero.h1": `Tes compagnons 2D qui <span class="gradient-text">dansent au rythme</span> de ton PC.`,
      "hero.lead": `MusicPet écoute directement le son de ton PC (Spotify, YouTube, jeux, carte son, micro) sans câble virtuel,
            et anime jusqu'à <strong>6 mascottes 2D indépendantes</strong> par bande de fréquences, en mode
            <strong>Always on Top</strong>, transparent <strong>sans contour rose</strong> et <strong>Click-Through</strong>.`,
      "hero.download": "Télécharger (.exe)",
      "hero.github": "Voir sur GitHub",
      "hero.zip": "Télécharger ZIP",
      "hero.dlSub": "Windows 10/11 • Mises à jour auto",
      "hero.dlSubWithSize": "Windows 10/11 • {size} • Mises à jour auto",
      "hero.dlCount": "{count} téléchargements",
      "hero.dlCountOne": "{count} téléchargement",
      "hero.dlPending": "GitHub Releases",
      "hero.note": "Clique sur une mascotte ci-contre ou dans la galerie pour la voir danser !",
      "beat.pause": "Pause Beat (124 BPM)",
      "beat.play": "Lancer Beat (124 BPM)",
      "stage.title": "Aperçu live — Trio Basses / Mids / Aigus",
      "stage.bass": "Basses (20–165 Hz)",
      "stage.mid": "Mids (165–2000 Hz)",
      "stage.high": "Aigus (2000–14k Hz)",
      "features.title": "Pensé pour accompagner ta musique au quotidien",
      "features.sub": "Léger, fluide jusqu'à 240 FPS, bilingue FR / EN, réactif à la musique comme à la voix (mode VTubing) et entièrement personnalisable par bande de fréquences.",
      "features.f1t": "Capture Audio PC Native",
      "features.f1p": `Utilise <strong>WASAPI Loopback</strong> sur Windows : capte directement tes haut-parleurs, casque,
              interface audio (Focusrite...) ou enceinte Bluetooth — ainsi que tes micros/entrées ligne.`,
      "features.f2t": "1 à 6 Pets & Fréquences Libres",
      "features.f2p": `Définis librement <code>Freq min</code> et <code>Freq max</code> (20 à 20 000 Hz) pour chaque pet :
              un sur les kicks, un sur les voix/mids, un sur les hi-hats... chacun réagit sur sa propre bande.`,
      "features.f3t": "Mode Bureau Alpha par Pixel",
      "features.f3p": `Chaque pet a sa <strong>propre fenêtre transparente indépendante</strong> via <code>UpdateLayeredWindow</code>
              (BGRA pré-multiplié) : zéro contour rose, placement libre multi-écrans et opacité individuelle.`,
      "features.f4t": "Click-Through & Ctrl à la volée",
      "features.f4p": `Tes clics traversent les pets vers tes applis et jeux (<code>Ctrl+Alt+C</code>). Maintiens simplement
              <strong>Ctrl</strong> pour déplacer (<code>Ctrl+Clic</code>) ou redimensionner (<code>Ctrl+Molette</code>) sans même désactiver le Click-Through !`,
      "features.f5t": "Physique à Ressorts, DSP Pro & Aperçu Live",
      "features.f5p": `Réglage complet par pet (Sensitivity, Threshold, Attack/Release, Squash %, Spring, Peak, Timing offset…).
              Un <strong>aperçu en direct</strong> montre le pet en cours de configuration réagir à la musique, et chaque preset
              (Basses, Mids, Aigus, Full) applique toutes les valeurs du pet en un clic.`,
      "features.f6t": "Sprites Perso PNG & GIF Animés",
      "features.f6p": `Glisse-dépose n'importe quel <code>.png</code>, <code>.gif</code> animé, <code>.webp</code> ou spritesheet
              directement sur un pet (en Scène ou en Mode Bureau) pour l'animer au rythme de ta musique.`,
      "features.f7t": "Mode Voix & VTubing (Micro / Amis)",
      "features.f7p": `Branche ton micro en source (<code>[Entrée]</code>) pour un compagnon qui réagit quand tu parles, ou capture
              la fenêtre d'un appel (<strong>Discord</strong>, <strong>Teams</strong>, <strong>Chrome</strong>...) via <code>[Fenêtre • Audio]</code>
              pour qu'il s'anime avec la voix de tes amis — comme un avatar VTuber, sans câble virtuel.`,
      "features.f8t": "Interface Bilingue FR / EN",
      "features.f8p": `Toute l'application (Scène, Réglages, Galerie, notifications) bascule instantanément entre français et anglais
              via le sélecteur <strong>FR / EN</strong> : aucun texte n'est codé en dur, chaque langue a son fichier de textes.`,
      "features.f9t": "Conçu pour OBS Studio",
      "features.f9p": `Chaque pet est une <strong>fenêtre transparente indépendante</strong> (vrai alpha par pixel) à capturer directement en
              <strong>Capture de fenêtre</strong> OBS — la méthode recommandée, sans Clé chromatique — avec en option un
              <strong>Mode OBS</strong> dédié sur fond vert/bleu/magenta à incruster en Chroma Key.`,
      "mascots.title": "Les 31 Mascottes Pixel-Art Intégrées",
      "mascots.sub": `Chaque mascotte possède 6 frames animées (<code>idle</code>, <code>blink</code>, <code>sleep</code>,
            <code>groove_left</code>, <code>groove_right</code>, <code>hype</code>).
            <strong>Survole</strong> pour la faire danser, <strong>clique</strong> pour la placer sur la scène ci-dessus !`,
      "mascots.tileTitle": "Cliquer pour mettre {name} sur la scène",
      "screens.title": "Aperçu de l'interface",
      "screens.sub": "Mode Scène avec égaliseur 24 bandes, Galerie visuelle 5×5 (31 mascottes) et page Réglages avec aperçu en direct du pet.",
      "screens.tab1": "Mode Scène (Trio)",
      "screens.tab2": "Galerie (31 Mascottes)",
      "screens.tab3": "Page Réglages",
      "screens.cap1": "Mode Scène : 3 mascottes synchronisées sur Basses / Mids / Aigus avec égaliseur 24 bandes et VU-mètres individuels.",
      "screens.cap2": "Galerie visuelle : toutes les 31 mascottes pixel-art en grille 5×5 défilante + import de sprites personnalisés.",
      "screens.cap3": "Page Réglages : langue FR / EN, nombre de pets (1–6), Frame rate, Reset all, les 15 paramètres par pet et l'aperçu en direct qui montre le pet réagir à la musique.",
      "install.title": "Installation rapide (Windows 10 / 11)",
      "install.sub": "Télécharge l'installateur Windows <code>.exe</code> en un clic (aucun Python requis) ou lance depuis les sources.",
      "install.exeBadge": "Recommandé — Sans Python",
      "install.exeTitle": "Installateur Windows (.exe) avec mises à jour automatiques",
      "install.exeDesc": `Installe <code>MusicPet.exe</code> sans droits administrateur, crée les raccourcis Windows, conserve tes réglages dans <code>%APPDATA%\\MusicPet</code> et met à jour l'application automatiquement depuis GitHub Releases.`,
      "install.exeBtn": "Télécharger MusicPet Setup",
      "install.allReleases": "Toutes les releases →",
      "install.fromSource": "Ou lancer depuis les sources (Python 3.10 à 3.15) :",
      "install.s1t": "Cloner le dépôt",
      "install.s2t": "Installer les dépendances",
      "install.s3t": "Lancer MusicPet",
      "install.s3p": "Ou double-clique directement sur <code>Lancer_MusicPet.bat</code>.",
      "settings.title": "Documentation des Réglages par Pet",
      "settings.sub": `Accessibles via <strong>Réglages</strong> (<code>S</code>), bilingues français / anglais, et sauvegardés automatiquement dans <code>settings.json</code>.
            Consulte aussi les guides détaillés :
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/SETTINGS_GUIDE.md" target="_blank" rel="noopener">Guide Réglages</a> •
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/CUSTOM_SPRITES.md" target="_blank" rel="noopener">Sprites Perso</a> •
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/ARCHITECTURE.md" target="_blank" rel="noopener">Architecture</a>`,
      "settings.notes": `<strong>Astuces :</strong> <strong>double-clique</strong> sur une valeur pour la remplacer directement,
            maintiens <strong>−</strong> ou <strong>+</strong> pour faire varier la valeur en continu, les boutons
            <em>Basses / Mids / Aigus / Full</em> appliquent toutes les valeurs du preset au pet en cours, et
            <strong>Reset all</strong> restaure les réglages par défaut (sprites conservés).`,
      "settings.thParam": "Paramètre",
      "settings.thRange": "Plage",
      "settings.thRole": "Rôle",
      "controls.title": "Contrôles & Raccourcis",
      "controls.sub": "Pensé pour être piloté rapidement sans gêner tes applications ouvertes.",
      "controls.desktopTitle": "Mode Bureau (Overlays indépendants)",
      "controls.sceneTitle": "Raccourcis Clavier (Mode Scène)",
      "footer.left": `<strong>MusicPet</strong> — Open Source • Python + Pygame + PyAudioWPatch + Win32 DWM`,
      "lang.label": "Langue",
      "tag.neko_beats": "Chat DJ",
      "tag.robo_dj": "Robot CRT",
      "tag.slime_groove": "Slime Shades",
      "tag.frog_bass": "Grenouille",
      "tag.ghost_lofi": "Fantôme",
      "tag.shiba_funk": "Shiba Inu",
      "tag.axolotl_pop": "Axolotl",
      "tag.penguin_chill": "Manchot",
      "tag.panda_drum": "Panda",
      "tag.alien_synth": "Alien 3 Yeux",
      "tag.bunny_hop": "Lapin",
      "tag.fox_vinyl": "Renard",
      "tag.octo_dub": "Poulpe",
      "tag.duck_disco": "Canard Afro",
      "tag.dino_stomp": "T-Rex",
      "tag.owl_night": "Chouette",
      "tag.capy_vibe": "Capybara",
      "tag.bee_buzz": "Abeille",
      "tag.mushroom_jam": "Champignon",
      "tag.cactus_rock": "Cactus",
      "tag.boba_swing": "Bubble Tea",
      "tag.star_spark": "Étoile",
      "tag.cassette_retro": "Cassette 80s",
      "tag.coin_coin": "Canard Bec Animé",
      "tag.cat_felix": "Chat Roux",
      "tag.cat_mimi": "Chat Calico",
      "tag.duck_loulou": "Canard Jaune",
      "tag.duck_daisy": "Canard Blanc",
      "tag.bunny_lino": "Lapin Brun",
      "tag.bunny_lily": "Lapin Blanc",
      "tag.floflo": "Fleur Souriante",
    },
    settingsRows: [
      [`<code>Freq min / Freq max</code>`, `20 ~ 20 000 Hz`, `Plage de fréquences analysée par ce pet (les presets Basses, Mids, Aigus et Full appliquent toutes les valeurs du pet).`],
      [`<code>Sensitivity</code>`, `0.1 ~ 10×`, `Gain appliqué au signal de la bande avant le seuil.`],
      [`<code>Threshold</code>`, `0 ~ 0.95`, `Noise gate : ignore tout signal inférieur au seuil (repère or sur le VU-mètre).`],
      [`<code>Attack</code>`, `1 ~ 2000 ms`, `Temps de montée de l'enveloppe audio (petit = nerveux, grand = doux).`],
      [`<code>Release</code>`, `1 ~ 5000 ms`, `Temps de relâchement de l'enveloppe au retour au calme.`],
      [`<code>Squash amount</code>`, `0 ~ 60 %`, `Amplitude de l'écrasement vertical sur l'énergie et les réceptions de saut.`],
      [`<code>Horizontal link</code>`, `0 ~ 150 %`, `Couplage de l'élargissement horizontal lors du squash (volume cartoon).`],
      [`<code>Spring frequency</code>`, `1 ~ 12 Hz`, `Fréquence naturelle du ressort harmonique (vitesse du rebond).`],
      [`<code>Spring damping</code>`, `1 ~ 40`, `Amortissement du ressort (faible = gélatineux, élevé = sec et contrôlé).`],
      [`<code>Peak threshold</code>`, `0 ~ 1`, `Seuil de détection de pic pour déclencher sauts, pose <em>hype</em> et notes (repère cyan).`],
      [`<code>Min. peak gap</code>`, `20 ~ 2000 ms`, `Temps mort minimal entre deux déclenchements de pic consécutifs.`],
      [`<code>Image size</code>`, `64 ~ 1024 px`, `Taille d'affichage du sprite (aussi ajustable avec <code>Ctrl + Molette</code>).`],
      [`<code>Opacity</code>`, `6 ~ 100 %`, `Opacité individuelle du pet (appliquée en Scène et en Mode Bureau).`],
      [`<code>Frame rate</code>`, `30 ~ 240 fps`, `Fréquence d'images globale (30 / 60 / 90 / 120 / 144 / 240 fps).`],
      [`<code>Timing offset</code>`, `-500 ~ +500 ms`, `Décalage temporel audio pour synchroniser avec une enceinte Bluetooth / sortie latente.`],
    ],
    desktopRows: [
      [`<kbd>Ctrl</kbd> + <strong>Clic glisser</strong>`, `Déplacer <strong>uniquement ce pet</strong> (même en Click-Through !)`],
      [`<kbd>Ctrl</kbd> + <strong>Molette</strong>`, `Redimensionner <strong>uniquement ce pet</strong> (même en Click-Through !)`],
      [`<strong>Clic gauche</strong>`, `Faire sauter le pet (hors Click-Through)`],
      [`<strong>Clic droit</strong>`, `Revenir en Mode Scène`],
      [`<strong>Glisser PNG/GIF</strong>`, `Assigner un sprite perso à ce pet`],
      [`<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>C</kbd>`, `Activer / désactiver le <strong>Click-Through</strong> (raccourci global)`],
      [`<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>T</kbd>`, `Entrer / quitter le <strong>Mode Bureau</strong> (raccourci global)`],
    ],
    sceneRows: [
      [`<kbd>S</kbd>`, `Ouvrir / fermer la page <strong>Réglages</strong>`],
      [`<kbd>G</kbd>`, `Ouvrir / fermer la <strong>Galerie (31 mascottes)</strong>`],
      [`<kbd>1</kbd> .. <kbd>6</kbd>`, `Sélectionner le Pet 1 à 6`],
      [`<kbd>←</kbd> / <kbd>→</kbd>`, `Faire défiler les mascottes du pet sélectionné`],
      [`<kbd>R</kbd>`, `Tirer un groupe <strong>Aléatoire</strong>`],
      [`<kbd>O</kbd> / <kbd>B</kbd>`, `<strong>Mode OBS</strong> (sans UI, fond vert/bleu/magenta/sombre)`],
      [`<kbd>P</kbd> / <kbd>C</kbd> / <kbd>T</kbd>`, `Épinglé / Click-Through / Mode Bureau`],
      [`<kbd>D</kbd> / <kbd>V</kbd> / <kbd>Espace</kbd>`, `Démo 124 BPM / Effets / Saut global`],
      [`Bouton <strong>Recentrer</strong>`, `Remettre tous les pets à leur position par défaut (Scène & Bureau)`],
    ],
  },

  en: {
    strings: {
      "meta.title": "MusicPet — 2D Music-Reactive Companions for Windows",
      "meta.desc": "Windows Python app that captures your PC's audio (WASAPI Loopback or mic) and makes 1 to 6 2D mascots dance in real time on top of your windows.",
      "nav.features": "Features",
      "nav.mascots": "31 Mascots",
      "nav.screens": "Preview",
      "nav.settings": "Settings",
      "nav.controls": "Shortcuts",
      "nav.install": "Install",
      "hero.pill3": "31 Pixel-Art Mascots",
      "hero.pill4": "FR / EN",
      "hero.pill5": "Voice / VTubing",
      "hero.pill6": "OBS Ready",
      "hero.h1": `Your 2D companions that <span class="gradient-text">dance to the beat</span> of your PC.`,
      "hero.lead": `MusicPet listens directly to your PC's sound (Spotify, YouTube, games, audio interface, mic) with no virtual cable,
            and animates up to <strong>6 independent 2D mascots</strong> by frequency band, with
            <strong>Always on Top</strong>, transparent rendering <strong>without pink fringes</strong> and <strong>Click-Through</strong>.`,
      "hero.download": "Download (.exe)",
      "hero.github": "View on GitHub",
      "hero.zip": "Download ZIP",
      "hero.dlSub": "Windows 10/11 • Auto-updates",
      "hero.dlSubWithSize": "Windows 10/11 • {size} • Auto-updates",
      "hero.dlCount": "{count} downloads",
      "hero.dlCountOne": "{count} download",
      "hero.dlPending": "GitHub Releases",
      "hero.note": "Click on a mascot here or in the gallery to watch it dance!",
      "beat.pause": "Pause Beat (124 BPM)",
      "beat.play": "Play Beat (124 BPM)",
      "stage.title": "Live preview — Bass / Mids / Highs trio",
      "stage.bass": "Bass (20–165 Hz)",
      "stage.mid": "Mids (165–2000 Hz)",
      "stage.high": "Highs (2000–14k Hz)",
      "features.title": "Made to follow your music every day",
      "features.sub": "Lightweight, smooth up to 240 FPS, bilingual FR / EN, reactive to music as well as voice (VTubing mode) and fully configurable per frequency band.",
      "features.f1t": "Native PC Audio Capture",
      "features.f1p": `Uses <strong>WASAPI Loopback</strong> on Windows: captures your speakers, headphones,
              audio interface (Focusrite...) or Bluetooth speaker directly — plus your mics/line inputs.`,
      "features.f2t": "1 to 6 Pets & Free Frequencies",
      "features.f2p": `Freely set <code>Freq min</code> and <code>Freq max</code> (20 to 20,000 Hz) for each pet:
              one on kicks, one on vocals/mids, one on hi-hats... each one reacts to its own band.`,
      "features.f3t": "Per-Pixel Alpha Desktop Mode",
      "features.f3p": `Each pet gets its <strong>own independent transparent window</strong> through <code>UpdateLayeredWindow</code>
              (premultiplied BGRA): zero pink fringes, free multi-monitor placement and individual opacity.`,
      "features.f4t": "Click-Through & Ctrl on the fly",
      "features.f4p": `Clicks pass through the pets to your apps and games (<code>Ctrl+Alt+C</code>). Just hold
              <strong>Ctrl</strong> to move (<code>Ctrl+Click</code>) or resize (<code>Ctrl+Wheel</code>) without even disabling Click-Through!`,
      "features.f5t": "Spring Physics, Pro DSP & Live Preview",
      "features.f5p": `Full per-pet tuning (Sensitivity, Threshold, Attack/Release, Squash %, Spring, Peak, Timing offset…).
              A <strong>live preview</strong> shows the pet being configured reacting to the music, and each preset
              (Bass, Mids, Highs, Full) applies every value of the pet in one click.`,
      "features.f6t": "Custom PNG & Animated GIF Sprites",
      "features.f6p": `Drag and drop any <code>.png</code>, animated <code>.gif</code>, <code>.webp</code> or spritesheet
              directly onto a pet (in Stage or Desktop mode) to animate it to the beat of your music.`,
      "features.f7t": "Voice & VTubing Mode (Mic / Friends)",
      "features.f7p": `Plug your mic as the source (<code>[Input]</code>) for a companion that reacts when you speak, or capture
              a call window (<strong>Discord</strong>, <strong>Teams</strong>, <strong>Chrome</strong>...) through <code>[Window • Audio]</code>
              so it animates with your friends' voices — just like a VTuber avatar, with no virtual cable.`,
      "features.f8t": "Bilingual FR / EN Interface",
      "features.f8p": `The whole app (Stage, Settings, Gallery, notifications) switches instantly between French and English
              via the <strong>FR / EN</strong> selector: no hardcoded text, each language has its own text file.`,
      "features.f9t": "Built for OBS Studio",
      "features.f9p": `Each pet is an <strong>independent transparent window</strong> (true per-pixel alpha) you can capture directly with
              OBS <strong>Window Capture</strong> — the recommended method, no Chroma Key needed — plus an optional dedicated
              <strong>OBS mode</strong> on a green/blue/magenta background for Chroma Key.`,
      "mascots.title": "The 31 Built-in Pixel-Art Mascots",
      "mascots.sub": `Every mascot has 6 animated frames (<code>idle</code>, <code>blink</code>, <code>sleep</code>,
            <code>groove_left</code>, <code>groove_right</code>, <code>hype</code>).
            <strong>Hover</strong> to make it dance, <strong>click</strong> to put it on the stage above!`,
      "mascots.tileTitle": "Click to put {name} on stage",
      "screens.title": "Interface Preview",
      "screens.sub": "Stage mode with 24-band equalizer, scrolling 5×5 visual gallery (31 mascots) and Settings page with live pet preview.",
      "screens.tab1": "Stage Mode (Trio)",
      "screens.tab2": "Gallery (31 Mascots)",
      "screens.tab3": "Settings Page",
      "screens.cap1": "Stage mode: 3 mascots synchronized on Bass / Mids / Highs with 24-band equalizer and individual VU meters.",
      "screens.cap2": "Visual gallery: all 31 pixel-art mascots in a scrolling 5×5 grid + custom sprite import.",
      "screens.cap3": "Settings page: FR / EN language, number of pets (1–6), Frame rate, Reset all, the 15 per-pet parameters and the live preview showing the pet reacting to music.",
      "install.title": "Quick Install (Windows 10 / 11)",
      "install.sub": "Download the 1-click Windows <code>.exe</code> installer (no Python required) or run from source.",
      "install.exeBadge": "Recommended — No Python needed",
      "install.exeTitle": "Windows Installer (.exe) with automatic updates",
      "install.exeDesc": `Installs <code>MusicPet.exe</code> without admin rights, creates Windows shortcuts, preserves settings in <code>%APPDATA%\\MusicPet</code>, and automatically updates from GitHub Releases.`,
      "install.exeBtn": "Download MusicPet Setup",
      "install.allReleases": "All releases →",
      "install.fromSource": "Or run from source (Python 3.10 to 3.15):",
      "install.s1t": "Clone the repository",
      "install.s2t": "Install dependencies",
      "install.s3t": "Launch MusicPet",
      "install.s3p": "Or just double-click <code>Lancer_MusicPet.bat</code>.",
      "settings.title": "Per-Pet Settings Documentation",
      "settings.sub": `Available via <strong>Settings</strong> (<code>S</code>), bilingual French / English, and saved automatically to <code>settings.json</code>.
            Also check out the detailed guides:
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/SETTINGS_GUIDE.md" target="_blank" rel="noopener">Settings Guide</a> •
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/CUSTOM_SPRITES.md" target="_blank" rel="noopener">Custom Sprites</a> •
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/ARCHITECTURE.md" target="_blank" rel="noopener">Architecture</a>`,
      "settings.notes": `<strong>Tips:</strong> <strong>double-click</strong> a value to replace it directly,
            press and hold <strong>−</strong> or <strong>+</strong> to change the value continuously, the
            <em>Bass / Mids / Highs / Full</em> preset buttons apply all preset values to the current pet, and
            <strong>Reset all</strong> restores the default settings (sprites are kept).`,
      "settings.thParam": "Parameter",
      "settings.thRange": "Range",
      "settings.thRole": "Purpose",
      "controls.title": "Controls & Shortcuts",
      "controls.sub": "Designed to be driven quickly without getting in the way of your open apps.",
      "controls.desktopTitle": "Desktop Mode (Independent Overlays)",
      "controls.sceneTitle": "Keyboard Shortcuts (Stage Mode)",
      "footer.left": `<strong>MusicPet</strong> — Open Source • Python + Pygame + PyAudioWPatch + Win32 DWM`,
      "lang.label": "Language",
      "tag.neko_beats": "DJ Cat",
      "tag.robo_dj": "CRT Robot",
      "tag.slime_groove": "Slime Shades",
      "tag.frog_bass": "Frog",
      "tag.ghost_lofi": "Ghost",
      "tag.shiba_funk": "Shiba Inu",
      "tag.axolotl_pop": "Axolotl",
      "tag.penguin_chill": "Penguin",
      "tag.panda_drum": "Panda",
      "tag.alien_synth": "3-Eyed Alien",
      "tag.bunny_hop": "Bunny",
      "tag.fox_vinyl": "Fox",
      "tag.octo_dub": "Octopus",
      "tag.duck_disco": "Disco Duck",
      "tag.dino_stomp": "T-Rex",
      "tag.owl_night": "Owl",
      "tag.capy_vibe": "Capybara",
      "tag.bee_buzz": "Bee",
      "tag.mushroom_jam": "Mushroom",
      "tag.cactus_rock": "Cactus",
      "tag.boba_swing": "Bubble Tea",
      "tag.star_spark": "Star",
      "tag.cassette_retro": "80s Cassette",
      "tag.coin_coin": "Animated-Beak Duck",
      "tag.cat_felix": "Ginger Cat",
      "tag.cat_mimi": "Calico Cat",
      "tag.duck_loulou": "Yellow Duck",
      "tag.duck_daisy": "White Duck",
      "tag.bunny_lino": "Brown Bunny",
      "tag.bunny_lily": "White Bunny",
      "tag.floflo": "Smiling Flower",
    },
    settingsRows: [
      [`<code>Freq min / Freq max</code>`, `20 ~ 20,000 Hz`, `Frequency range analyzed by this pet (the Bass, Mids, Highs and Full presets apply all of the pet's values).`],
      [`<code>Sensitivity</code>`, `0.1 ~ 10×`, `Gain applied to the band signal before the threshold.`],
      [`<code>Threshold</code>`, `0 ~ 0.95`, `Noise gate: ignores any signal below the threshold (gold marker on the VU meter).`],
      [`<code>Attack</code>`, `1 ~ 2000 ms`, `Rise time of the audio envelope (small = snappy, large = smooth).`],
      [`<code>Release</code>`, `1 ~ 5000 ms`, `Release time of the envelope when the music calms down.`],
      [`<code>Squash amount</code>`, `0 ~ 60 %`, `Vertical squash amplitude on energy and jump landings.`],
      [`<code>Horizontal link</code>`, `0 ~ 150 %`, `Horizontal widening coupling while squashing (cartoon volume).`],
      [`<code>Spring frequency</code>`, `1 ~ 12 Hz`, `Natural frequency of the harmonic spring (bounce speed).`],
      [`<code>Spring damping</code>`, `1 ~ 40`, `Spring damping (low = jelly-like, high = dry and controlled).`],
      [`<code>Peak threshold</code>`, `0 ~ 1`, `Peak detection threshold to trigger jumps, <em>hype</em> pose and notes (cyan marker).`],
      [`<code>Min. peak gap</code>`, `20 ~ 2000 ms`, `Minimum dead time between two consecutive peak triggers.`],
      [`<code>Image size</code>`, `64 ~ 1024 px`, `Sprite display size (also adjustable with <code>Ctrl + Wheel</code>).`],
      [`<code>Opacity</code>`, `6 ~ 100 %`, `Individual pet opacity (applied in Stage and Desktop modes).`],
      [`<code>Frame rate</code>`, `30 ~ 240 fps`, `Global frame rate (30 / 60 / 90 / 120 / 144 / 240 fps).`],
      [`<code>Timing offset</code>`, `-500 ~ +500 ms`, `Audio timing offset to sync with a Bluetooth speaker / high-latency output.`],
    ],
    desktopRows: [
      [`<kbd>Ctrl</kbd> + <strong>Click-drag</strong>`, `Move <strong>only this pet</strong> (even in Click-Through!)`],
      [`<kbd>Ctrl</kbd> + <strong>Wheel</strong>`, `Resize <strong>only this pet</strong> (even in Click-Through!)`],
      [`<strong>Left click</strong>`, `Make the pet jump (when not Click-Through)`],
      [`<strong>Right click</strong>`, `Return to Stage mode`],
      [`<strong>Drop PNG/GIF</strong>`, `Assign a custom sprite to this pet`],
      [`<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>C</kbd>`, `Enable / disable <strong>Click-Through</strong> (global hotkey)`],
      [`<kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>T</kbd>`, `Enter / leave <strong>Desktop mode</strong> (global hotkey)`],
    ],
    sceneRows: [
      [`<kbd>S</kbd>`, `Open / close the <strong>Settings</strong> page`],
      [`<kbd>G</kbd>`, `Open / close the <strong>Gallery (31 mascots)</strong>`],
      [`<kbd>1</kbd> .. <kbd>6</kbd>`, `Select Pet 1 to 6`],
      [`<kbd>←</kbd> / <kbd>→</kbd>`, `Cycle mascots for the selected pet`],
      [`<kbd>R</kbd>`, `Pick a <strong>Random</strong> group`],
      [`<kbd>O</kbd> / <kbd>B</kbd>`, `<strong>OBS mode</strong> (no UI, green/blue/magenta/dark background)`],
      [`<kbd>P</kbd> / <kbd>C</kbd> / <kbd>T</kbd>`, `Pinned / Click-Through / Desktop mode`],
      [`<kbd>D</kbd> / <kbd>V</kbd> / <kbd>Space</kbd>`, `124 BPM Demo / Effects / Global jump`],
      [`<strong>Recenter</strong> button`, `Move all pets back to their default position (Stage & Desktop)`],
    ],
  },
};

let currentSiteLang = "fr";

function siteLang() {
  return currentSiteLang;
}

function t(key, vars) {
  const lang = currentSiteLang;
  const table = (I18N[lang] && I18N[lang].strings) || {};
  let text = table[key];
  if (text === undefined) text = I18N.fr.strings[key];
  if (text === undefined) text = key;
  if (vars) {
    Object.keys(vars).forEach((k) => {
      text = text.split(`{${k}}`).join(vars[k]);
    });
  }
  return text;
}

function applyLanguage(lang) {
  if (!I18N[lang]) lang = "fr";
  currentSiteLang = lang;
  try {
    localStorage.setItem("musicpet-lang", lang);
  } catch (e) {}
  document.documentElement.lang = lang;
  document.title = t("meta.title");
  const meta = document.querySelector('meta[name="description"]');
  if (meta) meta.setAttribute("content", t("meta.desc"));

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.innerHTML = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-title]").forEach((el) => {
    el.setAttribute("title", t(el.dataset.i18nTitle));
  });
  document.querySelectorAll(".lang-btn").forEach((btn) => {
    const active = btn.dataset.lang === lang;
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-pressed", active ? "true" : "false");
  });

  window.dispatchEvent(new CustomEvent("musicpet:lang", { detail: { lang } }));
}

function initLanguageSwitch() {
  let saved = null;
  try {
    saved = localStorage.getItem("musicpet-lang");
  } catch (e) {}
  const params = new URLSearchParams(window.location.search);
  const queryLang = params.get("lang");
  const initial = queryLang && I18N[queryLang] ? queryLang : (saved && I18N[saved] ? saved : "fr");

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => applyLanguage(btn.dataset.lang));
  });

  applyLanguage(initial);
}
