"""AlgoBank visual theme: dark aurora background, glass cards, motion.

Call `apply_theme()` at the top of every page (after st.set_page_config).
"""
from __future__ import annotations

import html
import json

import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st
import streamlit.components.v1 as components

TEAL = "#2EE6C5"
VIOLET = "#8B5CF6"
AMBER = "#FFB547"
CORAL = "#FF6B8B"
SKY = "#4CC9F0"
MUTED = "#A8B1C9"
COLORWAY = [TEAL, VIOLET, AMBER, SKY, CORAL, "#A3E635"]

_CSS = """

:root{
  --teal:#2EE6C5; --violet:#8B5CF6; --amber:#FFB547; --coral:#FF6B8B;
  --ink:#060912; --glass:rgba(255,255,255,.045); --stroke:rgba(255,255,255,.09);
  --muted:#A8B1C9;
}
html, body, [class*="css"], .stMarkdown, p, label, span, div { font-family:'Inter','Segoe UI',system-ui,-apple-system,sans-serif; }
h1,h2,h3,h4 { font-family:'Space Grotesk','Segoe UI Semibold','Segoe UI',system-ui,sans-serif !important; letter-spacing:-.02em; }

/* ---------- Aurora background (slowly drifting light blobs) ---------- */
.stApp { background: var(--ink); }
.stApp::before, .stApp::after{
  content:""; position:fixed; inset:-20%; z-index:0; pointer-events:none;
  opacity:.6; will-change: transform;
}
.stApp::before{
  background:
    radial-gradient(45% 45% at 20% 25%, rgba(46,230,197,.20), transparent 75%),
    radial-gradient(40% 40% at 80% 15%, rgba(139,92,246,.20), transparent 75%);
  animation: drift1 14s ease-in-out infinite alternate;
}
.stApp::after{
  background:
    radial-gradient(40% 40% at 70% 80%, rgba(76,201,240,.12), transparent 75%),
    radial-gradient(35% 35% at 15% 85%, rgba(255,181,71,.08), transparent 75%);
  animation: drift2 18s ease-in-out infinite alternate;
}
@keyframes drift1 { 0%{transform:translate(0,0) scale(1)} 100%{transform:translate(6%,8%) scale(1.15)} }
@keyframes drift2 { 0%{transform:translate(0,0) scale(1.1)} 100%{transform:translate(-8%,-6%) scale(.95)} }

/* subtle grid overlay */
[data-testid="stAppViewContainer"]::before{
  content:""; position:fixed; inset:0; z-index:0; pointer-events:none;
  background-image: linear-gradient(rgba(255,255,255,.025) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255,255,255,.025) 1px, transparent 1px);
  background-size: 48px 48px;
  mask-image: radial-gradient(ellipse at 50% 30%, black 30%, transparent 75%);
}
[data-testid="stHeader"]{ background:transparent; }
.block-container{ position:relative; z-index:1; padding-top:2.2rem; max-width:1300px; }

/* ---------- Entrance motion ---------- */
@keyframes fadeUp { from{opacity:0; transform:translateY(18px)} to{opacity:1; transform:none} }
.block-container [data-testid="stVerticalBlock"] > div{ animation: fadeUp .7s cubic-bezier(.2,.7,.2,1) both; }
.block-container [data-testid="stVerticalBlock"] > div:nth-child(2){animation-delay:.06s}
.block-container [data-testid="stVerticalBlock"] > div:nth-child(3){animation-delay:.12s}
.block-container [data-testid="stVerticalBlock"] > div:nth-child(4){animation-delay:.18s}
.block-container [data-testid="stVerticalBlock"] > div:nth-child(5){animation-delay:.24s}
.block-container [data-testid="stVerticalBlock"] > div:nth-child(n+6){animation-delay:.3s}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"]{
  background: linear-gradient(180deg, rgba(14,20,36,.85), rgba(6,9,18,.9)); border-right:1px solid var(--stroke);
}
[data-testid="stSidebarNav"] a{ border-radius:12px; transition: all .25s ease; }
[data-testid="stSidebarNav"] a:hover{ background:rgba(46,230,197,.08); transform:translateX(4px); }
[data-testid="stSidebarNav"] a[aria-current="page"]{
  background: linear-gradient(90deg, rgba(46,230,197,.18), rgba(139,92,246,.10));
  box-shadow: inset 3px 0 0 var(--teal);
}

/* ---------- Glass cards: charts, tables, metrics, expanders ---------- */
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"], [data-testid="stMetric"],
[data-testid="stExpander"], [data-testid="stChatMessage"]{
  background: var(--glass); outline:1px solid var(--stroke); outline-offset:-1px; border-radius:20px; transition: transform .35s ease, border-color .35s ease, box-shadow .35s ease;
}
[data-testid="stPlotlyChart"]{ padding-bottom:6px; }
[data-testid="stMetric"]{ padding:18px 20px; }
[data-testid="stPlotlyChart"]:hover, [data-testid="stMetric"]:hover{
  transform: translateY(-4px); outline-color: rgba(46,230,197,.35);
  box-shadow: 0 18px 50px -20px rgba(46,230,197,.35);
}
[data-testid="stMetricValue"]{ font-family:'Space Grotesk','Segoe UI Semibold','Segoe UI',system-ui,sans-serif; font-weight:700; }
[data-testid="stMetricLabel"]{ color:var(--muted); text-transform:uppercase; letter-spacing:.08em; font-size:.75rem; }

/* inputs */
[data-baseweb="select"] > div, [data-testid="stChatInput"] textarea{ border-radius:14px !important; }
.stSlider [role="slider"]{ box-shadow:0 0 0 6px rgba(46,230,197,.18); }
.stTabs [data-baseweb="tab-list"]{ gap:6px; }
.stTabs [data-baseweb="tab"]{ border-radius:999px; padding:6px 18px; background:var(--glass); border:1px solid var(--stroke); }
.stTabs [aria-selected="true"]{ background:linear-gradient(90deg, rgba(46,230,197,.25), rgba(139,92,246,.25)); }
.stDownloadButton button, .stButton button{
  border-radius:999px; border:1px solid rgba(46,230,197,.5);
  background:linear-gradient(90deg, rgba(46,230,197,.15), rgba(139,92,246,.15)); transition:all .25s ease;
}
.stDownloadButton button:hover, .stButton button:hover{ transform:translateY(-2px); box-shadow:0 10px 30px -10px var(--teal); }

/* ---------- Hero ---------- */
.ab-hero{ position:relative; padding:6px 0 18px; }
.ab-eyebrow{ display:inline-flex; align-items:center; gap:8px; font-size:.72rem; letter-spacing:.18em;
  text-transform:uppercase; color:var(--teal); padding:6px 12px; border:1px solid rgba(46,230,197,.3);
  border-radius:999px; background:rgba(46,230,197,.06); }
.ab-eyebrow .dot{ width:7px; height:7px; border-radius:50%; background:var(--teal); box-shadow:0 0 12px var(--teal);
  animation:pulse 1.8s ease-in-out infinite; }
@keyframes pulse{ 0%,100%{opacity:1; transform:scale(1)} 50%{opacity:.35; transform:scale(.7)} }
.ab-title{ font-family:'Space Grotesk','Segoe UI Semibold','Segoe UI',system-ui,sans-serif; font-weight:700; font-size:clamp(2.2rem,4.5vw,3.6rem);
  line-height:1.05; margin:14px 0 8px;
  background:linear-gradient(100deg,#fff 0%, #CFFAF1 30%, var(--teal) 50%, var(--violet) 75%, #fff 100%);
  background-size:250% auto; -webkit-background-clip:text; background-clip:text; color:transparent;
  animation: shine 9s linear infinite; }
@keyframes shine{ to{ background-position:250% center; } }
.ab-sub{ color:var(--muted); font-size:1.14rem; line-height:1.55; max-width:780px; }

/* ---------- Section title ---------- */
.ab-section{ display:flex; align-items:center; gap:12px; margin:26px 0 10px; }
.ab-section h3{ margin:0; font-size:1.25rem; }
.ab-section .bar{ height:1px; flex:1; background:linear-gradient(90deg, rgba(46,230,197,.5), transparent); }

/* ---------- Waiting card ---------- */
.ab-wait{ position:relative; overflow:hidden; display:flex; gap:16px; align-items:center;
  padding:20px 22px; border-radius:20px; border:1px dashed rgba(255,181,71,.4);
  background:rgba(255,181,71,.05); margin:6px 0 14px; }
.ab-wait::after{ content:""; position:absolute; inset:0;
  background:linear-gradient(110deg, transparent 30%, rgba(255,255,255,.06) 50%, transparent 70%);
  transform:translateX(-100%); animation:sweep 2.6s ease-in-out infinite; }
@keyframes sweep{ to{ transform:translateX(100%); } }
.ab-wait .ring{ width:38px; height:38px; flex:none; border-radius:50%;
  border:3px solid rgba(255,181,71,.2); border-top-color:var(--amber); animation:spin 1.1s linear infinite; }
@keyframes spin{ to{ transform:rotate(360deg); } }
.ab-wait b{ color:#FFE2B0; } .ab-wait small{ color:var(--muted); }

/* ---------- Feature tiles (home) ---------- */
.ab-tiles{ display:grid; grid-template-columns:repeat(auto-fit,minmax(210px,1fr)); gap:14px; margin-top:8px; }
.ab-tile{ position:relative; padding:20px; border-radius:20px; background:rgba(10,14,26,.86); border:1px solid var(--stroke);
  transition:all .35s cubic-bezier(.2,.7,.2,1); overflow:hidden; animation:fadeUp .8s both; }
.ab-tile:nth-child(2){animation-delay:.08s} .ab-tile:nth-child(3){animation-delay:.16s}
.ab-tile:nth-child(4){animation-delay:.24s} .ab-tile:nth-child(5){animation-delay:.32s}
.ab-tile::before{ content:""; position:absolute; inset:-1px; border-radius:20px; padding:1px;
  background:conic-gradient(from var(--a,0deg), transparent 0 70%, var(--teal), var(--violet), transparent);
  -webkit-mask:linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite:xor; mask-composite:exclude; opacity:0; transition:opacity .35s; }
.ab-tile:hover::before{ opacity:1; animation:orbit 2.4s linear infinite; }
@property --a{ syntax:'<angle>'; inherits:false; initial-value:0deg; }
@keyframes orbit{ to{ --a:360deg; } }
.ab-tile:hover{ transform:translateY(-6px); }
.ab-tile .ico{ font-size:1.6rem; } .ab-tile h4{ margin:10px 0 6px; font-size:1.05rem; }
.ab-tile p{ color:var(--muted); font-size:.88rem; margin:0; }
.ab-tile .st{ position:absolute; top:16px; right:16px; font-size:.68rem; padding:3px 9px; border-radius:999px; }
.st.on{ color:var(--teal); background:rgba(46,230,197,.12); } .st.off{ color:var(--amber); background:rgba(255,181,71,.12); }

.ab-note{ color:var(--muted); font-size:.95rem; border-left:2px solid var(--violet); padding:4px 12px; margin:12px 0; }
"""


