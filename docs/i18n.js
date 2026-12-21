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
      "nav.support": "☕ Soutenir",
      "nav.install": "Installer",
      "hero.pillFree": "100 % gratuit",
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
      "hero.kofi": "Soutenir sur Ko-fi",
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
      "features.f5p": `Réglage complet par pet (Sensitivity, Threshold, Attack/Release, Squash %, Spring, Dance speed, Peak, Timing offset…).
              Un <strong>aperçu en direct</strong> montre le pet en cours de configuration réagir à la musique, et chaque preset
              (Basses, Mids, Aigus, Full, Voix) applique toutes les valeurs du pet en un clic.
              Le bouton <strong>Effets</strong> (ou <kbd>V</kbd>) coupe l'égaliseur, les ondes au sol et les particules — les « zzz » du dodo restent affichés.`,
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
      "features.f10t": "8 Thèmes Graphiques",
      "features.f10p": `Midnight Lo-Fi, Cyberpunk Néon, Sakura Pastel, Sunset Synthwave, Forêt Matcha, Clair / Nord, Dark Minimaliste et Windows 95 :
              choisis ton ambiance dans les Réglages (touche <kbd>M</kbd>) — toute l'interface (Scène, Réglages, Galerie, modales) et les particules signatures du Mode Bureau s'adaptent.`,
      "mascots.tileTitle": "Cliquer pour mettre {name} sur la scène",
      "screens.title": "Aperçu de l'interface",
      "screens.sub": "Mode Scène avec égaliseur 24 bandes, Galerie visuelle 5×5 (31 mascottes) et page Réglages avec aperçu en direct du pet.",
      "screens.tab1": "Mode Scène (Trio)",
      "screens.tab2": "Galerie (31 Mascottes)",
      "screens.tab3": "Page Réglages",
      "screens.cap1": "Mode Scène : 3 mascottes synchronisées sur Basses / Mids / Aigus avec égaliseur 24 bandes et VU-mètres individuels.",
      "screens.cap2": "Galerie visuelle : toutes les 31 mascottes pixel-art en grille 5×5 défilante, croix × en haut à droite (ou G / Échap) pour la refermer + import de sprites personnalisés.",
      "screens.cap3": "Page Réglages : langue FR / EN, sélecteur de thème, bouton ? (aide & raccourcis), nombre de pets (1–6), Frame rate, Reset all, boutons Source audio / Effets / ♥ Soutenir, les 16 paramètres par pet avec curseurs, l'égaliseur interactif 72 bandes et l'aperçu en direct qui montre le pet réagir à la musique.",
      "support.badge": "100 % gratuit — sans pub ni abonnement",
      "support.title": "100 % gratuit : si les mascottes te plaisent, dis-le avec un café ☕",
      "support.text": `Pas de publicité, pas d'abonnement, pas de version « Pro » : toutes les mascottes, tous les effets et toutes les mises à jour sont à toi, pour toujours. MusicPet est un projet passion, développé sur notre temps libre par une petite équipe et partagé gratuitement. Si les mascottes mettent un peu de joie dans tes journées, un café sur Ko-fi est une façon simple de dire merci et de soutenir un outil gratuit et indépendant. Le bouton <strong>♥ Soutenir</strong> dans les Réglages de l'app ouvre aussi directement la page Ko-fi.`,
      "support.btn": "Nous offrir un café",
      "support.note": "100 % facultatif — même partager le projet aide énormément 💜",
      "support.perk1t": "Fait avec passion",
      "support.perk1p": "Un projet mené à plusieurs, développé sur notre temps libre et partagé gratuitement.",
      "support.perk2t": "Un vrai merci",
      "support.perk2p": "Ton café dit simplement : « cet outil me plaît, continuez ! »",
      "support.perk3t": "Sans engagement",
      "support.perk3p": "Un café une fois ou rien du tout : aucune obligation, jamais.",
      "support.perk4t": "Gratuit pour tous",
      "support.perk4p": "Les 31 mascottes, les sprites perso et tous les modes restent accessibles à tout le monde.",
      "install.title": "Installation rapide (Windows 10 / 11)",
      "install.sub": "Télécharge l'installateur Windows <code>.exe</code> en un clic (aucun Python requis) ou lance depuis les sources.",
      "install.exeBadge": "Recommandé — Sans Python",
      "install.freeBadge": "Gratuit • sans compte",
      "install.exeTitle": "Installateur Windows (.exe) avec mises à jour automatiques",
      "install.exeDesc": `Installe <code>MusicPet.exe</code> sans droits administrateur, crée les raccourcis Windows, conserve tes réglages dans <code>%APPDATA%\\MusicPet</code> et met à jour l'application automatiquement depuis GitHub Releases.`,
      "install.exeBtn": "Télécharger MusicPet Setup",
      "install.allReleases": "Toutes les releases →",
      "install.fromSource": "Ou lancer depuis les sources (Python 3.10 à 3.15) :",
      "install.s1t": "Cloner le dépôt",
      "install.s2t": "Installer les dépendances",
      "install.s3t": "Lancer MusicPet",
      "install.s3p": "Ou double-clique directement sur <code>Lancer_MusicPet.bat</code>.",
      "settings.title": "Documentation des Réglages",
      "settings.sub": `Accessibles via <strong>Réglages</strong> (<code>S</code>), bilingues français / anglais, et sauvegardés automatiquement dans <code>settings.json</code>.
            Consulte aussi les guides détaillés :
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/SETTINGS_GUIDE.md" target="_blank" rel="noopener">Guide Réglages</a> •
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/CUSTOM_SPRITES.md" target="_blank" rel="noopener">Sprites Perso</a> •
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/ARCHITECTURE.md" target="_blank" rel="noopener">Architecture</a>`,
      "settings.notes": `<strong>Astuces :</strong> glisse le <strong>curseur</strong> d'une ligne (ou <strong>double-clique</strong> la valeur pour la saisir au clavier),
            maintiens <strong>−</strong> ou <strong>+</strong> pour faire varier la valeur en continu, les boutons
            <em>Basses / Mids / Aigus / Full / Voix</em> appliquent toutes les valeurs du preset au pet en cours, et
            <strong>Reset all</strong> restaure les réglages par défaut (sprites conservés).
            Le bouton <strong>Effets</strong> coupe l'égaliseur, les ondes et les particules (les « zzz » du dodo restent) ; les raccourcis de la Scène
            (<kbd>1</kbd>–<kbd>6</kbd>, <kbd>←</kbd>/<kbd>→</kbd>, <kbd>F</kbd>, <kbd>V</kbd>, <kbd>P</kbd>, <kbd>C</kbd>, <kbd>D</kbd>, <kbd>T</kbd>, <kbd>O</kbd>, <kbd>Espace</kbd>, <kbd>G</kbd>) sont aussi actifs ici.
            Le bouton <strong>?</strong> en en-tête ouvre l'aide complète : raccourcis clavier, raccourcis globaux, souris et astuces.`,
      "settings.globalTitle": "Réglages globaux (carte du haut)",
      "settings.buttonsTitle": "Boutons &amp; commandes de la carte pet",
      "settings.perPetTitle": "Les 16 paramètres par pet (dans l'ordre de l'écran Réglages)",
      "settings.thParam": "Paramètre",
      "settings.thRange": "Plage",
      "settings.thRole": "Rôle",
      "controls.title": "Contrôles & Raccourcis",
      "controls.sub": "Pensé pour être piloté rapidement sans gêner tes applications ouvertes.",
      "controls.desktopTitle": "Mode Bureau (Overlays indépendants)",
      "controls.sceneTitle": "Raccourcis Clavier (Scène & Réglages)",
      "footer.left": `<strong>MusicPet</strong> — Open Source • Python + Pygame + PyAudioWPatch + Win32 DWM`,
      "footer.kofi": "☕ Soutenir sur Ko-fi",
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
      [`<code>Freq min / Freq max</code>`, `20 ~ 20 000 Hz`, `Plage de fréquences analysée par ce pet (les presets Basses, Mids, Aigus, Full et Voix appliquent toutes les valeurs du pet).`],
      [`<code>Sensitivity</code>`, `0.1 ~ 10×`, `Gain appliqué au signal de la bande avant le seuil.`],
      [`<code>Threshold</code>`, `0 ~ 0.95`, `Noise gate : ignore tout signal inférieur au seuil (repère or sur le VU-mètre).`],
      [`<code>Attack</code>`, `1 ~ 2000 ms`, `Temps de montée de l'enveloppe audio (petit = nerveux, grand = doux).`],
      [`<code>Release</code>`, `1 ~ 5000 ms`, `Temps de relâchement de l'enveloppe au retour au calme.`],
      [`<code>Peak threshold</code>`, `0 ~ 1`, `Seuil de détection de pic pour déclencher sauts, pose <em>hype</em> et notes (repère cyan).`],
      [`<code>Min. peak gap</code>`, `20 ~ 2000 ms`, `Temps mort minimal entre deux déclenchements de pic consécutifs.`],
      [`<code>Squash amount</code>`, `0 ~ 60 %`, `Amplitude de l'écrasement vertical sur l'énergie et les réceptions de saut.`],
      [`<code>Horizontal link</code>`, `0 ~ 150 %`, `Couplage de l'élargissement horizontal lors du squash (volume cartoon).`],
      [`<code>Spring frequency</code>`, `1 ~ 12 Hz`, `Fréquence naturelle du ressort harmonique (vitesse du rebond).`],
      [`<code>Spring damping</code>`, `1 ~ 40`, `Amortissement du ressort (faible = gélatineux, élevé = sec et contrôlé).`],
      [`<code>Dance speed</code>`, `0.3 ~ 1.5×`, `Vitesse et énergie globale de la danse de ce pet (0.5× = chill, 1.0× = équilibré, 1.5× = nerveux).`],
      [`<code>Image size</code>`, `64 ~ 1024 px`, `Taille d'affichage du sprite (aussi ajustable avec <code>Ctrl + Molette</code>).`],
      [`<code>Opacity</code>`, `6 ~ 100 %`, `Opacité individuelle du pet (appliquée en Scène et en Mode Bureau).`],
      [`<code>Timing offset</code>`, `-500 ~ +500 ms`, `Décalage temporel audio pour synchroniser avec une enceinte Bluetooth / sortie latente.`],
    ],
    globalRows: [
      [`<code>Nombre de pets</code>`, `1 ~ 6`, `Combien de mascottes dansent en même temps — chaque pet a son propre onglet et sa propre bande de fréquences.`],
      [`<code>Frame rate</code>`, `30 ~ 240 fps`, `Fréquence d'images globale (30 / 60 / 90 / 120 / 144 / 240 fps).`],
      [`<code>Reset all</code>`, `bouton`, `Restaure tous les réglages par défaut pour le nombre de pets actuel (les sprites choisis sont conservés) — chaque pet revient sur la source globale.`],
      [`<code>Click-Through</code>`, `ON / OFF`, `Laisse passer les clics à travers les pets en Mode Bureau (<code>Ctrl+Alt+C</code>).`],
      [`<code>Topmost</code>`, `ON / OFF`, `Garde la fenêtre MusicPet au-dessus des autres applications (<kbd>P</kbd>).`],
      [`<code>Bureau OBS</code>`, `ON / OFF`, `Rend chaque fenêtre de pet visible dans la Capture de fenêtre d'OBS.`],
      [`<code>Auto Bureau</code>`, `ON / OFF`, `Lance MusicPet directement en Mode Bureau transparent au prochain démarrage.`],
      [`<code>Effets</code>`, `ON / OFF`, `Active / désactive les effets visuels : égaliseur, ondes au sol et particules (notes, cœurs, étoiles, confettis) — les « zzz » du dodo restent affichés. Raccourci <kbd>V</kbd>.`],
      [`<code>Marche avant dodo</code>`, `ON / OFF`, `Autorise tous les pets à faire leur petite marche de gauche à droite avant de s'endormir quand leur bande est silencieuse (<code>OFF</code> : ils restent sur place avant le dodo).`],
      [`<code>Onde de choc</code>`, `ON / OFF`, `Affiche l'onde de choc (anneau au sol) sous chaque pet en Mode Bureau lorsqu'un son déclenche un pic (<code>OFF</code> : aucun anneau sur le bureau ; la Scène reste inchangée).`],
      [`<code>Thème</code>`, `liste`, `Change le thème graphique (8 thèmes : Midnight Lo-Fi, Cyberpunk Néon, Sakura Pastel, Sunset Synthwave, Forêt Matcha, Clair / Nord, Dark Minimaliste, Windows 95) — habille Scène, Réglages et modales. Raccourci <kbd>M</kbd>.`],
      [`<code>MAJ</code>`, `bouton`, `Vérifie et installe les mises à jour depuis GitHub Releases.`],
      [`<code>Numéro de version (en-tête)</code>`, `clic`, `Rouvre la modale <strong>Nouveautés</strong> (changelog de la version en cours).`],
      [`<code>♥ Soutenir (en-tête)</code>`, `bouton`, `Ouvre ko-fi.com/kynothan dans le navigateur — MusicPet est 100 % gratuit, un café encourage l'équipe. Placé à côté du numéro de version.`],
    ],
    buttonRows: [
      [`<code>Mascotte : …</code>`, `clic`, `Ouvre la Galerie pour choisir une autre mascotte pour ce pet.`],
      [`<code>Source : …</code>`, `bouton`, `Ouvre le sélecteur <strong>Source Audio</strong> (Mode Global ou Mode Source / Pet) pour choisir la source de ce pet. Raccourci <kbd>A</kbd>. En Mode Source / Pet, le sélecteur ne liste que des sources ciblées ; l'onglet Mode Global en haut du sélecteur remet tous les pets sur la source globale. Dès qu'un pet reçoit une source ciblée, les pets encore sur la source globale basculent aussi en ciblé (épinglés sur la source globale courante). Depuis le Mode Global, ouvrir ce sélecteur depuis la carte d'un pet (<code>Source : …</code> ou <kbd>A</kbd> dans les Réglages) cible ce pet : l'app passe en Mode Source / Pet et les autres pets gardent l'ancienne source globale en ciblé. Un clic sur une source l'applique et referme le sélecteur (comme dans la Galerie).`],
      [`<code>Miroir : ON/OFF</code>`, `ON / OFF · <kbd>F</kbd>`, `Retourne horizontalement le sprite de ce pet — pratique pour orienter un personnage ou varier les poses. Raccourci <kbd>F</kbd> sur la Scène.`],
      [`<code>Salto : ON/OFF</code>`, `ON / OFF`, `Active ou désactive les saltos 360° sur les gros drops et au clic pour ce pet.`],
      [`<code>Reset pet</code>`, `clic`, `Restaure les réglages audio & physique de ce pet et remet sa source audio sur la source globale (sprite et position conservés).`],
      [`<code>Presets Basses / Mids / Aigus / Full</code>`, `clic`, `Appliquent en un clic toutes les valeurs audio & physique du preset au pet en cours (taille, opacité et position conservées).`],
      [`<code>Preset Voix</code>`, `clic`, `Réglage prêt pour le micro / VTubing : 85–4000 Hz, sensitivity 1.3, threshold 0.14, attack 18 ms, release 140 ms, spring 4.6 Hz.`],
      [`<code>? (en-tête)</code>`, `bouton`, `Ouvre l'aide : raccourcis clavier (Scène &amp; Réglages), raccourcis globaux, souris et astuces. Se ferme avec ×, Échap ou un clic à l'extérieur.`],
      [`<code>Curseur d'un paramètre</code>`, `glisser`, `Règle directement la valeur de la ligne ; le champ accepte aussi la saisie clavier (double-clic) et les boutons <code>−</code> / <code>+</code> l'ajustent pas à pas.`],
      [`<code>Jauge de bande</code>`, `glisser`, `Les repères or (Threshold) et cyan (Peak threshold) se déplacent à la souris directement sur la jauge.`],
      [`<code>Égaliseur EQ (72 bandes)</code>`, `glisser`, `Déplace les curseurs gauche/droite (Freq min / Freq max) ou la bande colorée pour changer la plage de fréquences du pet.`],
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
      [`<kbd>G</kbd>`, `Ouvrir / fermer la <strong>Galerie (31 mascottes)</strong> (Scène ou Réglages)`],
      [`<kbd>A</kbd>`, `Ouvrir / fermer le <strong>sélecteur Source Audio</strong>`],
      [`<kbd>M</kbd>`, `Passer au <strong>thème graphique</strong> suivant (8 thèmes)`],
      [`<kbd>1</kbd> .. <kbd>6</kbd>`, `Sélectionner le Pet 1 à 6`],
      [`<kbd>←</kbd> / <kbd>→</kbd>`, `Faire défiler les mascottes du pet sélectionné`],
      [`<kbd>R</kbd>`, `Tirer un groupe <strong>Aléatoire</strong> (vue Scène uniquement)`],
      [`<kbd>F</kbd>`, `Retourner horizontalement (<strong>Miroir</strong>) le sprite du pet sélectionné`],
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
      "nav.support": "☕ Support",
      "nav.install": "Install",
      "hero.pillFree": "100% free",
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
      "hero.kofi": "Support on Ko-fi",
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
      "features.f5p": `Full per-pet tuning (Sensitivity, Threshold, Attack/Release, Squash %, Spring, Dance speed, Peak, Timing offset…).
              A <strong>live preview</strong> shows the pet being configured reacting to the music, and each preset
              (Bass, Mids, Highs, Full, Voice) applies every value of the pet in one click.
              The <strong>Effects</strong> button (or <kbd>V</kbd>) turns off the equalizer, floor rings and particles — sleepy “zzz” stay visible.`,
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
      "features.f10t": "8 Graphical Themes",
      "features.f10p": `Midnight Lo-Fi, Cyberpunk Neon, Sakura Pastel, Sunset Synthwave, Matcha Forest, Light / Nord, Minimal Dark and Windows 95:
              pick your mood in Settings (key <kbd>M</kbd>) — the whole UI (Stage, Settings, Gallery, modals) and the Desktop Mode signature particles adapt.`,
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
      "screens.cap2": "Visual gallery: all 31 pixel-art mascots in a scrolling 5×5 grid, close it with the × cross in the top-right corner (or G / Esc) + custom sprite import.",
      "screens.cap3": "Settings page: FR / EN language, theme selector, ? button (help & shortcuts), number of pets (1–6), Frame rate, Reset all, Audio source / Effects / ♥ Support buttons, the 16 per-pet parameters with sliders, the interactive 72-band EQ and the live preview showing the pet reacting to music.",
      "support.badge": "100% free — no ads, no subscription",
      "support.title": "100% free: if the mascots make you smile, say it with a coffee ☕",
      "support.text": `No ads, no subscription, no “Pro” tier: every mascot, every effect and every update is yours, forever. MusicPet is a passion project, built by a small team in our spare time and shared for free. If the mascots bring a little joy to your day, a coffee on Ko-fi is a simple way to say thanks and support a free, independent tool. The <strong>♥ Support</strong> button in the app's Settings also opens the Ko-fi page directly.`,
      "support.btn": "Buy us a coffee",
      "support.note": "100% optional — even sharing the project helps a lot 💜",
      "support.perk1t": "Made with passion",
      "support.perk1p": "A team project, built in our spare time and shared for free.",
      "support.perk2t": "A real thank-you",
      "support.perk2p": "Your coffee simply says: “I like this tool, keep it up!”",
      "support.perk3t": "No strings attached",
      "support.perk3p": "One coffee or none at all — never any obligation.",
      "support.perk4t": "Free for everyone",
      "support.perk4p": "All 31 mascots, custom sprites and every mode stay open to all.",
      "install.title": "Quick Install (Windows 10 / 11)",
      "install.sub": "Download the 1-click Windows <code>.exe</code> installer (no Python required) or run from source.",
      "install.exeBadge": "Recommended — No Python needed",
      "install.freeBadge": "Free • no account",
      "install.exeTitle": "Windows Installer (.exe) with automatic updates",
      "install.exeDesc": `Installs <code>MusicPet.exe</code> without admin rights, creates Windows shortcuts, preserves settings in <code>%APPDATA%\\MusicPet</code>, and automatically updates from GitHub Releases.`,
      "install.exeBtn": "Download MusicPet Setup",
      "install.allReleases": "All releases →",
      "install.fromSource": "Or run from source (Python 3.10 to 3.15):",
      "install.s1t": "Clone the repository",
      "install.s2t": "Install dependencies",
      "install.s3t": "Launch MusicPet",
      "install.s3p": "Or just double-click <code>Lancer_MusicPet.bat</code>.",
      "settings.title": "Settings Documentation",
      "settings.sub": `Available via <strong>Settings</strong> (<code>S</code>), bilingual French / English, and saved automatically to <code>settings.json</code>.
            Also check out the detailed guides:
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/SETTINGS_GUIDE.md" target="_blank" rel="noopener">Settings Guide</a> •
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/CUSTOM_SPRITES.md" target="_blank" rel="noopener">Custom Sprites</a> •
            <a href="https://github.com/Kynothan/MusicPet/blob/main/docs/ARCHITECTURE.md" target="_blank" rel="noopener">Architecture</a>`,
      "settings.notes": `<strong>Tips:</strong> drag a row's <strong>slider</strong> (or <strong>double-click</strong> the value to type it),
            press and hold <strong>−</strong> or <strong>+</strong> to change the value continuously, the
            <em>Bass / Mids / Highs / Full / Voice</em> preset buttons apply all preset values to the current pet, and
            <strong>Reset all</strong> restores the default settings (sprites are kept).
            The <strong>Effects</strong> button turns off the equalizer, rings and particles (sleepy “zzz” stay); the Stage shortcuts
            (<kbd>1</kbd>–<kbd>6</kbd>, <kbd>←</kbd>/<kbd>→</kbd>, <kbd>F</kbd>, <kbd>V</kbd>, <kbd>P</kbd>, <kbd>C</kbd>, <kbd>D</kbd>, <kbd>T</kbd>, <kbd>O</kbd>, <kbd>Space</kbd>, <kbd>G</kbd>) work here too.
            The <strong>?</strong> button in the header opens the full help: keyboard shortcuts, global hotkeys, mouse and tips.`,
      "settings.globalTitle": "Global settings (top card)",
      "settings.buttonsTitle": "Pet card buttons &amp; controls",
      "settings.perPetTitle": "The 16 per-pet parameters (in Settings screen order)",
      "settings.thParam": "Parameter",
      "settings.thRange": "Range",
      "settings.thRole": "Purpose",
      "controls.title": "Controls & Shortcuts",
      "controls.sub": "Designed to be driven quickly without getting in the way of your open apps.",
      "controls.desktopTitle": "Desktop Mode (Independent Overlays)",
      "controls.sceneTitle": "Keyboard Shortcuts (Stage & Settings)",
      "footer.left": `<strong>MusicPet</strong> — Open Source • Python + Pygame + PyAudioWPatch + Win32 DWM`,
      "footer.kofi": "☕ Support on Ko-fi",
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
      [`<code>Freq min / Freq max</code>`, `20 ~ 20,000 Hz`, `Frequency range analyzed by this pet (the Bass, Mids, Highs, Full and Voice presets apply all of the pet's values).`],
      [`<code>Sensitivity</code>`, `0.1 ~ 10×`, `Gain applied to the band signal before the threshold.`],
      [`<code>Threshold</code>`, `0 ~ 0.95`, `Noise gate: ignores any signal below the threshold (gold marker on the VU meter).`],
      [`<code>Attack</code>`, `1 ~ 2000 ms`, `Rise time of the audio envelope (small = snappy, large = smooth).`],
      [`<code>Release</code>`, `1 ~ 5000 ms`, `Release time of the envelope when the music calms down.`],
      [`<code>Peak threshold</code>`, `0 ~ 1`, `Peak detection threshold to trigger jumps, <em>hype</em> pose and notes (cyan marker).`],
      [`<code>Min. peak gap</code>`, `20 ~ 2000 ms`, `Minimum dead time between two consecutive peak triggers.`],
      [`<code>Squash amount</code>`, `0 ~ 60 %`, `Vertical squash amplitude on energy and jump landings.`],
      [`<code>Horizontal link</code>`, `0 ~ 150 %`, `Horizontal widening coupling while squashing (cartoon volume).`],
      [`<code>Spring frequency</code>`, `1 ~ 12 Hz`, `Natural frequency of the harmonic spring (bounce speed).`],
      [`<code>Spring damping</code>`, `1 ~ 40`, `Spring damping (low = jelly-like, high = dry and controlled).`],
      [`<code>Dance speed</code>`, `0.3 ~ 1.5×`, `Overall dance tempo and energy for this pet (0.5× = chill, 1.0× = balanced, 1.5× = energetic).`],
      [`<code>Image size</code>`, `64 ~ 1024 px`, `Sprite display size (also adjustable with <code>Ctrl + Wheel</code>).`],
      [`<code>Opacity</code>`, `6 ~ 100 %`, `Individual pet opacity (applied in Stage and Desktop modes).`],
      [`<code>Timing offset</code>`, `-500 ~ +500 ms`, `Audio timing offset to sync with a Bluetooth speaker / high-latency output.`],
    ],
    globalRows: [
      [`<code>Number of pets</code>`, `1 ~ 6`, `How many mascots dance at once — each pet gets its own tab and frequency band.`],
      [`<code>Frame rate</code>`, `30 ~ 240 fps`, `Global frame rate (30 / 60 / 90 / 120 / 144 / 240 fps).`],
      [`<code>Reset all</code>`, `button`, `Restores all default settings for the current number of pets (chosen sprites are kept) — every pet goes back to the global source.`],
      [`<code>Click-Through</code>`, `ON / OFF`, `Lets clicks pass through the pets in Desktop mode (<code>Ctrl+Alt+C</code>).`],
      [`<code>Topmost</code>`, `ON / OFF`, `Keeps the MusicPet window above other applications (<kbd>P</kbd>).`],
      [`<code>OBS Desktop</code>`, `ON / OFF`, `Makes each pet window visible in OBS Window Capture.`],
      [`<code>Start Desktop</code>`, `ON / OFF`, `Starts MusicPet directly in transparent Desktop mode on next launch.`],
      [`<code>Effects</code>`, `ON / OFF`, `Turns visual effects on / off: equalizer, floor rings and particles (notes, hearts, stars, confetti) — sleepy “zzz” stay visible. Shortcut <kbd>V</kbd>.`],
      [`<code>Walk before sleep</code>`, `ON / OFF`, `Lets every pet take its little left-right stroll before falling asleep when its band is silent (<code>OFF</code>: they stay in place until sleep).`],
      [`<code>Shockwave</code>`, `ON / OFF`, `Shows the beat shockwave (ground ring) under each pet in Desktop Mode when a sound triggers a peak (<code>OFF</code>: no ring on the desktop; Stage is unchanged).`],
      [`<code>Theme</code>`, `list`, `Changes the graphical theme (8 themes: Midnight Lo-Fi, Cyberpunk Neon, Sakura Pastel, Sunset Synthwave, Matcha Forest, Light / Nord, Minimal Dark, Windows 95) — styles Stage, Settings and modals. Shortcut <kbd>M</kbd>.`],
      [`<code>Updates</code>`, `button`, `Checks for and installs updates from GitHub Releases.`],
      [`<code>Version number (header)</code>`, `click`, `Reopens the <strong>What's New</strong> modal (changelog of the current version).`],
      [`<code>♥ Support (header)</code>`, `button`, `Opens ko-fi.com/kynothan in your browser — MusicPet is 100% free, a coffee supports the team. Placed next to the version number.`],
    ],
    buttonRows: [
      [`<code>Mascot: …</code>`, `click`, `Opens the Gallery to pick another mascot for this pet.`],
      [`<code>Source: …</code>`, `button`, `Opens the <strong>Audio Source</strong> picker (Global or Source / Pet mode) to choose this pet's source. Shortcut <kbd>A</kbd>. In Source / Pet mode the picker only lists targeted sources; the Global mode tab at the top of the picker puts every pet back on the global source. As soon as one pet gets a targeted source, pets still on the global source switch to targeted too (pinned to the current global source). From Global mode, opening this picker from a pet card (<code>Source: …</code> or <kbd>A</kbd> in Settings) targets that pet: the app switches to Source/Pet mode and the other pets keep the former global source as a targeted source. Clicking a source applies it and closes the picker (like the Gallery).`],
      [`<code>Flip: ON/OFF</code>`, `ON / OFF · <kbd>F</kbd>`, `Flips this pet's sprite horizontally — handy to orient a character or vary poses. <kbd>F</kbd> shortcut on Stage.`],
      [`<code>Spin: ON/OFF</code>`, `ON / OFF`, `Enables or disables 360° spin-jumps on big drops and clicks for this pet.`],
      [`<code>Reset pet</code>`, `click`, `Restores this pet's audio & physics settings and resets its audio source back to global (sprite and position kept).`],
      [`<code>Bass / Mids / Highs / Full presets</code>`, `click`, `Apply every audio & physics value of the preset to the current pet in one click (size, opacity and position are kept).`],
      [`<code>Voice preset</code>`, `click`, `Ready-made mic / VTubing tuning: 85–4000 Hz, sensitivity 1.3, threshold 0.14, attack 18 ms, release 140 ms, spring 4.6 Hz.`],
      [`<code>? (header)</code>`, `button`, `Opens the help: keyboard shortcuts (Stage &amp; Settings), global hotkeys, mouse &amp; tips. Close with ×, Esc or a click outside.`],
      [`<code>Parameter slider</code>`, `drag`, `Sets that row's value directly; the field also accepts keyboard entry (double-click) and <code>−</code> / <code>+</code> step the value.`],
      [`<code>Band meter</code>`, `drag`, `Drag the gold (Threshold) and cyan (Peak threshold) markers directly on the meter.`],
      [`<code>EQ visualizer (72 bands)</code>`, `drag`, `Drag the left/right cursors (Freq min / Freq max) or the coloured band to move the pet's frequency range.`],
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
      [`<kbd>G</kbd>`, `Open / close the <strong>Gallery (31 mascots)</strong> (Stage or Settings)`],
[`<kbd>A</kbd>`, `Open / close the <strong>Audio Source picker</strong>`],
      [`<kbd>M</kbd>`, `Switch to the next <strong>graphical theme</strong> (8 themes)`],
      [`<kbd>1</kbd> .. <kbd>6</kbd>`, `Select Pet 1 to 6`],
      [`<kbd>←</kbd> / <kbd>→</kbd>`, `Cycle mascots for the selected pet`],
      [`<kbd>R</kbd>`, `Pick a <strong>Random</strong> group (Stage view only)`],
      [`<kbd>F</kbd>`, `Flip horizontally (<strong>Mirror</strong>) the selected pet's sprite`],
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