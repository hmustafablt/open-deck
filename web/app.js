const ICONS = {
  youtube: `<svg viewBox="0 0 64 64"><rect x="4" y="13" width="56" height="38" rx="11" fill="#FF0033"/><polygon points="26,22 26,42 44,32" fill="#FFFFFF"/></svg>`,
  bein: `<svg viewBox="0 0 120 64"><rect x="4" y="10" width="112" height="44" rx="12" fill="#2E1065" stroke="#E9D5FF" stroke-width="2.5"/><text x="60" y="34" text-anchor="middle" fill="#FFFFFF" font-family="Arial Black,Segoe UI,sans-serif" font-weight="900" font-size="24">beIN</text><rect x="22" y="40" width="76" height="5" rx="2.5" fill="#C084FC"/><circle cx="105" cy="18" r="4" fill="#F0ABFC"/></svg>`,
  chrome: `<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="26" fill="#FFFFFF"/><path d="M32 6 A26 26 0 0 1 54.5 19 L32 19 A13 13 0 0 0 20.7 25.5 L12.3 11 A26 26 0 0 1 32 6 Z" fill="#EA4335"/><path d="M54.5 19 A26 26 0 0 1 32 58 L43.3 38.5 A13 13 0 0 0 43.3 25.5 L32 19 Z" fill="#FBBC05"/><path d="M32 58 A26 26 0 0 1 12.3 11 L20.7 25.5 A13 13 0 0 0 32 45 L43.3 38.5 Z" fill="#34A853"/><circle cx="32" cy="32" r="13" fill="#FFFFFF"/><circle cx="32" cy="32" r="10.2" fill="#4285F4"/></svg>`,
  explorer: `<svg viewBox="0 0 64 64"><path d="M8 16a5 5 0 0 1 5-5h14l5 6h19a5 5 0 0 1 5 5v26a5 5 0 0 1-5 5H13a5 5 0 0 1-5-5V16z" fill="#D99B00"/><path d="M8 22h48v26a5 5 0 0 1-5 5H13a5 5 0 0 1-5-5V22z" fill="#FFCB3B"/><rect x="20" y="39" width="24" height="7" rx="3.5" fill="#0078D4"/></svg>`,
  settings: `<svg viewBox="0 0 24 24" fill="#CBD5E1"><path d="M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.07-.94l2.03-1.58a.49.49 0 0 0 .12-.61l-1.92-3.32a.488.488 0 0 0-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54a.484.484 0 0 0-.48-.41h-3.84c-.24 0-.43.17-.47.41l-.36 2.54c-.59.24-1.13.57-1.62.94l-2.39-.96c-.22-.08-.47 0-.59.22L2.74 8.87c-.12.21-.08.47.12.61l2.03 1.58c-.05.3-.09.63-.09.94s.02.64.07.94l-2.03 1.58a.49.49 0 0 0-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .44-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32c.12-.22.07-.47-.12-.61l-2.01-1.58zM12 15.6A3.6 3.6 0 1 1 15.6 12 3.6 3.6 0 0 1 12 15.6z"/></svg>`,
  xbox: `<svg viewBox="0 0 24 24" fill="#FFFFFF"><path d="M12 2a10 10 0 0 0-5.4 1.59c1.98.68 3.92 1.9 5.4 3.25 1.48-1.35 3.42-2.57 5.4-3.25A10 10 0 0 0 12 2zm7.07 2.94c-1.78 1.15-3.43 2.68-4.72 4.38 2.42 2.46 4.46 5.56 4.89 8.7A9.96 9.96 0 0 0 22 12a9.95 9.95 0 0 0-2.93-7.06zM4.93 4.94A9.95 9.95 0 0 0 2 12c0 2.34.81 4.49 2.16 6.19.43-3.14 2.47-6.24 4.89-8.7-1.29-1.7-2.94-3.23-4.72-4.38zM12 11.42c-2.75 2.24-5.27 5.38-5.94 8.43A9.94 9.94 0 0 0 12 22a9.94 9.94 0 0 0 5.94-2.15c-.67-3.05-3.19-6.19-5.94-8.43z"/></svg>`,
  eaplay: `<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="25" fill="none" stroke="#FF4747" stroke-width="3.5"/><text x="32" y="38" text-anchor="middle" fill="#FFFFFF" font-family="Arial Black,Segoe UI,sans-serif" font-weight="900" font-size="20">EA</text></svg>`,
  mic_on: `<svg viewBox="0 0 24 24" fill="none" stroke="#30D158" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="2" width="6" height="12" rx="3" fill="#30D158"/><path d="M5 10v2a7 7 0 0 0 14 0v-2"/><line x1="12" y1="19" x2="12" y2="22"/><line x1="8" y1="22" x2="16" y2="22"/></svg>`,
  mic_off: `<svg viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="2" width="6" height="12" rx="3" fill="#FFFFFF" opacity="0.28"/><path d="M9 9V5a3 3 0 0 1 6 0v5"/><path d="M5 10v2a7 7 0 0 0 11.9 5"/><line x1="12" y1="19" x2="12" y2="22"/><line x1="8" y1="22" x2="16" y2="22"/><line x1="3" y1="3" x2="21" y2="21" stroke="#FFFFFF" stroke-width="2.6"/></svg>`,
  output_headphones: `<svg viewBox="0 0 24 24" fill="none" stroke="#38BDF8" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 14v-2a9 9 0 0 1 18 0v2"/><rect x="2" y="13" width="4" height="7" rx="2" fill="#38BDF8"/><rect x="18" y="13" width="4" height="7" rx="2" fill="#38BDF8"/></svg>`,
  output_speaker: `<svg viewBox="0 0 24 24" fill="none" stroke="#60A5FA" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5" fill="#60A5FA"/><path d="M15.5 8.5a5 5 0 0 1 0 7"/><path d="M19 5a10 10 0 0 1 0 14"/></svg>`,
  output_monitor: `<svg viewBox="0 0 24 24" fill="none" stroke="#A78BFA" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>`,
  default: `<svg viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2.5"><rect x="4" y="4" width="16" height="16" rx="4"/></svg>`
};

