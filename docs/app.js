// Interactive MusicPet GitHub Pages showcase: live 6-frame spritesheet animator + 31-mascot grid (FR / EN)

const MASCOTS = [
  { key: "neko_beats", name: "Neko Beats" },
  { key: "robo_dj", name: "Robo-DJ" },
  { key: "slime_groove", name: "Slime Groove" },
  { key: "frog_bass", name: "Kero Bass" },
  { key: "ghost_lofi", name: "Boo Lo-Fi" },
  { key: "shiba_funk", name: "Shiba Funk" },
  { key: "axolotl_pop", name: "Axo Pop" },
  { key: "penguin_chill", name: "Pingo Chill" },
  { key: "panda_drum", name: "Pando Drum" },
  { key: "alien_synth", name: "Zorg Synth" },
  { key: "bunny_hop", name: "Mochi Hop" },
  { key: "fox_vinyl", name: "Kitsu Vinyl" },
  { key: "octo_dub", name: "Octo Dub" },
  { key: "duck_disco", name: "Couac Disco" },
  { key: "dino_stomp", name: "Rex Stomp" },
  { key: "owl_night", name: "Hibou Night" },
  { key: "capy_vibe", name: "Capy Vibe" },
  { key: "bee_buzz", name: "Buzzy Beat" },
  { key: "mushroom_jam", name: "Champi Jam" },
  { key: "cactus_rock", name: "Pico Rock" },
  { key: "boba_swing", name: "Boba Swing" },
  { key: "star_spark", name: "Nova Spark" },
  { key: "cassette_retro", name: "K7 Retro" },
  { key: "coin_coin", name: "Coin-Coin" },
  { key: "cat_felix", name: "Félix" },
  { key: "cat_mimi", name: "Mimi" },
  { key: "duck_loulou", name: "Loulou" },
  { key: "duck_daisy", name: "Daisy" },
  { key: "bunny_lino", name: "Lino" },
  { key: "bunny_lily", name: "Lily" },
  { key: "floflo", name: "Floflo" },
];

const FRAME_SIZE = 32;
const spriteImages = {};
let beatPlaying = true;

// Active trio shown in the interactive hero canvas (Bass, Mid, High)
const heroSlots = [
  { key: "slime_groove", name: "Slime Groove", color: "#ff62be", x: 105 },
  { key: "neko_beats", name: "Neko Beats", color: "#ffd85c", x: 270 },
  { key: "robo_dj", name: "Robo-DJ", color: "#68f8ae", x: 435 },
];
let nextSlotReplace = 0;

function loadSprite(key) {
  return new Promise((resolve) => {
    const img = new Image();
    img.onload = () => {
      spriteImages[key] = img;
      resolve(img);
    };
    img.onerror = () => resolve(null);
    img.src = `sprites/${key}.png`;
  });
}

function drawFrame(ctx, img, frameIdx, cx, bottomY, size, scaleX = 1, scaleY = 1, angleRad = 0) {
  if (!img) return;
  const dw = size * scaleX;
  const dh = size * scaleY;
  ctx.save();
  ctx.imageSmoothingEnabled = false;
  ctx.translate(cx, bottomY - dh / 2);
  ctx.rotate(angleRad);
  ctx.drawImage(
    img,
    frameIdx * FRAME_SIZE,
    0,
    FRAME_SIZE,
    FRAME_SIZE,
    -dw / 2,
    -dh / 2,
    dw,
    dh
  );
  ctx.restore();
}

// Build a <tbody> from a localized rows array ([cellHtml, cellHtml, ...])
function buildTableBody(tbodyId, rows) {
  const tbody = document.getElementById(tbodyId);
  if (!tbody) return;
  tbody.innerHTML = "";
  rows.forEach((cells) => {
    const tr = document.createElement("tr");
    cells.forEach((html) => {
      const td = document.createElement("td");
      td.innerHTML = html;
      tr.appendChild(td);
    });
    tbody.appendChild(tr);
  });
}

function renderLocalizedTables() {
  const lang = siteLang();
  const data = I18N[lang] || I18N.fr;
  buildTableBody("settingsTableBody", data.settingsRows);
  buildTableBody("desktopShortcutBody", data.desktopRows);
  buildTableBody("sceneShortcutBody", data.sceneRows);
}

