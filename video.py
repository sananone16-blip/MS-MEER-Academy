"""YouTube embed that tracks how much of the video was watched, saves it and resumes where the student stopped.

Saved in students/{uid}.video35.{day} = {"pos": seconds, "pct": 0-100, "ranges": "0-120,150-300"}
(ranges = the seconds really watched; it is a string because Firestore does not allow arrays inside arrays)
"""
import re

import streamlit as st

import auth
from i18n import tr

_VIDEO_JS = """
export default function ({ parentElement, data, setStateValue, setTriggerValue }) {
  const box = parentElement.querySelector("#yt");
  const bar = parentElement.querySelector("#bar");
  const label = parentElement.querySelector("#pct");
  const watched = new Set();
  (data.ranges || "").split(",").forEach((part) => {
    const [a, b] = part.split("-").map(Number);
    if (Number.isFinite(a) && Number.isFinite(b)) for (let s = a; s <= b; s++) watched.add(s);
  });
  let last = -1, player = null, sent = false, resumePending = data.pos > 3, lastSent = "", lastPct = data.pct || 0;
  bar.style.width = lastPct + "%";
  label.textContent = lastPct + "%";

  function ranges() {  // watched seconds -> "0-120,150-300" (small gaps are joined)
    const secs = Array.from(watched).sort((x, y) => x - y);
    const out = [];
    for (const s of secs) {
      const tail = out[out.length - 1];
      if (tail && s - tail[1] <= 3) tail[1] = s; else out.push([s, s]);
    }
    return out.length > 199 ? "" : out.map((r) => r[0] + "-" + r[1]).join(",");
  }

  function save(force) {  // tell Python where the student is, so it is stored and can be resumed
    if (!player || !player.getDuration || player.getPlaylistIndex() !== data.day - 1) return;
    const dur = player.getDuration();
    if (!dur) return;
    let pos = Math.floor(player.getCurrentTime());
    if (pos >= dur - 5) pos = 0;  // finished: next time start from the beginning
    const pct = Math.min(100, Math.round((watched.size / dur) * 100));
    const r = ranges();
    const sig = pos + "|" + pct + "|" + r;
    if (sig === lastSent) return;
    if (!force && Math.abs(pct - lastPct) < 1 && pos === 0) return;
    lastSent = sig;
    setStateValue("progress", { day: data.day, pos: pos, pct: pct, ranges: r });
  }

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
    player = new YT.Player(box, {
      playerVars: { listType: "playlist", list: data.list, index: data.day - 1, rel: 0, playsinline: 1 },
      events: {
        onReady: () => {
          if (data.pos > 3)  // cue (not play) the lesson at the saved second
            player.cuePlaylist({ listType: "playlist", list: data.list, index: data.day - 1, startSeconds: data.pos });
        },
        onStateChange: (e) => {
          if (e.data === 1 && resumePending && player.getPlaylistIndex() === data.day - 1) {
            resumePending = false;  // fallback in case the cue ignored startSeconds
            if (player.getCurrentTime() < data.pos - 3) player.seekTo(data.pos, true);
          }
          if (e.data === 2 || e.data === 0) save(true);  // paused or ended
        },
      },
    });
  });

  let tick = 0;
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
      if (++tick % 40 === 0) save(true);  // every 20 seconds while playing
    } else { last = -1; }
    const pct = Math.min(100, Math.round((watched.size / dur) * 100));
    bar.style.width = pct + "%";
    label.textContent = pct + "%";
    if (!sent && pct >= 80) {
      sent = true;
      setTriggerValue("completed", data.day);
    }
  }, 500);
  const leaving = () => { if (document.visibilityState !== "visible") save(true); };
  document.addEventListener("visibilitychange", leaving);
  window.addEventListener("pagehide", () => save(true));
  return () => { clearInterval(timer); document.removeEventListener("visibilitychange", leaving); };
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

_RANGES = re.compile(r"\d{1,5}-\d{1,5}(,\d{1,5}-\d{1,5}){0,198}")
_video_component = None


def leave():
    """Call on every page except Lessons: the next time a lesson opens it resumes from the stored position."""
    st.session_state.pop("_video_last_day", None)


def video_player(playlist, day, key, saved=None):
    """YouTube player. It reports (a) progress every ~20 s and on pause, (b) 'completed' at 80% watched."""
    global _video_component
    if _video_component is None:
        _video_component = st.components.v2.component(
            "msm_video", html=_VIDEO_HTML, css=_VIDEO_CSS, js=_VIDEO_JS)
    # The data sent to the component must stay the same while the lesson is open, otherwise the player would
    # be rebuilt and jump back. So the stored values are copied once, when the lesson is opened.
    if st.session_state.get("_video_last_day") != day:
        st.session_state.pop(f"_vres{day}", None)
    st.session_state["_video_last_day"] = day
    start = st.session_state.setdefault(f"_vres{day}", {
        "ranges": (saved or {}).get("ranges", ""), "pos": int((saved or {}).get("pos", 0)),
        "pct": int((saved or {}).get("pct", 0))})
    return _video_component(data={"list": playlist, "day": day, **start}, key=key,
                            on_completed_change=lambda: None, on_progress_change=lambda: None)


def store(uid, day, saved, result):
    """Write the progress sent by the player to Firestore. Returns the best known percent for this day."""
    saved = saved or {}
    pct = int(saved.get("pct", 0))
    p = getattr(result, "progress", None)
    if not isinstance(p, dict) or p.get("day") != day:
        return pct
    try:
        new_pct = int(min(max(float(p.get("pct", 0)), 0), 100))
        pos = int(min(max(float(p.get("pos", 0)), 0), 86400))
    except (TypeError, ValueError):
        return pct
    ranges = str(p.get("ranges") or "")
    if not ranges or not _RANGES.fullmatch(ranges):
        ranges = saved.get("ranges", "")  # unusable list: keep the old one
    best = max(new_pct, pct)  # the percent never goes down
    record = {"pos": pos, "pct": best, "ranges": ranges}
    if record != {k: saved.get(k) for k in record}:
        auth.db().collection("students").document(uid).update({f"video35.{day}": record})
    return best


def resume_text(saved):
    """Short line such as 'Watched 45%. Resume from 12:30.'"""
    saved = saved or {}
    pct, pos = int(saved.get("pct", 0)), int(saved.get("pos", 0))
    if not pct and not pos:
        return ""
    text = tr(f"Watched {pct}%.", f"دیکھا گیا: {pct}%۔")
    if pos > 3:
        stamp = f"{pos // 3600}:{pos % 3600 // 60:02d}:{pos % 60:02d}" if pos >= 3600 else f"{pos // 60}:{pos % 60:02d}"
        text += " " + tr(f"Resumes from {stamp}.", f"{stamp} سے دوبارہ شروع ہوگی۔")
    return text