def _freq_svg(color: str, cycles: int, amps: list[int], width: float = 1.4, height: int = 400) -> str:
    """Seamless tile (1440 wide) of thin sine lines sharing one centre line, like a frequency trace."""
    import math
    mid = height / 2
    paths = []
    for i, a in enumerate(amps):
        phase = i * 0.55
        pts = " ".join(
            f"{x},{mid + a * math.sin(2 * math.pi * cycles * x / 1440 + phase):.1f}" for x in range(0, 1441, 8)
        )
        op = 1 - i * (0.6 / max(len(amps) - 1, 1))
        paths.append(f"<polyline fill='none' stroke='{color}' stroke-width='{width}' stroke-opacity='{op:.2f}' "
                     f"stroke-linecap='round' points='{pts}'/>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 {height}' preserveAspectRatio='none'>"
           + "".join(paths) + "</svg>")
    return 'url("data:image/svg+xml;utf8,' + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E") + '")'


def _parallel_svg(colors: list[str], cycles: int, amp: int, gap: int, width: float = 1.5, height: int = 400) -> str:
    """Seamless tile of parallel sine lines: same shape and phase, stacked with a fixed gap, so they never cross."""
    import math
    n = len(colors)
    top = height / 2 - gap * (n - 1) / 2
    paths = []
    for i, c in enumerate(colors):
        y0 = top + i * gap
        pts = " ".join(f"{x},{y0 + amp * math.sin(2 * math.pi * cycles * x / 1440):.1f}" for x in range(0, 1441, 8))
        paths.append(f"<polyline fill='none' stroke='{c}' stroke-width='{width}' stroke-linecap='round' points='{pts}'/>")
    svg = (f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1440 {height}' preserveAspectRatio='none'>"
           + "".join(paths) + "</svg>")
    return 'url("data:image/svg+xml;utf8,' + svg.replace("#", "%23").replace("<", "%3C").replace(">", "%3E") + '")'