// Build interactive 31-mascot grid
function buildMascotGrid() {
  const grid = document.getElementById("mascotGrid");
  if (!grid) return;

  MASCOTS.forEach((m) => {
    const tile = document.createElement("button");
    tile.type = "button";
    tile.className = "mascot-tile";

    const c = document.createElement("canvas");
    c.width = 64;
    c.height = 64;
    const ctx = c.getContext("2d");

    const nameEl = document.createElement("span");
    nameEl.className = "m-name";
    nameEl.textContent = m.name;

    const tagEl = document.createElement("span");
    tagEl.className = "m-tag";

    tile.append(c, nameEl, tagEl);
    grid.appendChild(tile);

    let hovered = false;
    tile.addEventListener("mouseenter", () => { hovered = true; });
    tile.addEventListener("mouseleave", () => { hovered = false; });
    tile.addEventListener("click", () => {
      const slot = heroSlots[nextSlotReplace];
      slot.key = m.key;
      slot.name = m.name;
      nextSlotReplace = (nextSlotReplace + 1) % 3;
      document.getElementById("heroBassName").textContent = heroSlots[0].name;
      document.getElementById("heroMidName").textContent = heroSlots[1].name;
      document.getElementById("heroHighName").textContent = heroSlots[2].name;
    });

    m._tile = tile;
    m._tagEl = tagEl;
    m._canvas = c;
    m._ctx = ctx;
    m._isHovered = () => hovered;
  });
}

function refreshDynamicTexts() {
  MASCOTS.forEach((m) => {
    if (m._tagEl) m._tagEl.textContent = t(`tag.${m.key}`);
    if (m._tile) m._tile.title = t("mascots.tileTitle", { name: m.name });
  });
  const toggleBtn = document.getElementById("toggleBeatBtn");
  if (toggleBtn) toggleBtn.textContent = beatPlaying ? t("beat.pause") : t("beat.play");
  const cap = document.getElementById("shotCaption");
  if (cap) {
    const activeBtn = document.querySelector(".tab-btn.active");
    if (activeBtn && activeBtn.dataset.capKey) cap.innerHTML = t(activeBtn.dataset.capKey);
  }
}

// Screenshot tab switcher
function initScreenshotTabs() {
  const img = document.getElementById("shotImg");
  const cap = document.getElementById("shotCaption");
  document.querySelectorAll(".tab-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      img.src = btn.dataset.shot;
      cap.innerHTML = t(btn.dataset.capKey);
    });
  });
}

