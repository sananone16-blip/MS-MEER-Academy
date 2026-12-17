"""YouTube embed that tracks how much of the video was watched."""
import streamlit as st

_VIDEO_JS = """
export default function ({ parentElement, data, setTriggerValue }) {
  const box = parentElement.querySelector("#yt");
  const bar = parentElement.querySelector("#bar");
  const label = parentElement.querySelector("#pct");
  const watched = new Set();
  let last = -1, player = null, sent = false;

  function ready(cb) {
    if (window.YT && window.YT.Player) return cb();
    (window.__ytq = window.__ytq || []).push(cb);
    if (!window.__ytLoading) {
      window.__ytLoading = true;
      const s = document.createElement("script");
      s.src = "https://www.youtube.com/iframe_api";
      document.head.appendChild(s);
      window.onYouTubeIframeAPIReady = () => window.__ytq.splice(0).forEach((f) => f());
    }
  }
  ready(() => {
    player = new YT.Player(box, { playerVars: { listType: "playlist", list: data.list, index: data.day - 1,
      rel: 0, playsinline: 1 } });
  });

  const timer = setInterval(() => {
    if (!player || !player.getPlayerState) return;
    const dur = player.getDuration();
    if (!dur || player.getPlaylistIndex() !== data.day - 1) return;
    if (player.getPlayerState() === 1) {
      const now = Math.floor(player.getCurrentTime());
      // a second counts only when playback moved forward normally (no skipping)
      if (last >= 0 && now - last >= 0 && now - last <= 2) {
        for (let s = last; s <= now; s++) watched.add(s);
      } else if (last < 0) watched.add(now);
      last = now;
    } else { last = -1; }
    const pct = Math.min(100, Math.round((watched.size / dur) * 100));
    bar.style.width = pct + "%";
    label.textContent = pct + "%";
    if (!sent && pct >= 80) {
      sent = true;
      setTriggerValue("completed", data.day);
    }
  }, 500);
  return () => clearInterval(timer);
}
"""

_VIDEO_HTML = """<div class="wrap"><div class="frame"><div id="yt"></div></div>
<div class="track"><div id="bar"></div></div><div id="pct">0%</div></div>"""

_VIDEO_CSS = """
.wrap {max-width:900px;}
.frame {position:relative; padding-top:56.25%; border:2px solid #c9972f; border-radius:14px; overflow:hidden; background:#000;}
.frame iframe, .frame #yt {position:absolute; inset:0; width:100%; height:100%;}
.track {height:8px; background:#1b2a47; border-radius:6px; margin-top:12px; overflow:hidden;}
#bar {height:100%; width:0; background:linear-gradient(90deg,#b8862b,#f7e3a1); transition:width .4s;}
#pct {color:#d9b25a; font-size:13px; margin-top:4px;}
"""

_video_component = None


def video_player(playlist, day, key):
    """YouTube player that reports back only after the 80% of the video was watched."""
    global _video_component
    if _video_component is None:
        _video_component = st.components.v2.component(
            "msm_video", html=_VIDEO_HTML, css=_VIDEO_CSS, js=_VIDEO_JS)
    return _video_component(data={"list": playlist, "day": day}, key=key, on_completed_change=lambda: None)