_WAVES_CSS = f"""
/* ---------- Frequency waves: thin parallel sine lines that move together ----------
   One element moved with GPU-composited `translate`, so the motion stays smooth. */
[data-testid="stAppViewContainer"]::after{{
  content:""; position:fixed; z-index:0; pointer-events:none; width:calc(100vw + 1440px);
  left:0; top:52vh; height:14vh;
  background-image: {_parallel_svg(['#40E0D0', '#3FCBE6', '#45B3EE', '#4E9BF0', '#5B85EC'], 4, 42, 30, 1.6)};
  background-repeat: repeat-x; background-size: 1440px 100%;
  opacity:.28;
  will-change: translate, scale; backface-visibility:hidden;
  animation: flowLeft 16s linear infinite;
}}
@keyframes flowLeft{{ from{{ translate:0 0; }} to{{ translate:-1440px 0; }} }}
@keyframes flowRight{{ from{{ translate:0 0; }} to{{ translate:1440px 0; }} }}
@keyframes breathe{{ from{{ scale:1 .9; }} to{{ scale:1 1.08; }} }}

/* ---------- Hidden navigation: hamburger button opens a drawer ---------- */
[data-testid="stAppDeployButton"], [data-testid="stMainMenu"]{{ display:none !important; }}
[data-testid="stExpandSidebarButton"]{{
  position:fixed !important; top:18px; left:18px; z-index:999990;
  width:50px; height:50px; border-radius:16px !important;
  background:rgba(14,20,36,.97) !important; backdrop-filter:blur(8px); border:1px solid rgba(46,230,197,.45) !important; box-shadow:0 0 0 0 rgba(46,230,197,.45);
  animation: hamPulse 2.8s ease-out infinite; transition: transform .25s ease, background .25s ease;
}}
[data-testid="stExpandSidebarButton"]:hover{{ transform:scale(1.07); background:rgba(46,230,197,.15) !important; }}
[data-testid="stExpandSidebarButton"] > span{{ display:none !important; }}
@media (max-width:700px){{ .modebar-container{{ display:none !important; }} [data-testid="stPageLink"], [data-testid="stPageLink"] a{{ width:100% !important; justify-content:center; }} [data-testid="stMainBlockContainer"]{{ padding-top:5.5rem !important; }} }}
[data-testid="stExpandSidebarButton"]::before{{
  content:""; position:absolute; left:14px; top:17px; width:22px; height:2.5px; border-radius:2px;
  background:#E6EAF5; box-shadow: 0 7px 0 #2EE6C5, 0 14px 0 #E6EAF5; transition:all .3s ease;
}}
[data-testid="stExpandSidebarButton"]:hover::before{{ box-shadow: 0 7px 0 #8B5CF6, 0 14px 0 #2EE6C5; }}
@keyframes hamPulse{{ 0%{{box-shadow:0 0 0 0 rgba(46,230,197,.45)}} 70%{{box-shadow:0 0 0 14px rgba(46,230,197,0)}} 100%{{box-shadow:0 0 0 0 rgba(46,230,197,0)}} }}

/* close button inside the drawer: always visible, drawn as an X */
[data-testid="stSidebarCollapseButton"]{{ display:block !important; visibility:visible !important; opacity:1 !important; }}
[data-testid="stSidebarCollapseButton"] button{{
  position:relative; width:42px; height:42px; border-radius:14px !important;
  background:rgba(255,255,255,.05) !important; border:1px solid rgba(255,255,255,.12) !important;
  transition: transform .3s ease, background .3s ease;
}}
[data-testid="stSidebarCollapseButton"] button:hover{{ transform:rotate(90deg); background:rgba(255,107,139,.15) !important; }}
[data-testid="stSidebarCollapseButton"] button > span{{ display:none !important; }}
[data-testid="stSidebarCollapseButton"] button::before, [data-testid="stSidebarCollapseButton"] button::after{{
  content:""; position:absolute; left:11px; top:19px; width:18px; height:2.5px; border-radius:2px; background:#E6EAF5;
}}
[data-testid="stSidebarCollapseButton"] button::before{{ transform:rotate(45deg); }}
[data-testid="stSidebarCollapseButton"] button::after{{ transform:rotate(-45deg); }}

/* drawer + menu items slide in one after another */
[data-testid="stSidebar"]{{ box-shadow: 30px 0 80px -30px rgba(0,0,0,.8); }}
[data-testid="stSidebarHeader"]::after{{
  content:"MENU"; position:absolute; left:24px; top:26px; font-family:'Space Grotesk','Segoe UI Semibold','Segoe UI',system-ui,sans-serif;
  letter-spacing:.3em; font-size:.75rem; color:#2EE6C5;
}}
[data-testid="stSidebarNavLink"]{{ padding:12px 14px !important; margin:4px 0; }}
[data-testid="stSidebarNavLink"] span{{ font-size:1rem !important; }}
[data-testid="stSidebar"]:has([data-testid="stSidebarCollapseButton"] button[aria-expanded="true"]) [data-testid="stSidebarNavLinkContainer"]{{
  animation: slideIn .5s cubic-bezier(.2,.7,.2,1) both;
}}
""" + "".join(
    f'[data-testid="stSidebar"]:has([data-testid="stSidebarCollapseButton"] button[aria-expanded="true"]) [data-testid="stSidebarNavItems"] li:nth-child({i}) '
    f'[data-testid="stSidebarNavLinkContainer"]{{animation-delay:{0.05 + i * 0.06:.2f}s}}\n'
    for i in range(1, 8)
) + """
@keyframes slideIn{ from{opacity:0; transform:translateX(-24px)} to{opacity:1; transform:none} }
.block-container{ padding-top:4.2rem !important; }
.element-container:has(> iframe[height="0"]), [data-testid="stElementContainer"]:has(iframe[height="0"]){ display:none; }
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"], [data-testid="stExpander"], [data-testid="stChatMessage"]{ background: rgba(10,14,26,.88) !important; }
.ab-wait{ background:rgba(20,16,10,.88) !important; } .ab-note{ background:rgba(10,14,26,.7); border-radius:0 10px 10px 0; }
[data-baseweb="popover"] > div{ background:rgba(10,14,26,.96) !important; border:1px solid rgba(46,230,197,.25) !important;
  border-radius:18px !important; }
"""


