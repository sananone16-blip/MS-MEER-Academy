"""Final exam: random questions per student, timer, limited attempts, tab-switch tracking.

students/{uid}.exam35 = {
  "attempts": [epoch, ...],        # start time of every attempt
  "ended": epoch,                  # when the last attempt ended
  "active": {"start", "ids", "seed", "leaves"},   # only while an exam is running
  "best": int, "passed": bool, "prev_ids": [...],
  "last": {...}, "history": [{"date", "score", "total", "result", "leaves", "secs"}, ...]}
The correct answers never leave the server; a student only learns the score, not which answers were wrong.
"""
import random
import secrets
import time

import streamlit as st

import auth
import exam_bank
from i18n import tr
from icons import ic

QUESTIONS = 25         # questions in one attempt (random from the bank)
PASS = 20              # pass mark: 20 of 25 (80%)
MINUTES = 40           # time limit
GRACE = 60             # seconds of tolerance for slow internet when submitting
MAX_PER_DAY = 3        # attempts in 24 hours
COOLDOWN = 30 * 60     # seconds to wait after an attempt before the next one
MAX_LEAVES = 3         # leaving the exam tab/app more than this voids the attempt (None = only record it)
LEGACY_PASS = 9        # old exam: 9 of 15
LEGACY_COUNTS = True   # students who passed the old exam keep their pass (False = everybody retakes)

BY_ID = {q["id"]: q for q in exam_bank.BANK}

_WATCH_JS = """
export default function ({ parentElement, data, setStateValue }) {
  const clock = parentElement.querySelector("#clock");
  const tabs = parentElement.querySelector("#tabs");
  let leaves = data.leaves || 0, away = false;
  const show = () => { tabs.textContent = data.max ? leaves + " / " + data.max : String(leaves); };
  show();
  function tick() {
    const left = Math.max(0, Math.floor((data.end - Date.now()) / 1000));
    clock.textContent = String(Math.floor(left / 60)).padStart(2, "0") + ":" + String(left % 60).padStart(2, "0");
    parentElement.querySelector(".bar").classList.toggle("low", left < 300);
    parentElement.querySelector("#over").style.display = left === 0 ? "block" : "none";
  }
  tick();
  const timer = setInterval(tick, 1000);
  function gone() {  // the student switched tab or app
    if (away) return;
    away = true; leaves += 1; show();
    setStateValue("leaves", leaves);
  }
  const vis = () => { if (document.visibilityState === "hidden") gone(); else away = false; };
  const block = (e) => { if (e.target && e.target.closest && e.target.closest(".st-key-exam_box")) e.preventDefault(); };
  document.addEventListener("visibilitychange", vis);
  ["copy", "cut", "contextmenu", "selectstart", "dragstart"].forEach((n) => document.addEventListener(n, block));
  return () => {
    clearInterval(timer);
    document.removeEventListener("visibilitychange", vis);
    ["copy", "cut", "contextmenu", "selectstart", "dragstart"].forEach((n) => document.removeEventListener(n, block));
  };
}
"""
_WATCH_HTML = """<div class="bar"><div><small>Time left</small><b id="clock">--:--</b></div>
<div><small>Tab / app switches</small><b id="tabs">0</b></div></div>
<div id="over">Time is up. Press Submit now.</div>"""
_WATCH_CSS = """
.bar{display:flex;justify-content:space-between;gap:12px;padding:10px 16px;border:2px solid #c9972f;border-radius:14px;
  background:#0b1736;color:#f5f2ea;font-family:sans-serif}
.bar.low{border-color:#ef4444}.bar.low #clock{color:#ef4444}
.bar small{display:block;color:#b9c4dd;font-size:12px}.bar b{font-size:22px;color:#f0d79c}
#over{display:none;margin-top:8px;padding:8px 14px;border-radius:10px;background:#7f1d1d;color:#fff;font-family:sans-serif}
"""
_CSS = """<style>
.st-key-exam_box, .st-key-exam_box *{-webkit-user-select:none;user-select:none}
.st-key-exam_box [data-testid="stCodeCopyButton"], .st-key-exam_box [data-testid="stCopyButton"]{display:none}
@media print{.st-key-exam_box{display:none}}
</style>"""
_watch = None


def passed(student):
    """True if the student passed the new exam, or (LEGACY_COUNTS) the old 15-question exam."""
    if (student.get("exam35") or {}).get("passed"):
        return True
    return LEGACY_COUNTS and int(student.get("final", 0) or 0) >= LEGACY_PASS