const MEDIA_SVGS = {
  note: `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M9 18V5l12-2v13"/><circle cx="6" cy="18" r="3"/><circle cx="18" cy="16" r="3"/></svg>`,
  prev: `<svg viewBox="0 0 24 24" fill="currentColor"><rect x="4" y="5" width="3" height="14" rx="1"/><polygon points="20 5 9.5 12 20 19 20 5"/></svg>`,
  play: `<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="6 4 20 12 6 20 6 4"/></svg>`,
  pause: `<svg viewBox="0 0 24 24" fill="currentColor"><rect x="5.5" y="4.5" width="4.5" height="15" rx="1.5"/><rect x="14" y="4.5" width="4.5" height="15" rx="1.5"/></svg>`,
  next: `<svg viewBox="0 0 24 24" fill="currentColor"><polygon points="4 5 14.5 12 4 19 4 5"/><rect x="17" y="5" width="3" height="14" rx="1"/></svg>`
};

const statusDot = document.getElementById("statusDot");
const statusText = document.getElementById("statusText");
const appTitle = document.getElementById("appTitle");
const buttonGrid = document.getElementById("buttonGrid");
const pageBar = document.getElementById("pageBar");
const toastEl = document.getElementById("toast");

const brightnessSlider = document.getElementById("brightnessSlider");
const brightnessFill = document.getElementById("brightnessFill");
const brightnessValue = document.getElementById("brightnessValue");

const volumeSlider = document.getElementById("volumeSlider");
const volumeFill = document.getElementById("volumeFill");
const volumeValue = document.getElementById("volumeValue");

let ws = null;
let reconnectTimer = null;
let toastTimer = null;
let deckPages = [];
let activePageId = localStorage.getItem("opendeck_active_page") || null;
let latestSystemState = null;
let latestMedia = null;
let latestMediaAt = 0;
let isSeeking = false;
let seekLockUntil = 0;

const sliderLock = {
  volume: { dragging: false, lockUntil: 0, lastSentAt: 0, pendingTimer: null, lastValue: null },
  brightness: { dragging: false, lockUntil: 0, lastSentAt: 0, pendingTimer: null, lastValue: null }
};

const cpuHistory = Array(24).fill(0);
const netDownHistory = Array(24).fill(0);