def _register_plotly_template() -> None:
    t = go.layout.Template()
    t.layout = go.Layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#D5DAEA", size=14),
        title=dict(font=dict(family="Space Grotesk, sans-serif", size=17, color="#F2F5FC"), x=0.01),
        colorway=COLORWAY,
        xaxis=dict(automargin=True, gridcolor="rgba(255,255,255,.05)", zeroline=False, linecolor="rgba(255,255,255,.1)"),
        yaxis=dict(automargin=True, gridcolor="rgba(255,255,255,.06)", zeroline=False, linecolor="rgba(255,255,255,0)"),
        legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=-0.2, yanchor="top", x=0, title_text=""),
        hoverlabel=dict(bgcolor="#0E1424", bordercolor=TEAL, font=dict(color="#fff")),
        margin=dict(l=24, r=24, t=64, b=96),
        bargap=0.28,
    )
    t.data.bar = [go.Bar(marker=dict(line=dict(width=0), cornerradius=8))]
    pio.templates["algobank"] = t
    pio.templates.default = "algobank"


_AUTO_CLOSE_JS = """
<script>
// Close the menu drawer after moving to a new page, so navigation stays hidden until needed.
(function () {
  try {
    const doc = document;
    const tryClose = (n) => {
      const btn = doc.querySelector('[data-testid="stSidebarCollapseButton"] button');
      if (btn && btn.getAttribute('aria-expanded') === 'true') { btn.click(); return; }
      if (n > 0) setTimeout(() => tryClose(n - 1), 120);
    };
    setTimeout(() => tryClose(10), 250);
  } catch (e) { /* not allowed in this browser: menu just stays open */ }
})();
</script>
"""


