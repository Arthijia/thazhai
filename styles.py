import base64, io
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image

def _png_uri(im):
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()

def _cutout(path, width, crop=None, cut=215):
    im = Image.open(path).convert("RGB")
    if crop:
        w, h = im.size
        im = im.crop((int(crop[0] * w), int(crop[1] * h), int(crop[2] * w), int(crop[3] * h)))
    im.thumbnail((width, width))
    alpha = im.convert("L").point(lambda v: max(0, min(255, int((cut - v) * 3.5))))
    box = alpha.point(lambda v: 255 if v > 40 else 0).getbbox()
    out = Image.new("RGBA", im.size, (236, 200, 135, 0))
    out.putalpha(alpha)
    return out.crop(box) if box else out

@st.cache_resource
def emblem_uri():
    return _png_uri(_cutout("assets/emblem.png", 520))

@st.cache_resource
def word_html():
    try:
        im = _cutout("assets/wordmark.png", 1400, crop=(0.09, 0.31, 0.93, 0.77))
        return f'<img class="name" src="{_png_uri(im)}">'
    except Exception:
        return '<div class="name txt">Thazhai</div>'

HERO = """
<style>
html, body {margin: 0; background: transparent; overflow: hidden;}
.wrap {position: relative; height: 300px; text-align: center;}
canvas {position: absolute; inset: 0; width: 100%; height: 100%;}
.in {position: relative; padding-top: 14px;}
.stage {display: flex; justify-content: center; align-items: center;}
.mwrap {animation: float 6s ease-in-out 1.6s infinite;}
.mh {position: relative; transition: .5s;}
.mh:hover {transform: scale(1.1) rotate(-4deg);}
.mh::before {content: ""; position: absolute; inset: -20%; border-radius: 50%;
  background: radial-gradient(circle, #D9B27C55, transparent 65%); animation: pulse 3.5s ease-in-out infinite;}
.medal {position: relative; height: 190px; opacity: 0; filter: drop-shadow(0 0 16px #D9B27Caa);
  animation: pop 1.3s cubic-bezier(.2, .9, .3, 1) .2s forwards;}
.clip {max-width: 0; overflow: hidden; animation: grow 2.2s cubic-bezier(.2, .8, .2, 1) 1.3s forwards;}
.name {display: block; height: 190px; padding: 0 22px 0 8px; opacity: 0;
  animation: bloom 2.4s ease 1.3s forwards;}
.txt {height: auto; font-family: 'Segoe Script', 'Brush Script MT', 'Snell Roundhand', cursive;
  font-size: 84px; line-height: 1.5; white-space: nowrap; color: transparent;
  background: linear-gradient(180deg, #FFF3D6, #E8C98F 45%, #B98A47);
  -webkit-background-clip: text; background-clip: text;}
.tag {margin: 6px 0 0; color: #D9C29A; letter-spacing: .24em; font-size: 1.05rem; opacity: 0;
  font-family: Georgia, 'Times New Roman', serif; font-style: italic; animation: fade 1.6s ease 3.2s forwards;}
@keyframes pop {0% {opacity: 0; transform: scale(.1) rotate(-40deg);}
  60% {opacity: 1; transform: scale(1.14) rotate(6deg);} 100% {opacity: 1; transform: scale(1) rotate(0);}}
@keyframes grow {to {max-width: 900px;}}
@keyframes bloom {
  0% {opacity: 0; transform: translateX(-80px) scale(.6); filter: blur(14px);}
  100% {opacity: 1; transform: none; filter: blur(0) drop-shadow(0 0 16px #D9B27C99);}}
@keyframes fade {to {opacity: 1;}}
@keyframes float {0%, 100% {transform: translateY(0);} 50% {transform: translateY(-8px);}}
@keyframes pulse {0%, 100% {transform: scale(1); opacity: 1;} 50% {transform: scale(1.15); opacity: .6;}}
</style>
<div class="wrap"><canvas id="c"></canvas><div class="in">
<div class="stage"><div class="mwrap"><div class="mh"><img class="medal" src="EMBLEM_SRC"></div></div>
<div class="clip">WORD_HTML</div></div>
<p class="tag">IP &amp; REGULATORY GUIDANCE FOR AYURVEDA</p></div></div>
<script>
const c = document.getElementById('c'), x = c.getContext('2d'), m = {x: -999, y: -999};
const med = document.querySelector('.medal'), t0 = performance.now(), S = [];
function size() {c.width = c.offsetWidth; c.height = c.offsetHeight;}
size(); addEventListener('resize', size);
document.addEventListener('mousemove', e => {m.x = e.clientX; m.y = e.clientY;});
document.addEventListener('mouseleave', () => {m.x = m.y = -999;});
const P = Array.from({length: 55}, () => ({x: Math.random() * c.width, y: Math.random() * c.height,
  vx: (Math.random() - .5) * .4, vy: (Math.random() - .5) * .4, r: Math.random() * 2 + .8}));
(function loop() {
  const t = performance.now() - t0;
  x.clearRect(0, 0, c.width, c.height);
  if (t > 1300 && t < 3300) {
    const r = med.getBoundingClientRect();
    for (let i = 0; i < 3; i++) S.push({x: r.left + r.width * (.45 + Math.random() * .4),
      y: r.top + r.height * (.2 + Math.random() * .6), vx: Math.random() * 2.6 + .6,
      vy: (Math.random() - .5) * 1.6, l: 1, r: Math.random() * 2 + 1});
  }
  for (let i = S.length - 1; i >= 0; i--) {
    const s = S[i]; s.x += s.vx; s.y += s.vy; s.vx *= .985; s.l -= .012;
    if (s.l <= 0) {S.splice(i, 1); continue;}
    x.beginPath(); x.arc(s.x, s.y, s.r, 0, 7); x.shadowBlur = 14; x.shadowColor = '#F3E6C8';
    x.fillStyle = 'rgba(248,235,203,' + s.l + ')'; x.fill();
  }
  for (const p of P) {
    const dx = p.x - m.x, dy = p.y - m.y, d = Math.hypot(dx, dy) || 1;
    if (d < 120) {p.vx += dx / d * .12; p.vy += dy / d * .12;}
    p.x += p.vx; p.y += p.vy; p.vx *= .98; p.vy *= .98;
    p.vx += (Math.random() - .5) * .03; p.vy += (Math.random() - .5) * .03;
    if (p.x < 0) p.x = c.width; if (p.x > c.width) p.x = 0;
    if (p.y < 0) p.y = c.height; if (p.y > c.height) p.y = 0;
    x.beginPath(); x.arc(p.x, p.y, p.r, 0, 7);
    x.shadowBlur = 12; x.shadowColor = '#D9B27C'; x.fillStyle = 'rgba(217,178,124,.85)'; x.fill();
  }
  requestAnimationFrame(loop);
})();
</script>
"""

