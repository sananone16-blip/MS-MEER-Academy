"""Gold star picker and Google-style review cards."""
import html
import tempfile
from pathlib import Path

import streamlit.components.v1 as components

PAGE = """<!doctype html><meta charset="utf-8"><style>
body{margin:0;background:#fff;font-family:system-ui,sans-serif;text-align:center}
div{display:flex;justify-content:center;gap:4px}
button{background:none;border:0;padding:4px;cursor:pointer;width:20%;max-width:66px}
svg{width:100%;fill:#fff;stroke:#c99a3b;stroke-width:1.5;stroke-linejoin:round;transition:transform .15s,filter .15s}
.on svg{fill:#e8b943}
button:hover svg,button:focus-visible svg{filter:drop-shadow(0 0 7px #f4c34d);transform:scale(1.12)}
p{margin:4px 0;font-weight:700;color:#0b1736;min-height:1.4em}
</style><div></div><p aria-live="polite"></p><script>
const row=document.querySelector("div"),text=document.querySelector("p");let value=0,labels=[];
const send=(type,data)=>parent.postMessage(Object.assign({isStreamlitMessage:true,type},data),"*");
function paint(n){[...row.children].forEach((b,i)=>b.classList.toggle("on",i<n));text.textContent=labels[n-1]||""}
for(let n=1;n<=5;n++){const b=document.createElement("button");b.type="button";b.setAttribute("aria-label",n+" star");
b.innerHTML='<svg viewBox="0 0 24 24"><path d="M12 2l3.1 6.3 6.9 1-5 4.9 1.2 6.8-6.2-3.2L5.8 21 7 14.2 2 9.3l6.9-1z"/></svg>';
b.onmouseenter=()=>paint(n);b.onmouseleave=()=>paint(value);
b.onclick=()=>{value=n;paint(n);send("streamlit:setComponentValue",{value:n,dataType:"json"})};row.appendChild(b)}
addEventListener("message",e=>{if(e.data.type!=="streamlit:render")return;labels=e.data.args.labels;
value=value||e.data.args.start||0;paint(value);send("streamlit:setFrameHeight",{height:105})});
send("streamlit:componentReady",{apiVersion:1});
</script>"""

_dir = Path(tempfile.mkdtemp())
(_dir / "index.html").write_text(PAGE, encoding="utf-8")
_stars = components.declare_component("gold_stars", path=str(_dir))


def star_picker(labels, start):
    """Returns the chosen rating 1-5, or the saved one (0 = none yet)."""
    return _stars(labels=labels, start=start, default=start, key="gold_stars")


CSS = """<style>
.stApp :is(.st-key-review_card,.st-key-review_card_all){background:#fff;border:2px solid #d8b56a;border-radius:20px;padding:1.4rem;box-shadow:0 12px 34px #0006}
.stApp :is(.st-key-review_card,.st-key-review_card_all) :is(p,label,h3,strong){color:#0b1736 !important}
.stApp .st-key-review_card textarea{min-height:170px;font-size:1.05rem}
.stApp .st-key-review_card [data-testid=stTextArea]>div:not([data-testid=stWidgetLabel]):not(label){border:1px solid #d8b56a;border-radius:16px;overflow:hidden}
.stApp .st-key-submit_review{align-items:center}
.stApp .st-key-submit_review button{background:linear-gradient(100deg,#123a8c,#1d4fb8 45%,#c99a3b) !important;border:none;border-radius:40px;min-width:min(100%,320px);min-height:3.4rem}
.stApp .st-key-submit_review button *{color:#fff !important;-webkit-text-fill-color:#fff !important;font-size:1.1rem}
.rv{border:1px solid #e6d3a3;border-radius:16px;padding:14px 16px;margin:10px 0;background:#fffdf7;color:#0b1736;overflow-wrap:anywhere}
.rv header{display:flex;gap:12px;align-items:center}
.rv b.av{flex:0 0 42px;height:42px;border-radius:50%;background:#123a8c;color:#f4d27a;display:flex;align-items:center;justify-content:center;font-size:1.2rem}
.rv small{color:#5b6478}.rv .s{color:#e0a92c;letter-spacing:2px;font-size:1.15rem}
</style>"""


def card(review):
    esc = lambda v: html.escape(str(v)).replace("\r", "").replace("\n", "<br>")
    name = str(review.get("name") or "Student")
    n = int(review.get("rating") or 0)
    return (f'<div class="rv"><header><b class="av">{esc(name[:1].upper())}</b><span><strong>{esc(name)}</strong><br>'
            f'<small>{esc(review.get("date", ""))}</small></span></header>'
            f'<div class="s" aria-label="{n} of 5">{"★" * n}{"☆" * (5 - n)}</div>'
            f'<div dir="auto">{esc(review.get("comment", ""))}</div></div>')