# Set to False to bring back the moving aurora, flowing waves and entrance animations (heavier on slow laptops).
PERFORMANCE_MODE = True

_PERF_CSS = """
/* Performance mode: same look, no infinite or per-rerun animations (they repaint large areas every frame
   and re-fire on every widget click, which makes the dashboard feel slow). */
.stApp::before, .stApp::after{ animation:none !important; will-change:auto !important; inset:0 !important; }
/* the middle waves keep flowing: they move with GPU-composited translate, which is cheap */
.block-container [data-testid="stVerticalBlock"] > div{ animation:none !important; }
.ab-title, .ab-eyebrow .dot, .ab-wait::after, [data-testid="stExpandSidebarButton"]{ animation:none !important; }
"""


_DESIGN_CSS = """
/* ---------- Design layer: calmer background, tidy cards, role badges ---------- */
.block-container{ padding-bottom:4rem; }
.ab-section{ margin:34px 0 12px; }
.ab-section h3{ font-size:1.3rem; letter-spacing:-.01em; }

/* role badges */
.ab-badge{ display:inline-block; font-size:.66rem; letter-spacing:.14em; text-transform:uppercase; font-weight:600;
  padding:4px 10px; border-radius:999px; border:1px solid transparent; }
.ab-badge.primary{ color:#07130F; background:linear-gradient(90deg,#2EE6C5,#4CC9F0); }
.ab-badge.baseline{ color:#CDB8FF; background:rgba(139,92,246,.16); border-color:rgba(139,92,246,.45); }
.ab-badge.comparison{ color:#FFD9A0; background:rgba(255,181,71,.12); border-color:rgba(255,181,71,.4); }

/* how-it-works strip */
.ab-steps{ display:grid; grid-template-columns:repeat(3,1fr); gap:14px; margin:6px 0 4px; }
.ab-step{ position:relative; padding:18px 20px 18px 64px; border-radius:18px; background:rgba(10,14,26,.78);
  border:1px solid var(--stroke); }
.ab-step .n{ position:absolute; left:18px; top:16px; width:34px; height:34px; border-radius:12px; display:grid; place-items:center;
  font-family:'Space Grotesk',sans-serif; font-weight:700; color:#07130F; background:linear-gradient(135deg,#2EE6C5,#8B5CF6); }
.ab-step b{ display:block; margin-bottom:2px; } .ab-step span{ color:var(--muted); font-size:.86rem; }

/* model line-up cards */
.ab-models{ display:grid; grid-template-columns:repeat(4,1fr); gap:14px; margin:6px 0 4px; }
.ab-model{ padding:18px; border-radius:20px; background:rgba(10,14,26,.82); border:1px solid var(--stroke); }
.ab-model.primary{ border-color:rgba(46,230,197,.55); background:linear-gradient(160deg,rgba(46,230,197,.10),rgba(10,14,26,.86) 60%);
  box-shadow:0 0 0 1px rgba(46,230,197,.15), 0 18px 40px -22px rgba(46,230,197,.55); }
.ab-model h4{ margin:12px 0 10px; font-size:1.02rem; }
.ab-model .row{ display:flex; justify-content:space-between; font-size:.86rem; color:var(--muted); padding:5px 0;
  border-top:1px solid rgba(255,255,255,.06); }
.ab-model .row b{ color:#EEF2FB; font-weight:600; }
@media (max-width:1100px){ .ab-models{ grid-template-columns:repeat(2,1fr); } .ab-steps{ grid-template-columns:1fr; } }

/* tabs: a tidy pill bar */
div:has(> [role="tablist"]){ border-bottom:none !important; box-shadow:none !important; }
[role="tablist"]{ gap:8px; padding:6px; border-radius:999px; background:rgba(10,14,26,.7); border:1px solid var(--stroke);
  width:fit-content; max-width:100%; overflow-x:auto; margin-bottom:12px; }
[data-testid="stTab"]{ border:none !important; background:transparent !important; border-radius:999px !important;
  padding:7px 18px !important; color:var(--muted); }
[data-testid="stTab"][aria-selected="true"]{ background:linear-gradient(90deg, rgba(46,230,197,.30), rgba(139,92,246,.30)) !important; color:#fff; }

/* charts and tables sit on a card */
[data-testid="stPlotlyChart"]{ background:rgba(10,14,26,.55); border:1px solid var(--stroke); border-radius:18px; padding:6px; }
[data-testid="stDataFrame"]{ border:1px solid var(--stroke); border-radius:14px; overflow:hidden; }
[data-testid="stExpander"]{ border:1px solid var(--stroke) !important; border-radius:16px !important; background:rgba(10,14,26,.5); }
/* ---------- Clarity layer: bigger text, opaque cards (waves never show through), plain-words callouts ---------- */
.stApp{ font-size:1.03rem; }
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p{ font-size:.92rem !important; color:var(--muted) !important; }
.ab-section h3{ font-size:1.4rem; }
.ab-section .sub{ color:var(--muted); font-size:.95rem; margin:-4px 0 10px; }
[data-testid="stPlotlyChart"], [data-testid="stDataFrame"], [data-testid="stExpander"]{ background:#0B1020 !important; }
.ab-step, .ab-model, .ab-tile{ background:#0B1020 !important; }
.ab-step b{ font-size:1.05rem; } .ab-step span{ font-size:.95rem; line-height:1.5; }
.ab-model .row{ font-size:.93rem; } .ab-tile p{ font-size:.95rem; } .ab-tile h4{ font-size:1.1rem; }

/* gentle one-time entrance for cards (does not loop, so it stays cheap) */
@keyframes riseIn{ from{opacity:0; transform:translateY(12px)} to{opacity:1; transform:none} }
.ab-step, .ab-model, .ab-plain, .ab-headline{ animation:riseIn .55s cubic-bezier(.2,.7,.2,1) both; }
.ab-step:nth-child(2), .ab-model:nth-child(2){ animation-delay:.08s } .ab-step:nth-child(3), .ab-model:nth-child(3){ animation-delay:.16s }
.ab-model:nth-child(4){ animation-delay:.24s }
.ab-step, .ab-model{ transition:transform .3s ease, border-color .3s ease; }
.ab-step:hover, .ab-model:hover{ transform:translateY(-4px); border-color:rgba(46,230,197,.4); }

/* "In plain words" callout under the page title */
.ab-plain{ display:flex; gap:14px; align-items:flex-start; margin:10px 0 18px; padding:16px 20px; border-radius:18px;
  background:linear-gradient(100deg, rgba(46,230,197,.10), rgba(139,92,246,.07)); border:1px solid rgba(46,230,197,.28); }
.ab-plain .ic{ flex:none; width:34px; height:34px; border-radius:11px; display:grid; place-items:center; font-size:1.05rem;
  background:rgba(46,230,197,.16); }
.ab-plain .tx{ font-size:1.02rem; line-height:1.6; color:#E7ECF8; } .ab-plain .tx b{ color:#fff; }

/* big headline result on the home page */
.ab-headline{ position:relative; overflow:hidden; margin:6px 0 20px; padding:26px 28px; border-radius:24px; background:#0B1020;
  border:1px solid rgba(46,230,197,.45); box-shadow:0 24px 60px -34px rgba(46,230,197,.6);
  display:grid; grid-template-columns:auto 1fr; gap:28px; align-items:center; }
.ab-headline::after{ content:""; position:absolute; right:-60px; top:-60px; width:240px; height:240px; border-radius:50%;
  background:radial-gradient(circle, rgba(46,230,197,.22), transparent 70%); }
.ab-headline .big{ font-family:'Space Grotesk','Segoe UI Semibold',system-ui,sans-serif; font-weight:700; font-size:3.4rem; line-height:1;
  background:linear-gradient(100deg,#2EE6C5,#4CC9F0); -webkit-background-clip:text; background-clip:text; color:transparent; }
.ab-headline .big small{ display:block; font-size:.8rem; letter-spacing:.14em; text-transform:uppercase; color:var(--muted);
  -webkit-text-fill-color:var(--muted); margin-top:8px; font-weight:500; }
.ab-headline .msg{ font-size:1.12rem; line-height:1.65; color:#E7ECF8; position:relative; z-index:1; } .ab-headline .msg b{ color:#fff; }
@media (max-width:900px){ .ab-headline{ grid-template-columns:1fr; } }
"""