// Live 124 BPM animation loop for Hero Canvas + Hovered Mascot Tiles
function startAnimationLoop() {
  const canvas = document.getElementById("heroCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const brandDot = document.getElementById("brandDot");
  const toggleBtn = document.getElementById("toggleBeatBtn");

  toggleBtn.addEventListener("click", () => {
    beatPlaying = !beatPlaying;
    toggleBtn.textContent = beatPlaying ? t("beat.pause") : t("beat.play");
  });

  canvas.addEventListener("click", () => {
    // Shuffle random trio on canvas click!
    const pool = [...MASCOTS].sort(() => Math.random() - 0.5).slice(0, 3);
    pool.forEach((m, i) => {
      heroSlots[i].key = m.key;
      heroSlots[i].name = m.name;
    });
    document.getElementById("heroBassName").textContent = heroSlots[0].name;
    document.getElementById("heroMidName").textContent = heroSlots[1].name;
    document.getElementById("heroHighName").textContent = heroSlots[2].name;
  });

  let lastQuarter = -1;
  const bpm = 124;
  const beatDur = 60 / bpm;

  function render(ts) {
    const tMs = ts / 1000;
    const beatPos = tMs / beatDur;
    const phase = beatPos % 1;
    const quarter = Math.floor(beatPos);
    const eighth = Math.floor(beatPos * 2);

    if (beatPlaying && quarter !== lastQuarter) {
      lastQuarter = quarter;
      brandDot.classList.add("pulse");
      setTimeout(() => brandDot.classList.remove("pulse"), 110);
    }

    const bassEnv = beatPlaying ? Math.exp(-phase * 6.5) : 0;
    const midEnv = beatPlaying ? (quarter % 2 === 1 ? Math.exp(-phase * 6.0) : 0.25 + 0.18 * Math.sin(tMs * 5)) : 0;
    const highEnv = beatPlaying ? Math.exp(-((beatPos * 2) % 1) * 9.0) * (eighth % 2 === 1 ? 0.95 : 0.35) : 0;
    const envs = [bassEnv, midEnv, highEnv];

    // Clear hero canvas
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    // Draw 24-bar gradient equalizer
    const groundY = 224;
    const bars = 24;
    const barW = 14;
    const gap = 6;
    const startX = (canvas.width - (bars * barW + (bars - 1) * gap)) / 2;
    for (let i = 0; i < bars; i++) {
      const u = i / (bars - 1);
      let val;
      if (u < 0.35) val = bassEnv * (1 - u * 0.7);
      else if (u < 0.68) val = midEnv * (0.65 + 0.35 * Math.sin(tMs * 6 + i));
      else val = highEnv * (0.6 + 0.4 * Math.cos(tMs * 9 + i));
      const h = Math.max(4, val * 96);
      const x = startX + i * (barW + gap);
      ctx.fillStyle = u < 0.35 ? "rgba(255,98,190,0.48)" : (u < 0.68 ? "rgba(255,216,92,0.48)" : "rgba(104,248,174,0.48)");
      ctx.fillRect(x, groundY - h, barW, h);
    }

    // Floor line
    ctx.strokeStyle = "rgba(76, 238, 250, 0.45)";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(20, groundY + 2);
    ctx.lineTo(canvas.width - 20, groundY + 2);
    ctx.stroke();

    // Draw the 3 hero mascots with independent band physics
    heroSlots.forEach((slot, idx) => {
      const e = envs[idx];
      const img = spriteImages[slot.key];
      const hop = beatPlaying ? Math.sin(Math.min(1, e * 1.35) * Math.PI) * (idx === 0 ? 34 : idx === 1 ? 24 : 18) : 0;
      const squashY = beatPlaying ? 1 - e * (idx === 0 ? 0.22 : 0.14) + (hop > 12 ? 0.12 : 0) : 1 + Math.sin(tMs * 2.2 + idx) * 0.03;
      const squashX = 1 / Math.sqrt(Math.max(0.5, squashY));
      const side = (quarter + idx) % 2 === 0 ? 1 : -1;
      const sway = beatPlaying ? side * e * (idx === 1 ? 14 : 7) : 0;
      const angle = beatPlaying ? -side * e * (idx === 1 ? 0.16 : 0.09) : 0;

      // Ground shadow
      ctx.fillStyle = "rgba(6, 6, 16, 0.45)";
      ctx.beginPath();
      ctx.ellipse(slot.x + sway, groundY + 1, 38 * (1 - hop / 140), 7, 0, 0, Math.PI * 2);
      ctx.fill();

      // Pick animation frame (0: idle, 2: sleep, 3: groove_left, 4: groove_right, 5: hype)
      let frameIdx = 0;
      if (!beatPlaying) {
        frameIdx = Math.sin(tMs * 0.8 + idx) > 0.92 ? 1 : 0;
      } else if (e > 0.62) {
        frameIdx = 5;
      } else {
        frameIdx = side < 0 ? 3 : 4;
      }

      drawFrame(ctx, img, frameIdx, slot.x + sway, groundY - hop, 118, squashX, squashY, angle);
    });

    // Render all 31 mascot gallery tiles (animate groove/hype when hovered!)
    MASCOTS.forEach((m, idx) => {
      if (!m._ctx) return;
      const gctx = m._ctx;
      gctx.clearRect(0, 0, 64, 64);
      const hov = m._isHovered();
      const frame = hov ? (quarter % 2 === 0 ? 5 : (eighth % 2 === 0 ? 3 : 4)) : 0;
      const bounce = hov ? Math.abs(Math.sin(tMs * 10)) * 6 : 0;
      drawFrame(gctx, spriteImages[m.key], frame, 32, 60 - bounce, 54, 1, 1, 0);
    });

    requestAnimationFrame(render);
  }

  requestAnimationFrame(render);
}

initLanguageSwitch();
renderLocalizedTables();
refreshDynamicTexts();
window.addEventListener("musicpet:lang", () => {
  renderLocalizedTables();
  refreshDynamicTexts();
});

Promise.all(MASCOTS.map((m) => loadSprite(m.key))).then(() => {
  buildMascotGrid();
  initScreenshotTabs();
  refreshDynamicTexts();
  startAnimationLoop();
});