GUIDE = """
<div class="guide"><h2>How Thazhai helps you</h2>
<div class="gl">
<div class="gi"><b>1</b><h4>Choose what you need</h4><p>Ask a question, compare Indian and international law, check your invention, or lock your idea.</p></div>
<div class="gi"><b>2</b><h4>Use your own language</h4><p>Type in any of 40+ languages. Thazhai searches the official documents for you.</p></div>
<div class="gi"><b>3</b><h4>Verify every answer</h4><p>Each point cites its source and page, so you can check the original text in seconds.</p></div>
</div>
<p class="gnote">Made for AYUSH practitioners, startups and researchers who need the right provision fast, without reading hundreds of pages.</p></div>
"""

CSS = """
<style>
.stApp {background: radial-gradient(circle at 20% 10%, #1f5a3a 0%, #0F2A1D 45%, #06130c 100%);}
header, footer {visibility: hidden;}
.leaf {position: fixed; top: -10%; font-size: 2rem; opacity: .45; pointer-events: none; animation: fall linear infinite;}
@keyframes fall {to {transform: translateY(115vh) rotate(360deg);}}
@keyframes rise {from {opacity: 0; transform: translateY(24px);} to {opacity: 1; transform: none;}}
@keyframes float {0%, 100% {transform: translateY(0);} 50% {transform: translateY(-7px);}}
@keyframes pop {from {opacity: 0; transform: scale(.92) translateY(24px);} to {opacity: 1; transform: none;}}
.guide {max-width: 1000px; margin: 4px auto 8px; text-align: center; animation: rise 1s ease 3.4s both;}
.guide h2 {font-family: Georgia, 'Times New Roman', serif; color: #F3E6C8; font-weight: 600; font-size: 2rem; margin: 0 0 14px;}
.gl {display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px;}
.gi {border: 1px solid #D9B27C33; border-radius: 18px; padding: 16px 16px 12px; background: rgba(27,58,42,.4);
  text-align: left; transition: .35s;}
.gi:hover {transform: translateY(-5px); border-color: #D9B27C99; box-shadow: 0 12px 36px #000a;}
.gi b {display: inline-flex; width: 30px; height: 30px; border-radius: 50%; align-items: center;
  justify-content: center; background: linear-gradient(135deg, #F3E6C8, #D9B27C); color: #0F2A1D;}
.gi h4 {margin: 8px 0 4px; color: #D9B27C; font-size: 1.05rem;}
.gi p {margin: 0; color: #e6d8b6; font-size: .95rem; line-height: 1.55;}
.gnote {margin: 14px auto 0; color: #cdbb95; max-width: 780px; font-size: .98rem;}
.pick {text-align: center; margin: 26px 0 14px; color: #D9B27C; letter-spacing: .3em;
  text-transform: uppercase; font-size: .85rem; animation: rise 1s ease 3.8s both;}
.rv {animation: rise 1s ease 4s both;}
.fl {animation: float 6s ease-in-out infinite;}
.card {border: 1px solid #D9B27C55; border-radius: 22px; padding: 22px 16px 16px; min-height: 190px;
  text-align: center; background: rgba(27,58,42,.55); backdrop-filter: blur(12px); transition: .4s;}
.card:hover {transform: translateY(-8px) scale(1.03); border-color: #D9B27C;
  box-shadow: 0 22px 60px #000c, 0 0 34px #D9B27C55;}
.card .ic {font-size: 2rem; width: 58px; height: 58px; margin: 0 auto 8px; border-radius: 50%; display: flex;
  align-items: center; justify-content: center; background: radial-gradient(circle, #2c6b47, #123824);
  box-shadow: 0 0 18px #D9B27C55;}
.card h4 {margin: 6px 0; color: #F3E6C8; font-size: 1.12rem;}
.card p {margin: 0; color: #cdbb95; font-size: .9rem; line-height: 1.5;}
div[role="dialog"] {background: linear-gradient(160deg, #143a27, #08180f) !important; border: 1px solid #D9B27C77;
  border-radius: 26px; box-shadow: 0 30px 90px #000, 0 0 50px #D9B27C33; animation: pop .5s cubic-bezier(.2, 1.2, .4, 1) both;}
div[role="dialog"] h2 {color: #D9B27C;}
[data-testid="stVerticalBlockBorderWrapper"] {animation: rise .8s ease both; transition: .35s;}
[data-testid="stVerticalBlockBorderWrapper"]:hover {transform: translateY(-4px); border-color: #D9B27C !important;
  box-shadow: 0 14px 50px #000000cc, 0 0 24px #D9B27C33 !important;}
.stButton > button, .stDownloadButton > button {position: relative; overflow: hidden;
  background: linear-gradient(135deg, #D9B27C, #b8863f); color: #0F2A1D; border: 0; border-radius: 999px;
  padding: .6rem 2.2rem; font-weight: 700; box-shadow: 0 0 18px #D9B27C66; transition: .3s;}
.stButton > button::after {content: ""; position: absolute; top: 0; left: -70%; width: 50%; height: 100%;
  background: linear-gradient(120deg, transparent, rgba(255,255,255,.55), transparent);
  transform: skewX(-20deg); transition: left .6s;}
.stButton > button:hover::after {left: 130%;}
.stButton > button:hover, .stDownloadButton > button:hover {transform: translateY(-3px); box-shadow: 0 0 34px #D9B27Caa;}
[data-testid="stFileUploader"] section, [data-baseweb="input"], [data-baseweb="select"] > div, textarea {
  background: rgba(27,58,42,.55); backdrop-filter: blur(10px); border: 1px solid #D9B27C44;
  border-radius: 16px; transition: .3s;}
[data-baseweb="input"]:focus-within, textarea:focus {box-shadow: 0 0 0 2px #D9B27C88, 0 0 24px #D9B27C55;}
</style>
<div class="leaf" style="left: 8%; animation-duration: 15s;">🍃</div>
<div class="leaf" style="left: 28%; animation-duration: 21s; animation-delay: -6s;">🌿</div>
<div class="leaf" style="left: 52%; animation-duration: 17s; animation-delay: -3s;">🍃</div>
<div class="leaf" style="left: 74%; animation-duration: 24s; animation-delay: -10s;">🌿</div>
<div class="leaf" style="left: 92%; animation-duration: 19s; animation-delay: -8s;">🍃</div>
"""

def apply():
    st.markdown(CSS, unsafe_allow_html=True)
    try:
        src = emblem_uri()
    except Exception:
        src = ""
    components.html(HERO.replace("EMBLEM_SRC", src).replace("WORD_HTML", word_html()), height=305)
    st.markdown(GUIDE, unsafe_allow_html=True)