def badge(label: str, kind: str = "baseline") -> str:
    return f'<span class="ab-badge {kind}">{html.escape(label)}</span>'


def steps(items: list[tuple[str, str]]) -> None:
    body = "".join(f'<div class="ab-step"><div class="n">{i}</div><b>{html.escape(t)}</b><span>{html.escape(d)}</span></div>'
                   for i, (t, d) in enumerate(items, 1))
    st.markdown(f'<div class="ab-steps">{body}</div>', unsafe_allow_html=True)


def model_cards(cards: list[dict]) -> None:
    """cards: name, role ('primary'|'baseline'|'comparison'), role_label, rows [(label, value)]."""
    out = []
    for c in cards:
        rows = "".join(f'<div class="row"><span>{html.escape(a)}</span><b>{html.escape(b)}</b></div>' for a, b in c["rows"])
        out.append(f'<div class="ab-model {c["role"]}">{badge(c["role_label"], c["role"])}<h4>{html.escape(c["name"])}</h4>{rows}</div>')
    st.markdown(f'<div class="ab-models">{"".join(out)}</div>', unsafe_allow_html=True)


def explain(text: str, icon: str = "💡") -> None:
    """A short 'in plain words' callout. `text` may contain <b> tags."""
    st.markdown(f'<div class="ab-plain"><div class="ic">{icon}</div><div class="tx">{text}</div></div>', unsafe_allow_html=True)


