"""Gaya dan komponen tampilan: token dari rancangan antarmuka (ungu #351174, Fira Sans)."""
import html, re
import streamlit as st
from .labels import EM, ID, BAR, INK, TINT, icon

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fira+Sans:wght@400;500;600;700&family=Fira+Code:wght@400;500&display=swap');
.stApp, .stApp p, .stApp li, .stApp label, .stApp h1, .stApp h2, .stApp h3, .stApp button, .stApp input, .stApp textarea,
.stApp [data-baseweb] div, .stApp table, .stApp .stMarkdown span { font-family: 'Fira Sans', system-ui, sans-serif; }
.stApp [data-testid="stIconMaterial"], .stApp span[class*="material"] { font-family: 'Material Symbols Rounded', 'Material Symbols Outlined' !important; }
.pill code, .bars .val[style*="Fira Code"] { font-family: 'Fira Code', monospace; }
.stApp { background: #F7F5FB; color: #1B1230; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.2rem; padding-bottom: 3rem; max-width: 1240px; }
section[data-testid="stSidebar"] { background: #fff; border-right: 1px solid #E3DDF0; }
[data-testid="stSidebarNav"] a, [data-testid="stSidebarNav"] span { font-size: 1rem; }
h1 { font-size: 1.9rem !important; font-weight: 700 !important; letter-spacing: -.01em; margin-bottom: .2rem !important; }
h2, h3 { font-weight: 600 !important; color: #1B1230; }
h3 { font-size: 1.25rem !important; }
.cm div { white-space: nowrap; font-size: .9rem; }
[data-testid="stVerticalBlockBorderWrapper"] { background: #fff; border: 1px solid #E3DDF0 !important; border-radius: 14px !important; }
.muted { color: #5B5470; font-size: .95rem; }
.lead { color: #5B5470; font-size: 1.05rem; margin: 0 0 1.2rem; }
.stButton > button, .stDownloadButton > button { min-height: 44px; border-radius: 10px; font-weight: 600; border: 1.5px solid #351174; color: #351174; background: #fff; }
.stButton > button[kind="primary"] { background: #351174; color: #fff; }
.stButton > button:focus-visible, textarea:focus-visible, input:focus-visible { outline: 3px solid #F5B53F !important; outline-offset: 2px; }
.badge { display: inline-flex; align-items: center; gap: 6px; padding: 3px 10px; border-radius: 999px; font-weight: 600; font-size: .9rem; }
.pill { display: inline-block; padding: 4px 12px; border: 1px solid #C9BFE0; border-radius: 999px; font-size: .9rem; margin: 0 8px 8px 0; background: #fff; }
.pill code { font-family: 'Fira Code', monospace; font-size: .85rem; background: none; color: #1B1230; }
.note { border-radius: 10px; padding: 12px 16px; margin: .6rem 0 1rem; font-size: .97rem; }
.note.warn { background: #FEF3C7; color: #3F2A04; } .note.info { background: #EAE5F6; color: #2A1160; } .note.ok { background: #DCFCE7; color: #14532D; }
.bars { display: grid; grid-template-columns: 92px 1fr 52px; gap: 8px 12px; align-items: center; }
.bars .lab { display: flex; align-items: center; gap: 7px; font-weight: 600; }
.bars .trk { height: 12px; background: #EDE9F6; border-radius: 99px; overflow: hidden; }
.bars .fil { height: 100%; border-radius: 99px; }
.bars .val { text-align: right; font-variant-numeric: tabular-nums; }
.hl { padding: 1px 6px; border-radius: 6px; font-weight: 600; }
.kpi { border: 1px solid #E3DDF0; border-radius: 14px; background: #fff; padding: 16px 18px; height: 100%; }
.kpi .t { color: #5B5470; font-size: .92rem; } .kpi .v { font-size: 2.1rem; font-weight: 700; line-height: 1.15; margin: 2px 0; }
.kpi .s { color: #5B5470; font-size: .88rem; }
.steps { display: flex; gap: 8px; align-items: center; margin: 0 0 1.2rem; flex-wrap: wrap; }
.step { display: flex; align-items: center; gap: 10px; font-weight: 600; color: #5B5470; margin-right: 28px; }
.step .c { width: 34px; height: 34px; border-radius: 50%; border: 1.5px solid #9A8EB8; display: flex; align-items: center; justify-content: center; background: #fff; }
.step.on { color: #1B1230; } .step.on .c { background: #351174; border-color: #351174; color: #fff; }
.step.done .c { background: #EAE5F6; border-color: #EAE5F6; color: #351174; }
table.tb { width: 100%; border-collapse: collapse; font-size: .95rem; }
table.tb th { background: #EDE9F6; text-align: left; padding: 10px 12px; font-weight: 600; }
table.tb td { padding: 10px 12px; border-top: 1px solid #E3DDF0; vertical-align: top; }
table.tb td.n, table.tb th.n { text-align: right; font-variant-numeric: tabular-nums; }
table.tb tr.prop td { background: #F1EDFA; }
.tag { background: #351174; color: #fff; border-radius: 999px; padding: 2px 10px; font-size: .78rem; font-weight: 600; margin-left: 8px; }
.cm { display: grid; gap: 6px; font-size: .95rem; }
.cm div { text-align: center; padding: 10px 4px; border-radius: 8px; font-variant-numeric: tabular-nums; }
@media (prefers-reduced-motion: no-preference) { .fil { transition: width .4s ease; } }
</style>
"""


def setup(title):
    st.markdown(CSS, unsafe_allow_html=True)
    st.title(title)


def badge(e, extra=""):
    return f'<span class="badge" style="background:{TINT[e]};color:{INK[e]}">{icon(e,18)} {ID[e]}{extra}</span>'


def pct(x, d=0):
    return f"{x*100:.{d}f}".replace(".", ",") + "%"


def num(x, d=2):
    return f"{x:.{d}f}".replace(".", ",")


def bars(probs):
    order = sorted(range(5), key=lambda i: -probs[i])
    rows = ""
    for i in order:
        e = EM[i]
        rows += (f'<div class="lab" style="color:{INK[e]}">{icon(e,18)} {ID[e]}</div>'
                 f'<div class="trk"><div class="fil" style="width:{probs[i]*100:.1f}%;background:{BAR[e]}"></div></div>'
                 f'<div class="val">{pct(probs[i])}</div>')
    return f'<div class="bars" role="img" aria-label="Peluang tiap emosi">{rows}</div>'


def sentiment_bar(neg, pos):
    return (f'<div style="display:flex;height:34px;border-radius:99px;overflow:hidden" role="img" aria-label="Sentimen negatif {pct(neg)}, positif {pct(pos)}">'
            f'<div style="width:{neg*100:.1f}%;background:#2A1F47;color:#fff;padding:0 14px;display:flex;align-items:center;font-weight:600">{"Negatif" if neg>=.15 else ""}</div>'
            f'<div style="width:{pos*100:.1f}%;background:#CDBFF0;color:#2A1160;padding:0 10px;display:flex;align-items:center;font-weight:600">{"Positif" if pos>=.15 else ""}</div></div>'
            f'<div style="display:flex;justify-content:space-between;margin-top:6px"><span><b>Negatif</b> {pct(neg)}</span><span><b>Positif</b> {pct(pos)}</span></div>')


def highlight(text, expl, emotion):
    """Sorot kata pemicu; makin besar bobot, makin pekat latarnya."""
    if not expl:
        return html.escape(text)
    mx = max(v for _, v in expl) or 1
    wmap = {w.lower(): v for w, v in expl}
    def rep(m):
        w = m.group(0); v = wmap.get(w.lower())
        if v is None:
            return html.escape(w)
        a = .18 + .55 * (v / mx)
        r, g, b = tuple(int(BAR[emotion][i:i+2], 16) for i in (1, 3, 5))
        return f'<span class="hl" style="background:rgba({r},{g},{b},{a:.2f});color:{INK[emotion]}">{html.escape(w)}</span>'
    parts = re.split(r"(\w+)", text)
    return "".join(rep(re.match(r"\w+", p)) if re.fullmatch(r"\w+", p) else html.escape(p) for p in parts)


def note(kind, msg):
    st.markdown(f'<div class="note {kind}" role="status">{msg}</div>', unsafe_allow_html=True)


def kpi(t, v, s=""):
    return f'<div class="kpi"><div class="t">{t}</div><div class="v">{v}</div><div class="s">{s}</div></div>'