function updateClock() {
  document.getElementById("clock").textContent = new Date().toLocaleTimeString("tr-TR", {
    hour: "2-digit",
    minute: "2-digit"
  });
}
updateClock();
setInterval(updateClock, 10000);

function showToast(msg) {
  if (!msg) return;
  toastEl.textContent = msg;
  toastEl.classList.add("show");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove("show"), 1800);
}

function setStatus(state, text) {
  statusDot.className = "status-dot " + state;
  statusText.textContent = text;
}

function sendWS(payload) {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.send(JSON.stringify(payload));
  } else {
    showToast("Sunucu bağlantısı yok");
  }
}

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    const isTasks = btn.dataset.tab === "tasks";
    document.getElementById("deckView").classList.toggle("hidden", isTasks);
    document.getElementById("tasksView").classList.toggle("hidden", !isTasks);
    if (isTasks) sendWS({ type: "get_processes" });
  });
});

document.getElementById("refreshProcsBtn").addEventListener("click", () => {
  sendWS({ type: "get_processes" });
});

function drawLineChart(canvasId, series, color) {
  const canvas = document.getElementById(canvasId);
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const w = canvas.width = canvas.clientWidth || 160;
  const h = canvas.height = 54;
  ctx.clearRect(0, 0, w, h);

  const maxVal = Math.max(100, ...series);
  ctx.strokeStyle = color;
  ctx.lineWidth = 2.2;
  ctx.beginPath();
  series.forEach((v, idx) => {
    const x = (idx / Math.max(1, series.length - 1)) * w;
    const y = h - (Math.min(v, maxVal) / maxVal) * (h - 8) - 4;
    if (idx === 0) ctx.moveTo(x, y);
    else ctx.lineTo(x, y);
  });
  ctx.stroke();
}

function applySysStats(m) {
  if (!m) return;
  document.getElementById("cpuVal").textContent = `${m.cpu_percent}%`;
  document.getElementById("ramVal").textContent = `${m.ram_percent}%`;
  document.getElementById("ramSub").textContent = `${m.ram_used_gb} / ${m.ram_total_gb} GB`;
  document.getElementById("ramBar").style.width = `${m.ram_percent}%`;
  document.getElementById("netVal").textContent = `↓ ${m.net_down_mbps} / ↑ ${m.net_up_mbps} Mbps`;

  const gpuCard = document.getElementById("gpuCard");
  if (typeof m.gpu_temp_c === "number") {
    gpuCard.classList.remove("hidden");
    document.getElementById("gpuVal").textContent = `${m.gpu_temp_c} °C`;
  } else {
    gpuCard.classList.add("hidden");
  }

  cpuHistory.push(m.cpu_percent || 0);
  cpuHistory.shift();
  netDownHistory.push(m.net_down_mbps || 0);
  netDownHistory.shift();

  drawLineChart("cpuChart", cpuHistory, "#0a84ff");
  drawLineChart("netChart", netDownHistory, "#30d158");
}

function renderProcesses(list) {
  const container = document.getElementById("processList");
  container.innerHTML = "";
  (list || []).forEach((p) => {
    const row = document.createElement("div");
    row.className = "proc-row";
    row.innerHTML = `
      <div class="proc-info">
        <div class="proc-name">${p.name}</div>
        <div class="proc-meta">PID ${p.pid} • RAM ${p.ram_percent}% • CPU ${p.cpu_percent}%</div>
      </div>
      <button class="kill-btn" data-pid="${p.pid}">Sonlandır</button>
    `;
    row.querySelector(".kill-btn").addEventListener("click", () => {
      sendWS({ type: "kill_process", pid: p.pid });
    });
    container.appendChild(row);
  });
}