def headline(big: str, caption: str, message: str) -> None:
    """The one result a reader should remember: a large number plus one sentence."""
    st.markdown(f'<div class="ab-headline"><div class="big">{html.escape(big)}<small>{html.escape(caption)}</small></div>'
                f'<div class="msg">{message}</div></div>', unsafe_allow_html=True)


GLOSSARY = [
    ("Call budget", "The share of customers the bank agrees to call, for example the top 20%."),
    ("Subscribers found (recall)", "Out of everyone who would say yes, the share you reach by calling only the top of the list."),
    ("Better than random (lift)", "How many times more subscribers you find than by calling customers in random order. 1.5× means 50% more."),
    ("Ranking score (ROC-AUC)", "From 0.5 to 1. How well the model puts likely subscribers above unlikely ones. 0.5 is no better than a coin flip."),
    ("PR-AUC", "A similar score that focuses on the customers who subscribe. Compare it with the overall yes rate."),
    ("Probability accuracy (calibration)", "Whether '30% likely' really means about 30 in 100. The ranking can be good even when probabilities are off."),
    ("Time-ordered test", "The model learns from earlier records and is tested on the latest ones, like real life."),
    ("Factor importance", "How much the ranking gets worse when one column is scrambled. A longer bar means the model relies on it more."),
]


def glossary() -> None:
    with st.expander("Plain-English guide to the terms"):
        st.markdown("\n".join(f"- **{a}**: {b}" for a, b in GLOSSARY))


FRIENDLY = {
    "month": "Month of contact", "pdays": "Days since last contact", "poutcome": "Previous campaign outcome",
    "balance": "Account balance", "marital": "Marital status", "education": "Education", "loan": "Has personal loan",
    "campaign": "Calls this campaign", "previously_contacted": "Contacted before", "default": "Credit in default",
    "previous": "Earlier contacts", "contact": "Contact channel", "job": "Job", "day": "Day of month",
    "housing": "Has housing loan", "age": "Age", "job_group": "Job group", "edu_level": "Education level",
    "recent_contact": "Contacted recently",
}


def friendly(name: str) -> str:
    return FRIENDLY.get(str(name), str(name))


def info_cards(items: list[tuple[str, str, str]]) -> None:
    """A grid of small cards: items = [(icon, title, text)]."""
    cards = "".join(f'<div class="ab-tile"><div class="ico">{i}</div><h4>{html.escape(t)}</h4><p>{html.escape(x)}</p></div>'
                    for i, t, x in items)
    st.markdown(f'<div class="ab-tiles" style="grid-template-columns:repeat(auto-fit,minmax(260px,1fr))">{cards}</div>', unsafe_allow_html=True)


def apply_theme() -> None:
    _register_plotly_template()
    st.markdown(f"<style>{_CSS}{_WAVES_CSS}{_PERF_CSS if PERFORMANCE_MODE else ''}{_DESIGN_CSS}</style>", unsafe_allow_html=True)
    st.html(_AUTO_CLOSE_JS, unsafe_allow_javascript=True)


def hero(title: str, subtitle: str, eyebrow: str = "AlgoBank · Live") -> None:
    st.markdown(
        f"""<div class="ab-hero"><span class="ab-eyebrow"><span class="dot"></span>{html.escape(eyebrow)}</span>
        <div class="ab-title">{html.escape(title)}</div><div class="ab-sub">{html.escape(subtitle)}</div></div>""",
        unsafe_allow_html=True,
    )


def section(title: str) -> None:
    st.markdown(f'<div class="ab-section"><h3>{html.escape(title)}</h3></div>',
                unsafe_allow_html=True)


def note(text: str) -> None:
    st.markdown(f'<div class="ab-note">{text}</div>', unsafe_allow_html=True)


