(function () {
  function getVideo() {
    const videos = Array.from(document.querySelectorAll("video"));
    if (!videos.length) return null;
    return (
      videos.find((v) => !v.paused && v.readyState > 0) ||
      videos.find((v) => v.readyState > 0 && isFinite(v.duration) && v.duration > 0) ||
      videos[0]
    );
  }

  function extractVideoId() {
    const url = new URL(location.href);
    const vParam = url.searchParams.get("v");
    if (vParam) return vParam;

    const shortsMatch = location.pathname.match(/\/shorts\/([a-zA-Z0-9_-]{11})/);
    if (shortsMatch) return shortsMatch[1];

    const titleLink = document.querySelector("a.ytp-title-link[href*='v=']");
    if (titleLink) {
      try {
        return new URL(titleLink.href).searchParams.get("v");
      } catch (_) {}
    }
    return null;
  }

  function readState() {
    const video = getVideo();
    if (!video || !isFinite(video.duration) || video.duration <= 0) {
      return { active: false };
    }

    const isYTMusic = location.hostname === "music.youtube.com";
    let title = "";
    let artist = "";
    let thumbnailUrl = "";

    if (isYTMusic) {
      title = document.querySelector("ytmusic-player-bar .title")?.textContent?.trim() || "";
      artist = document.querySelector("ytmusic-player-bar .byline")?.textContent?.trim() || "YouTube Music";
      const imgSrc = document.querySelector("ytmusic-player-bar img.image")?.src || "";
      if (imgSrc) {
        thumbnailUrl = imgSrc.replace(/w\d+-h\d+/i, "w544-h544");
      }
    } else {
      title =
        document.querySelector("h1.ytd-watch-metadata yt-formatted-string")?.textContent?.trim() ||
        document.querySelector("#title h1 yt-formatted-string")?.textContent?.trim() ||
        document.querySelector("ytd-reel-video-renderer[is-active] h2")?.textContent?.trim() ||
        document.title.replace(/^\(\d+\)\s*/, "").replace(/\s*-\s*YouTube$/, "").trim();

      artist =
        document.querySelector("#owner #channel-name a")?.textContent?.trim() ||
        document.querySelector("ytd-watch-metadata ytd-channel-name a")?.textContent?.trim() ||
        "YouTube";
    }

    if (!title) return { active: false };

    return {
      active: true,
      title,
      artist,
      playing: !video.paused && !video.ended,
      position: Number(video.currentTime.toFixed(2)),
      duration: Number(video.duration.toFixed(2)),
      video_id: extractVideoId(),
      thumbnail_url: thumbnailUrl
    };
  }

  function sendState(force = false) {
    try {
      chrome.runtime.sendMessage({ type: "yt_state", force, data: readState() }, () => {
        void chrome.runtime.lastError;
      });
    } catch (_) {}
  }

  let hookedVideo = null;
  function hookVideoEvents() {
    const video = getVideo();
    if (!video || video === hookedVideo) return;
    hookedVideo = video;
    ["play", "pause", "seeked", "loadedmetadata", "durationchange"].forEach((evt) => {
      video.addEventListener(evt, () => sendState(true));
    });
  }

  chrome.runtime.onMessage.addListener((msg) => {
    if (msg.type !== "cmd") return;
    const video = getVideo();
    if (!video) return;

    const action = msg.action;
    if (action === "seek") {
      const target = Math.max(0, Math.min(video.duration || 0, Number(msg.position) || 0));
      video.currentTime = target;
      sendState(true);
    } else if (action === "seek_rel") {
      const delta = Number(msg.delta) || 0;
      const target = Math.max(0, Math.min(video.duration || 0, video.currentTime + delta));
      video.currentTime = target;
      sendState(true);
    } else if (action === "playpause") {
      if (video.paused) {
        video.play().catch(() => {});
      } else {
        video.pause();
      }
      setTimeout(() => sendState(true), 120);
    } else if (action === "nexttrack") {
      const btn =
        document.querySelector(".ytp-next-button") ||
        document.querySelector("ytmusic-player-bar .next-button");
      if (btn) btn.click();
      setTimeout(() => sendState(true), 500);
    } else if (action === "prevtrack") {
      if (video.currentTime > 3) {
        video.currentTime = 0;
        sendState(true);
      } else {
        const btn =
          document.querySelector(".ytp-prev-button") ||
          document.querySelector("ytmusic-player-bar .previous-button");
        if (btn) btn.click();
        else history.back();
        setTimeout(() => sendState(true), 500);
      }
    }
  });

  setInterval(() => {
    hookVideoEvents();
    sendState(false);
  }, 1000);
})();