def status(student):
    """Short text for the admin tables."""
    rec = student.get("exam35") or {}
    if rec.get("passed"):
        return f"Passed {rec.get('best', 0)}/{QUESTIONS}"
    if passed(student):
        return f"Passed (old exam {student.get('final')}/15)"
    if rec.get("best") is not None:
        return f"Not passed (best {rec['best']}/{QUESTIONS})"
    return "Not taken"


def _save(uid, rec):
    auth.db().collection("students").document(uid).update({"exam35": rec})


def _finish(uid, rec, active, score, result):
    now = time.time()
    entry = {"date": auth.today().strftime("%d-%m-%Y"), "score": int(score), "total": QUESTIONS, "result": result,
             "leaves": int(active.get("leaves", 0)), "secs": int(now - active["start"])}
    rec = {k: v for k, v in rec.items() if k != "active"}
    rec.update({"ended": int(now), "best": max(int(rec.get("best", 0)), int(score)), "passed": result == "pass",
                "prev_ids": active["ids"], "last": entry, "history": (rec.get("history") or [])[-9:] + [entry]})
    _save(uid, rec)


def _wait_text(seconds):
    minutes = max(1, int(seconds // 60))
    if minutes >= 60:
        return tr(f"{minutes // 60} h {minutes % 60} min", f"{minutes // 60} گھنٹے {minutes % 60} منٹ")
    return tr(f"{minutes} min", f"{minutes} منٹ")


def _pick_questions(prev):
    rng = random.SystemRandom()
    ids = [q["id"] for q in exam_bank.BANK]
    fresh = [i for i in ids if i not in set(prev or [])]
    rng.shuffle(fresh)
    chosen = fresh[:QUESTIONS]
    if len(chosen) < QUESTIONS:
        rest = [i for i in ids if i not in chosen]
        rng.shuffle(rest)
        chosen += rest[:QUESTIONS - len(chosen)]
    rng.shuffle(chosen)
    return chosen


def page(uid, student, done, days):
    st.header(tr(ic("assignment") + " Final Exam", ic("assignment") + " فائنل امتحان"))
    if len(done) < days:
        st.warning(tr(f"Locked. {len(done)}/{days} completed.", f"بند ہے۔ {len(done)}/{days} مکمل۔"))
        return
    if passed(student):
        rec = student.get("exam35") or {}
        score = f"{rec.get('best')}/{QUESTIONS}" if rec.get("passed") else f"{student.get('final')}/15"
        st.success(tr(f"Passed: {score}. Open the Certificate page.", f"کامیاب: {score}۔ سرٹیفکیٹ کا صفحہ کھولیں۔"))
        return
    rec = dict(student.get("exam35") or {})
    active = rec.get("active")
    now = time.time()
    if active and now > active["start"] + MINUTES * 60 + GRACE:  # abandoned or too late
        _finish(uid, rec, active, 0, "late")
        st.rerun()
    if active:
        _run(uid, rec, active)
    else:
        _start_screen(uid, rec, now)


def _start_screen(uid, rec, now):
    last = rec.get("last")
    if last:
        why = {"fail": tr("not enough correct answers", "درست جوابات کم تھے"),
               "late": tr("time was over", "وقت ختم ہو گیا"),
               "tabs": tr("you left the exam too many times", "آپ نے امتحان کا ٹیب بہت بار چھوڑا")}.get(last["result"], "")
        st.error(tr(f"Last attempt: {last['score']}/{last['total']} - not passed ({why}). You need {PASS}.",
                    f"پچھلی کوشش: {last['score']}/{last['total']} - کامیاب نہیں ({why})۔ کامیابی کے لیے {PASS} درکار ہیں۔"))
    st.markdown(tr(
        f"- **{QUESTIONS} questions**, picked at random for you from a large bank, **{MINUTES} minutes**.\n"
        f"- You need **{PASS} correct** (80%). Wrong or empty answers get no marks.\n"
        f"- Many questions ask you to read code and find the output, so understanding matters, not memory.\n"
        f"- **{MAX_PER_DAY} attempts in 24 hours**, and a {COOLDOWN // 60}-minute wait after each attempt. "
        "Every attempt has different questions.\n"
        f"- The timer starts when you press Start and keeps running if you refresh the page.\n"
        f"- Switching to another tab or app is counted and shown to the teacher. "
        f"More than {MAX_LEAVES} times cancels the attempt.\n"
        "- Copying is disabled and the AI Teacher is not available during the exam. Work alone.",
        f"- **{QUESTIONS} سوال**، ایک بڑے بینک سے آپ کے لیے رینڈم چنے جاتے ہیں، **{MINUTES} منٹ**۔\n"
        f"- کامیابی کے لیے **{PASS} درست** جواب چاہییں (80%)۔ غلط یا خالی جواب کے نمبر نہیں۔\n"
        "- کئی سوالوں میں کوڈ پڑھ کر آؤٹ پٹ بتانا ہوتا ہے، اس لیے رٹا نہیں سمجھ چاہیے۔\n"
        f"- **24 گھنٹے میں {MAX_PER_DAY} کوششیں**، اور ہر کوشش کے بعد {COOLDOWN // 60} منٹ انتظار۔ ہر کوشش میں سوال مختلف ہوتے ہیں۔\n"
        "- Start دبانے پر ٹائمر شروع ہوتا ہے اور ریفریش کرنے پر بھی چلتا رہتا ہے۔\n"
        f"- دوسرے ٹیب یا ایپ پر جانا گنا جاتا ہے اور استاد کو نظر آتا ہے۔ {MAX_LEAVES} بار سے زیادہ ہو تو کوشش منسوخ۔\n"
        "- کاپی بند ہے اور امتحان میں اے آئی ٹیچر دستیاب نہیں۔ اکیلے حل کریں۔"))
    recent = sorted(t for t in rec.get("attempts", []) if now - t < 86400)
    if len(recent) >= MAX_PER_DAY:
        st.warning(tr(f"You used {MAX_PER_DAY} attempts today. Try again in {_wait_text(recent[0] + 86400 - now)}.",
                      f"آج کی {MAX_PER_DAY} کوششیں ختم ہو گئیں۔ {_wait_text(recent[0] + 86400 - now)} بعد کوشش کریں۔"))
        return
    wait = rec.get("ended", 0) + COOLDOWN - now
    if wait > 0:
        st.warning(tr(f"Please wait {_wait_text(wait)} before the next attempt. Revise your lessons meanwhile.",
                      f"اگلی کوشش سے پہلے {_wait_text(wait)} انتظار کریں۔ اس دوران اسباق دہرائیں۔"))
        return
    if st.button(tr("Start exam", "امتحان شروع کریں"), type="primary"):
        rec["attempts"] = (recent + [int(now)])[-20:]
        rec["active"] = {"start": int(now), "ids": _pick_questions(rec.get("prev_ids")),
                         "seed": secrets.randbits(32), "leaves": 0}
        _save(uid, rec)
        st.rerun()


def _run(uid, rec, active):
    global _watch
    st.markdown(_CSS, unsafe_allow_html=True)
    if _watch is None:
        _watch = st.components.v2.component("msm_exam_watch", html=_WATCH_HTML, css=_WATCH_CSS, js=_WATCH_JS)
    leaves = int(active.get("leaves", 0))
    seen = _watch(data={"end": int((active["start"] + MINUTES * 60) * 1000), "leaves": leaves, "max": MAX_LEAVES or 0},
                  key=f"exam_watch_{active['seed']}", on_leaves_change=lambda: None)
    reported = getattr(seen, "leaves", None)
    if isinstance(reported, int) and leaves < reported <= 1000:  # the count only goes up
        leaves = reported
        active["leaves"] = leaves
        auth.db().collection("students").document(uid).update({"exam35.active.leaves": leaves})
    if MAX_LEAVES is not None and leaves > MAX_LEAVES:
        _finish(uid, rec, active, 0, "tabs")
        st.rerun()
    with st.container(key="exam_box"):
        with st.form("exam_form"):
            picks = []
            for n, qid in enumerate(active["ids"], 1):
                item = BY_ID.get(qid)
                if not item:
                    continue
                options = [item["a"]] + item["w"]
                random.Random(f"{active['seed']}-{qid}").shuffle(options)
                st.markdown(f"**{n}.** {item['q']}")
                if item["code"]:
                    st.code(item["code"], language="python")
                choice = st.radio("answer", options, index=None, key=f"ex{active['seed']}_{qid}",
                                  label_visibility="collapsed",
                                  format_func=(lambda o: "`" + o + "`") if item["mono"] else str)
                picks.append((item, choice))
            submitted = st.form_submit_button(tr("Submit exam", "امتحان جمع کریں"), type="primary")
    if submitted:
        if time.time() > active["start"] + MINUTES * 60 + GRACE:
            _finish(uid, rec, active, 0, "late")
        else:
            score = sum(choice == item["a"] for item, choice in picks)
            _finish(uid, rec, active, score, "pass" if score >= PASS else "fail")
        st.rerun()