def waiting(file: str, owner: str, due: str) -> None:
    st.markdown(
        f"""<div class="ab-wait"><div class="ring"></div><div>
        <b>Waiting for <code>{html.escape(file)}</code></b><br>
        <small>From {html.escape(owner)} · expected {html.escape(due)}. Drop it into <code>outputs/</code>
        and this section comes alive automatically.</small></div></div>""",
        unsafe_allow_html=True,
    )


def kpi_row(items: list[dict], height: int = 150) -> None:
    """Animated KPI cards with count-up numbers.

    items: [{"label": str, "value": float, "fmt": "int"|"pct"|"x"|"dec"|"dec3", "sub": str (optional),
             "color": hex (optional)}]
    """
    payload = json.dumps(items)
    components.html(
        f"""
<html><head><style>
body{{margin:0;background:transparent;font-family:'Segoe UI',system-ui,sans-serif;}}
.row{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:14px;padding:4px 2px 18px;}}
.card{{position:relative;overflow:hidden;padding:18px 20px;border-radius:20px;background:rgba(12,16,28,.9);
  border:1px solid rgba(255,255,255,.09);opacity:0;transform:translateY(16px);
  animation:in .8s cubic-bezier(.2,.7,.2,1) forwards;transition:transform .35s, box-shadow .35s, border-color .35s;}}
.card:hover{{transform:translateY(-4px)!important;border-color:var(--c);box-shadow:0 18px 50px -22px var(--c);}}
.card::after{{content:"";position:absolute;right:-30px;top:-30px;width:110px;height:110px;border-radius:50%;
  background:radial-gradient(circle,var(--c),transparent 70%);opacity:.22;}}
@keyframes in{{to{{opacity:1;transform:none}}}}
@keyframes float{{50%{{transform:translate(-14px,12px) scale(1.15)}}}}
.lab{{color:#A8B1C9;font-size:.78rem;letter-spacing:.1em;text-transform:uppercase;}}
.val{{font-family:'Space Grotesk','Segoe UI Semibold','Segoe UI',system-ui,sans-serif;font-weight:700;font-size:clamp(1.7rem,6vw,2.3rem);color:#F4F7FF;margin-top:6px;}}
.sub{{font-size:.88rem;color:var(--c);margin-top:3px;}}
.line{{position:absolute;left:0;bottom:0;height:3px;width:0;background:linear-gradient(90deg,var(--c),transparent);
  animation:grow 1.6s .3s cubic-bezier(.2,.7,.2,1) forwards;}}
@keyframes grow{{to{{width:100%}}}}
</style></head><body><div class="row" id="r"></div>
<script>
const items={payload}; const cols=["#2EE6C5","#8B5CF6","#FFB547","#4CC9F0","#FF6B8B"];
const r=document.getElementById('r');
const f=(v,t)=>t==='pct'?(v*100).toFixed(1)+'%':t==='x'?v.toFixed(2)+'×':t==='dec'?v.toFixed(2):t==='dec3'?v.toFixed(3):Math.round(v).toLocaleString('en-US');
items.forEach((it,i)=>{{const c=document.createElement('div');c.className='card';
  c.style.setProperty('--c',it.color||cols[i%cols.length]);c.style.animationDelay=(i*0.09)+'s';
  c.innerHTML=`<div class="lab">${{it.label}}</div><div class="val">0</div>${{it.sub?`<div class="sub">${{it.sub}}</div>`:''}}<div class="line"></div>`;
  r.appendChild(c);const el=c.querySelector('.val');const t0=performance.now()+i*90,d=1400;
  const tick=n=>{{const p=Math.min(Math.max((n-t0)/d,0),1),e=1-Math.pow(1-p,4);el.textContent=f(it.value*e,it.fmt);if(p<1)requestAnimationFrame(tick);}};
  requestAnimationFrame(tick);}});
const fit=()=>{{try{{const h=document.getElementById('r').getBoundingClientRect().height+26;const fe=window.frameElement;if(fe){{fe.style.height=h+'px';fe.height=h;let n=fe.parentElement,k=0;while(n&&k<3&&!n.matches('[data-testid="stElementContainer"]')){{n.style.height=h+'px';n=n.parentElement;k++;}}if(n){{n.style.height=h+'px';n.style.minHeight=h+'px';}}}}}}catch(e){{}}}};
fit(); window.addEventListener('resize',fit); setTimeout(fit,300); setTimeout(fit,1200);
</script></body></html>""",
        height=height,
    )


def tiles(items: list[dict]) -> None:
    """Feature tiles for the home page. items: [{icon,title,text,ready: bool}]"""
    cards = "".join(
        f'<div class="ab-tile"><span class="st {"on" if t["ready"] else "off"}">'
        f'{"live" if t["ready"] else "waiting"}</span><div class="ico">{t["icon"]}</div>'
        f'<h4>{html.escape(t["title"])}</h4><p>{html.escape(t["text"])}</p></div>'
        for t in items
    )
    st.markdown(f'<div class="ab-tiles">{cards}</div>', unsafe_allow_html=True)
