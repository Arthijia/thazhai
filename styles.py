import streamlit as st

CSS = """
<style>
.stApp {background: radial-gradient(circle at 20% 10%, #1f5a3a 0%, #0F2A1D 45%, #06130c 100%);}
header, footer {visibility: hidden;}
.hero {text-align: center; padding: 50px 0 20px; animation: rise 1.4s ease both;}
.hero h1 {font-size: 4rem; letter-spacing: .35em; margin: 0; color: transparent;
  background: linear-gradient(90deg, #F3E6C8, #D9B27C, #F3E6C8); -webkit-background-clip: text;}
.hero p {color: #cdbb95; letter-spacing: .15em;}
.leaf {position: fixed; top: -10%; font-size: 2rem; opacity: .45;
  pointer-events: none; animation: fall linear infinite;}
@keyframes fall {to {transform: translateY(115vh) rotate(360deg);}}
@keyframes rise {from {opacity: 0; transform: translateY(30px);} to {opacity: 1; transform: none;}}
.stButton > button {background: linear-gradient(135deg, #D9B27C, #b8863f); color: #0F2A1D;
  border: 0; border-radius: 999px; padding: .6rem 2.2rem; font-weight: 700;
  box-shadow: 0 0 18px #D9B27C66; transition: .3s;}
.stButton > button:hover {transform: translateY(-3px); box-shadow: 0 0 34px #D9B27Caa;}
[data-testid="stFileUploader"] section, [data-baseweb="input"], [data-baseweb="select"] > div {
  background: rgba(27, 58, 42, .55); backdrop-filter: blur(10px);
  border: 1px solid #D9B27C44; border-radius: 16px;}
</style>
<div class="leaf" style="left: 8%; animation-duration: 15s;">🍃</div>
<div class="leaf" style="left: 28%; animation-duration: 21s; animation-delay: -6s;">🌿</div>
<div class="leaf" style="left: 52%; animation-duration: 17s; animation-delay: -3s;">🍃</div>
<div class="leaf" style="left: 74%; animation-duration: 24s; animation-delay: -10s;">🌿</div>
<div class="leaf" style="left: 92%; animation-duration: 19s; animation-delay: -8s;">🍃</div>
<div class="hero"><h1>THAZHAI</h1><p>IP &amp; REGULATORY GUIDANCE FOR AYURVEDA</p></div>
"""

def apply():
    st.markdown(CSS, unsafe_allow_html=True)