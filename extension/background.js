const WS_URL = "ws://127.0.0.1:8000/ws/extension";

let ws = null;
let reconnectTimer = null;
let activeTabId = null;
const tabStates = new Map();

function connectWS() {
  if (ws && (ws.readyState === WebSocket.OPEN || ws.readyState === WebSocket.CONNECTING)) {
    return;
  }

  try {
    ws = new WebSocket(WS_URL);
  } catch (_) {
    scheduleReconnect();
    return;
  }

  ws.onopen = () => {
    pushActiveState(true);
  };

  ws.onmessage = (event) => {
    let msg;
    try {
      msg = JSON.parse(event.data);
    } catch (_) {
      return;
    }

    if (msg.type === "cmd") {
      const targetTab = pickBestTabId();
      if (targetTab !== null) {
        chrome.tabs.sendMessage(targetTab, msg, () => {
          void chrome.runtime.lastError;
        });
      }
    }
  };

  ws.onclose = () => {
    ws = null;
    scheduleReconnect();
  };

  ws.onerror = () => {
    try {
      ws?.close();
    } catch (_) {}
  };
}

function scheduleReconnect() {
  clearTimeout(reconnectTimer);
  if (tabStates.size === 0) return;
  reconnectTimer = setTimeout(connectWS, 3000);
}

function pickBestTabId() {
  let bestPlaying = null;
  let bestPlayingTime = -1;
  let bestAny = null;
  let bestAnyTime = -1;

  for (const [tabId, entry] of tabStates.entries()) {
    if (!entry.data?.active) continue;
    if (entry.data.playing && entry.updatedAt > bestPlayingTime) {
      bestPlaying = tabId;
      bestPlayingTime = entry.updatedAt;
    }
    if (entry.updatedAt > bestAnyTime) {
      bestAny = tabId;
      bestAnyTime = entry.updatedAt;
    }
  }

  if (bestPlaying !== null) return bestPlaying;
  if (activeTabId !== null && tabStates.has(activeTabId)) return activeTabId;
  return bestAny;
}

function pushActiveState(force = false) {
  if (!ws || ws.readyState !== WebSocket.OPEN) return;

  const targetTab = pickBestTabId();
  activeTabId = targetTab;

  if (targetTab === null) {
    ws.send(JSON.stringify({ type: "yt_closed" }));
    return;
  }

  const entry = tabStates.get(targetTab);
  if (entry?.data) {
    ws.send(JSON.stringify({
      type: "yt_state",
      force: Boolean(force),
      data: entry.data
    }));
  }
}

chrome.runtime.onMessage.addListener((msg, sender) => {
  const tabId = sender.tab?.id;
  if (tabId === undefined) return;

  if (msg.type === "yt_state") {
    if (msg.data?.active) {
      tabStates.set(tabId, { data: msg.data, updatedAt: Date.now() });
      if (msg.data.playing || activeTabId === null) {
        activeTabId = tabId;
      }
      connectWS();
      pushActiveState(Boolean(msg.force));
    } else {
      tabStates.delete(tabId);
      if (activeTabId === tabId) activeTabId = null;
      pushActiveState(true);
    }
  }
});

chrome.tabs.onRemoved.addListener((tabId) => {
  if (tabStates.delete(tabId)) {
    if (activeTabId === tabId) activeTabId = null;
    pushActiveState(true);
  }
});

connectWS();