function formatTime(sec) {
  const s = Math.max(0, Math.floor(Number(sec) || 0));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const r = s % 60;
  if (h > 0) return `${h}:${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
  return `${m}:${String(r).padStart(2, "0")}`;
}

function getEstimatedPosition() {
  if (!latestMedia) return 0;
  let pos = Number(latestMedia.position || 0);
  if (latestMedia.playing && latestMediaAt) {
    pos += (Date.now() - latestMediaAt) / 1000;
  }
  const dur = Number(latestMedia.duration || 0);
  if (dur > 0) pos = Math.min(pos, dur);
  return Math.max(0, pos);
}

function updateProgressUI(posOverride = null) {
  const fill = document.getElementById("mediaSeekFill");
  const curEl = document.getElementById("mediaTimeCur");
  const endEl = document.getElementById("mediaTimeEnd");
  if (!fill || !curEl || !endEl) return;

  const dur = Number(latestMedia?.duration || 0);
  const pos = posOverride !== null ? posOverride : getEstimatedPosition();
  curEl.textContent = formatTime(pos);
  endEl.textContent = dur > 0 ? formatTime(dur) : "0:00";
  const pct = dur > 0 ? Math.max(0, Math.min(100, (pos / dur) * 100)) : 0;
  fill.style.width = `${pct}%`;
}

setInterval(() => {
  if (!isSeeking && latestMedia?.playing) {
    updateProgressUI();
  }
}, 500);

function performSeek(targetSec) {
  const dur = Number(latestMedia?.duration || 0);
  let clamped = Math.max(0, Number(targetSec) || 0);
  if (dur > 0) clamped = Math.min(clamped, dur);

  if (!latestMedia) {
    latestMedia = { active: true, playing: true, title: "", artist: "", position: clamped, duration: dur };
  } else {
    latestMedia.position = clamped;
    latestMedia.active = true;
  }
  latestMediaAt = Date.now();
  seekLockUntil = Date.now() + 700;
  updateProgressUI(clamped);
  sendWS({ type: "media_seek", position: clamped });
}

function createMediaWidget() {
  const widget = document.createElement("div");
  widget.className = "media-widget";
  widget.id = "mediaWidget";
  widget.innerHTML = `
    <div class="media-cover">
      <img id="mediaArtImg" alt="Medya" referrerpolicy="no-referrer" />
      <div class="media-placeholder">${MEDIA_SVGS.note}</div>
      <div class="media-scrim"></div>
    </div>
    <div class="media-header">
      <div class="media-badge" id="mediaStatusLabel">MEDYA YOK</div>
    </div>
    <div class="media-footer">
      <div class="media-title" id="mediaTitle">Şu an çalan yok</div>
      <div class="media-artist" id="mediaArtist">YouTube, Spotify vb.</div>
      <div class="media-progress-row">
        <span class="media-time" id="mediaTimeCur">0:00</span>
        <div class="media-seekbar" id="mediaSeekbar">
          <div class="media-seekbar-track">
            <div class="media-seekbar-fill" id="mediaSeekFill"></div>
          </div>
        </div>
        <span class="media-time end" id="mediaTimeEnd">0:00</span>
      </div>
      <div class="media-controls">
        <button class="media-ctrl-btn" data-media="prevtrack">${MEDIA_SVGS.prev}</button>
        <button class="media-ctrl-btn" data-skip="-10">-10</button>
        <button class="media-ctrl-btn primary" id="mediaPlayBtn" data-media="playpause">${MEDIA_SVGS.play}</button>
        <button class="media-ctrl-btn" data-skip="10">+10</button>
        <button class="media-ctrl-btn" data-media="nexttrack">${MEDIA_SVGS.next}</button>
      </div>
    </div>
  `;

  widget.querySelectorAll("[data-media]").forEach((b) => {
    b.addEventListener("click", () => {
      if (navigator.vibrate) navigator.vibrate(15);
      const action = b.dataset.media;
      if (action === "playpause") {
        if (!latestMedia) {
          latestMedia = { active: true, playing: true, title: "", artist: "", position: 0, duration: 0 };
        } else {
          latestMedia.playing = !latestMedia.playing;
          latestMedia.active = true;
        }
        latestMediaAt = Date.now();
        applyMediaState(latestMedia);
      }
      sendWS({ type: "media_control", action });
    });
  });

  widget.querySelectorAll("[data-skip]").forEach((b) => {
    b.addEventListener("click", () => {
      if (navigator.vibrate) navigator.vibrate(15);
      const delta = Number(b.dataset.skip);
      performSeek(getEstimatedPosition() + delta);
      showToast(delta > 0 ? "+10 sn" : "-10 sn");
    });
  });

  const seekbar = widget.querySelector("#mediaSeekbar");
  let pendingSec = 0;

  function calcSeekSec(clientX) {
    const dur = Number(latestMedia?.duration || 0);
    if (dur <= 0) return 0;
    const rect = seekbar.getBoundingClientRect();
    const ratio = Math.max(0, Math.min(1, (clientX - rect.left) / rect.width));
    return ratio * dur;
  }

  seekbar.addEventListener("pointerdown", (e) => {
    if (!Number(latestMedia?.duration || 0)) return;
    e.preventDefault();
    seekbar.setPointerCapture(e.pointerId);
    isSeeking = true;
    pendingSec = calcSeekSec(e.clientX);
    updateProgressUI(pendingSec);
  });

  seekbar.addEventListener("pointermove", (e) => {
    if (!isSeeking) return;
    pendingSec = calcSeekSec(e.clientX);
    updateProgressUI(pendingSec);
  });

  function finishSeek() {
    if (!isSeeking) return;
    isSeeking = false;
    performSeek(pendingSec);
  }

  seekbar.addEventListener("pointerup", finishSeek);
  seekbar.addEventListener("pointercancel", finishSeek);

  return widget;
}

function applyMediaState(info) {
  if (!info) return;

  const isSameTrack =
    info.title === latestMedia?.title && info.artist === latestMedia?.artist;

  if (isSameTrack && Date.now() < seekLockUntil && latestMedia) {
    info.position = getEstimatedPosition();
  }

  latestMedia = info;
  latestMediaAt = Date.now();

  const widget = document.getElementById("mediaWidget");
  if (!widget) return;

  const img = document.getElementById("mediaArtImg");
  const titleEl = document.getElementById("mediaTitle");
  const artistEl = document.getElementById("mediaArtist");
  const statusEl = document.getElementById("mediaStatusLabel");
  const playBtn = document.getElementById("mediaPlayBtn");

  titleEl.textContent = info.title || "Şu an çalan yok";
  artistEl.textContent = info.artist || "YouTube, Spotify vb.";
  statusEl.textContent = info.playing ? "ÇALIYOR" : (info.active ? "DURAKLATILDI" : "MEDYA YOK");
  widget.classList.toggle("is-playing", Boolean(info.playing));
  playBtn.innerHTML = info.playing ? MEDIA_SVGS.pause : MEDIA_SVGS.play;

  if (info.thumbnail) {
    img.src = info.thumbnail;
    widget.classList.add("has-art");
  } else {
    img.removeAttribute("src");
    widget.classList.remove("has-art");
  }

  if (!isSeeking) updateProgressUI();
}

function getAudioOutputIcon(name) {
  const lower = String(name || "").toLowerCase();
  if (/(head|kulakl|arctis|sonar|buds|airpod|ear|gaming|chat|hyperx|logitech|razer)/.test(lower)) {
    return ICONS.output_headphones;
  }
  if (/(hdmi|display|monitor|lenovo|nvidia|amd|lg|samsung|dell|asus|msi|aoc|viewsonic)/.test(lower)) {
    return ICONS.output_monitor;
  }
  return ICONS.output_speaker;
}

function formatShortOutputName(name) {
  const raw = String(name || "").trim();
  if (!raw) return "Ses Çıkışı";
  const beforeParen = raw.split("(")[0].trim();
  return beforeParen || raw;
}

function normalizePages(config) {
  if (Array.isArray(config?.pages) && config.pages.length > 0) {
    return config.pages;
  }
  return [
    {
      id: "home",
      name: "Ana Ekran",
      show_media: true,
      buttons: config?.buttons || []
    }
  ];
}

function renderPageBar() {
  if (!pageBar) return;
  pageBar.innerHTML = "";
  pageBar.classList.toggle("hidden", deckPages.length <= 1);

  deckPages.forEach((page) => {
    const pill = document.createElement("button");
    pill.className = "page-pill" + (page.id === activePageId ? " active" : "");
    pill.textContent = page.name || page.id;
    pill.addEventListener("click", () => {
      if (navigator.vibrate) navigator.vibrate(10);
      if (activePageId === page.id) return;
      activePageId = page.id;
      localStorage.setItem("opendeck_active_page", activePageId);
      renderPageBar();
      renderActivePage();
    });
    pageBar.appendChild(pill);
  });
}

function renderActivePage() {
  if (!deckPages.length) return;
  let pageIndex = deckPages.findIndex((p) => p.id === activePageId);
  if (pageIndex === -1) {
    pageIndex = 0;
    activePageId = deckPages[0].id;
    localStorage.setItem("opendeck_active_page", activePageId);
  }

  const page = deckPages[pageIndex];
  const showMedia = page.show_media !== undefined ? Boolean(page.show_media) : pageIndex === 0;
  const maxButtons = showMedia ? 21 : 25;
  const pageButtons = (page.buttons || []).slice(0, maxButtons);

  buttonGrid.innerHTML = "";

  pageButtons.forEach((btn) => {
    const el = document.createElement("button");
    el.className = "deck-btn";
    el.dataset.id = btn.id;
    el.dataset.type = btn.type || "";
    el.style.setProperty("--btn-color", btn.color || "#161A24");

    const isUrl = typeof btn.icon === "string" && /^https?:\/\//i.test(btn.icon);
    const isLocalFile = typeof btn.icon === "string" && /\.(png|jpe?g|webp|svg)(\?.*)?$/i.test(btn.icon);

    let iconMarkup = ICONS[btn.icon] || ICONS.default;
    if (isUrl || isLocalFile) {
      const src = isUrl ? btn.icon : `/static/icons/${btn.icon.replace(/^\/+/, "")}`;
      const fitClass = btn.icon_fit === "cover" ? "img-cover" : "img-contain";
      iconMarkup = `<img class="${fitClass}" src="${src}" alt="${btn.label}" referrerpolicy="no-referrer" />`;
    }

    el.innerHTML = `
      <div class="btn-icon-badge">${iconMarkup}</div>
      <span class="btn-label">${btn.label}</span>
    `;

    el.addEventListener("click", () => {
      if (navigator.vibrate) navigator.vibrate(15);
      el.classList.add("pressed");
      setTimeout(() => el.classList.remove("pressed"), 140);
      if (btn.type === "media") {
        sendWS({ type: "media_control", action: btn.value });
        showToast(btn.label);
      } else if (btn.type === "mic_mute" || btn.type === "audio_output_cycle") {
        sendWS({ type: "press", id: btn.id, page_id: page.id });
      } else {
        sendWS({ type: "press", id: btn.id, page_id: page.id });
        showToast(btn.label);
      }
    });

    buttonGrid.appendChild(el);
  });

  const emptyCount = maxButtons - pageButtons.length;
  for (let i = 0; i < emptyCount; i++) {
    const emptySlot = document.createElement("div");
    emptySlot.className = "deck-slot-empty";
    buttonGrid.appendChild(emptySlot);
  }

  if (showMedia) {
    buttonGrid.appendChild(createMediaWidget());
    if (latestMedia) applyMediaState(latestMedia);
  }

  if (latestSystemState) applySystemState(latestSystemState);
}

function applySystemState(state) {
  if (!state) return;
  latestSystemState = state;
  const now = Date.now();
  if (typeof state.volume === "number" && !sliderLock.volume.dragging && now > sliderLock.volume.lockUntil) {
    volumeFill.style.height = `${state.volume}%`;
    volumeValue.textContent = `${state.volume}%`;
  }
  if (typeof state.brightness === "number" && !sliderLock.brightness.dragging && now > sliderLock.brightness.lockUntil) {
    brightnessFill.style.height = `${state.brightness}%`;
    brightnessValue.textContent = `${state.brightness}%`;
  }
  document.querySelectorAll('.deck-btn[data-type="mute_toggle"]').forEach((muteBtn) => {
    muteBtn.classList.toggle("is-active", Boolean(state.muted));
  });
  if (typeof state.mic_muted === "boolean") {
    document.querySelectorAll('.deck-btn[data-type="mic_mute"]').forEach((micBtn) => {
      micBtn.classList.toggle("mic-muted", state.mic_muted);
      const badge = micBtn.querySelector(".btn-icon-badge");
      const label = micBtn.querySelector(".btn-label");
      if (badge) {
        badge.innerHTML = state.mic_muted ? ICONS.mic_off : ICONS.mic_on;
      }
      if (label) {
        label.textContent = state.mic_muted ? "Mikrofon Kapalı" : "Mikrofon Açık";
      }
    });
  }
  if (typeof state.audio_output === "string") {
    document.querySelectorAll('.deck-btn[data-type="audio_output_cycle"]').forEach((outBtn) => {
      const badge = outBtn.querySelector(".btn-icon-badge");
      const label = outBtn.querySelector(".btn-label");
      if (badge) {
        badge.innerHTML = getAudioOutputIcon(state.audio_output);
      }
      if (label) {
        label.textContent = formatShortOutputName(state.audio_output);
      }
    });
  }
}

function setupSlider(sliderEl, type) {
  const lock = sliderLock[type];

  function dispatchValue(val, force) {
    clearTimeout(lock.pendingTimer);
    const now = Date.now();
    if (force || now - lock.lastSentAt >= 45) {
      lock.lastSentAt = now;
      sendWS({ type: `set_${type}`, value: val });
    } else {
      lock.pendingTimer = setTimeout(() => {
        lock.lastSentAt = Date.now();
        sendWS({ type: `set_${type}`, value: lock.lastValue });
      }, 45);
    }
  }

  function updateFromY(clientY, forceSend) {
    const rect = sliderEl.getBoundingClientRect();
    const ratio = (rect.bottom - clientY) / rect.height;
    const val = Math.round(Math.max(0, Math.min(100, ratio * 100)));
    lock.lastValue = val;
    if (type === "volume") {
      volumeFill.style.height = `${val}%`;
      volumeValue.textContent = `${val}%`;
    } else {
      brightnessFill.style.height = `${val}%`;
      brightnessValue.textContent = `${val}%`;
    }
    dispatchValue(val, forceSend);
  }

  function endDrag() {
    if (!lock.dragging) return;
    lock.dragging = false;
    lock.lockUntil = Date.now() + 300;
    if (lock.lastValue !== null) {
      dispatchValue(lock.lastValue, true);
    }
  }

  sliderEl.addEventListener("pointerdown", (e) => {
    e.preventDefault();
    sliderEl.setPointerCapture(e.pointerId);
    lock.dragging = true;
    updateFromY(e.clientY, true);
  });
  sliderEl.addEventListener("pointermove", (e) => {
    if (lock.dragging) updateFromY(e.clientY, false);
  });
  sliderEl.addEventListener("pointerup", endDrag);
  sliderEl.addEventListener("pointercancel", endDrag);
}

setupSlider(brightnessSlider, "brightness");
setupSlider(volumeSlider, "volume");

function connectWS() {
  const proto = location.protocol === "https:" ? "wss" : "ws";
  ws = new WebSocket(`${proto}://${location.host}/ws`);
  setStatus("", "Bağlanıyor...");

  ws.onopen = () => setStatus("connected", "PC Bağlı");

  ws.onmessage = (ev) => {
    const data = JSON.parse(ev.data);
    if (data.type === "init") {
      if (data.config?.app_name) appTitle.textContent = data.config.app_name;
      if (data.media) latestMedia = data.media;
      if (data.state) latestSystemState = data.state;
      deckPages = normalizePages(data.config);
      renderPageBar();
      renderActivePage();
      applySystemState(data.state);
      applyMediaState(data.media);
      applySysStats(data.metrics);
    } else if (data.type === "state") {
      applySystemState(data.state);
      if (data.toast) showToast(data.toast);
    } else if (data.type === "media") {
      applyMediaState(data.media);
    } else if (data.type === "sys_stats") {
      applySysStats(data.metrics);
      if (data.state) applySystemState(data.state);
      if (data.media && !isSeeking) applyMediaState(data.media);
    } else if (data.type === "processes") {
      renderProcesses(data.processes);
      if (data.kill_result?.message) showToast(data.kill_result.message);
    }
  };

  ws.onclose = () => {
    setStatus("offline", "Bağlantı koptu...");
    clearTimeout(reconnectTimer);
    reconnectTimer = setTimeout(connectWS, 2000);
  };

  ws.onerror = () => ws.close();
}

document.getElementById("syncBtn").addEventListener("click", () => {
  sendWS({ type: "sync" });
  showToast("Senkronize edildi");
});

document.getElementById("fullscreenBtn").addEventListener("click", () => {
  if (!document.fullscreenElement) document.documentElement.requestFullscreen?.().catch(() => {});
  else document.exitFullscreen?.();
});

connectWS();