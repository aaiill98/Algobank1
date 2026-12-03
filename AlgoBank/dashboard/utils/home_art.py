"""Original illustrations and layout pieces for the home page (inline SVG, no external images, no extra downloads)."""
import base64
import html
from pathlib import Path

import streamlit as st

_ASSETS = Path(__file__).resolve().parents[1] / "static"
_URI: dict = {}


def uri(name: str) -> str:
    """Image from dashboard/static. Served as a normal file (fast, cached by the browser) when static serving is on,
    otherwise embedded inline so the page still works when the app is started from another folder."""
    try:
        # On Streamlit Community Cloud the app runs from /mount/src and static files are not reliably served: embed the images.
        if st.get_option("server.enableStaticServing") and not Path("/mount/src").exists():
            return f"/app/static/{name}"
    except Exception:
        pass
    if name not in _URI:
        mime = "png" if name.endswith(".png") else "jpeg"
        _URI[name] = f"data:image/{mime};base64," + base64.b64encode((_ASSETS / name).read_bytes()).decode()
    return _URI[name]


TEAL, VIOLET, AMBER, SKY, CORAL = "#2EE6C5", "#8B5CF6", "#FFB547", "#4CC9F0", "#FF6B8B"

# Add the team's names here, e.g. [("Full name", "Role"), ...]. The "Meet the team" block appears only when this is filled.
TEAM: list[tuple[str, str]] = []

_CSS = """
.hm-hero{ display:grid; grid-template-columns:1.05fr .95fr; gap:28px; align-items:center; padding:4px 0 8px; }
.hm-art{ width:100%; height:auto; display:block; }
.hm-float{ animation:hmFloat 6s ease-in-out infinite; } .hm-float.b{ animation-duration:7.5s; animation-delay:-2s; }
.hm-float.c{ animation-duration:9s; animation-delay:-4s; }
@keyframes hmFloat{ 0%,100%{ transform:translateY(0);} 50%{ transform:translateY(-9px);} }
.hm-pulse{ animation:hmPulse 2.4s ease-in-out infinite; transform-origin:center; transform-box:fill-box; }
@keyframes hmPulse{ 0%,100%{ opacity:.55; transform:scale(1);} 50%{ opacity:1; transform:scale(1.18);} }
.hm-draw{ stroke-dasharray:420; stroke-dashoffset:420; animation:hmDraw 2.6s .3s ease forwards; }
@keyframes hmDraw{ to{ stroke-dashoffset:0; } }
.hm-cta{ display:flex; gap:10px; flex-wrap:wrap; margin-top:18px; }
.hm-chip{ display:inline-flex; align-items:center; gap:8px; padding:8px 14px; border-radius:999px; font-size:.86rem;
  background:#0B1020; border:1px solid var(--stroke); color:#E9EEFF; }
.hm-chip i{ width:8px; height:8px; border-radius:50%; background:var(--teal); box-shadow:0 0 10px var(--teal); }

.hm-banner{ position:relative; border-radius:28px; overflow:hidden; min-height:460px; border:1px solid var(--stroke);
  box-shadow:0 30px 80px -40px rgba(46,230,197,.45); margin:4px 0 14px; }
.hm-banner > svg{ position:absolute; inset:0; width:100%; height:100%; }
.hm-banner .scrim{ position:absolute; inset:0; background:linear-gradient(90deg,rgba(6,9,20,.94) 0%,rgba(6,9,20,.78) 38%,rgba(6,9,20,0) 70%); }
.hm-banner .txt{ position:relative; z-index:2; padding:44px 48px; max-width:640px; }
.hm-banner .ab-hero{ padding:0; }
.hm-banner .ab-title{ font-size:clamp(2.2rem,4.2vw,3.5rem); }
@media (max-width:900px){ .hm-banner .scrim{ background:rgba(6,9,20,.82); } .hm-banner .txt{ padding:28px 22px; } }
.hm-band{ display:grid; grid-template-columns:minmax(240px,.8fr) 1.2fr; gap:26px; align-items:center; padding:14px; border-radius:24px;
  background:#0B1020; border:1px solid var(--stroke); margin:6px 0 14px; }
.hm-band.flip{ grid-template-columns:1.2fr minmax(240px,.8fr); } .hm-band.flip img{ order:2; }
.hm-band img{ width:100%; display:block; border-radius:18px; }
.hm-band h4{ margin:0 0 8px !important; padding:0 !important; font-size:1.3rem; } .hm-band p{ color:var(--muted); font-size:1rem; line-height:1.65; margin:0 0 8px; }
.hm-band b{ color:#EAF0FF; } .hm-band .pad{ padding:10px 18px 10px 8px; }
.hm-strip{ height:120px; border-radius:22px; margin:2px 0 16px; border:1px solid var(--stroke); }
.hm-node img{ width:132px; height:auto; border-radius:16px; margin-bottom:10px; }
.hm-page .thumb{ padding:0 !important; background:#0A1426 !important; } .hm-page .thumb img{ width:100%; height:138px; object-fit:cover; display:block; }

/* ---- scroll reveal: blocks rise and fade in as they enter the screen (Chromium, Edge, Safari 26+; others simply show everything) ---- */
@supports (animation-timeline: view()){
  .hm-lead,.hm-card,.hm-band,.hm-node,.hm-mod,.hm-page,.hm-person,.hm-strip{
    animation:hmReveal linear both; animation-timeline:view(); animation-range:entry 0% entry 60%; }
  .hm-flow>*:nth-child(2),.hm-mods>*:nth-child(2),.hm-tour>*:nth-child(2),.hm-split>*:nth-child(2){ animation-range:entry 6% entry 66%; }
  .hm-flow>*:nth-child(3),.hm-mods>*:nth-child(3),.hm-tour>*:nth-child(3){ animation-range:entry 12% entry 72%; }
  .hm-flow>*:nth-child(4),.hm-mods>*:nth-child(4),.hm-tour>*:nth-child(4){ animation-range:entry 18% entry 78%; }
  .hm-tour>*:nth-child(n+5){ animation-range:entry 8% entry 68%; }
  @keyframes hmReveal{ from{ opacity:0; transform:translateY(42px) scale(.975);} to{ opacity:1; transform:none; } }
}
.hm-split{ display:grid; grid-template-columns:1fr 1fr; gap:18px; align-items:stretch; }
.hm-card{ padding:22px 24px; border-radius:22px; background:#0B1020; border:1px solid var(--stroke); }
.hm-card h4{ margin:0 0 8px; font-size:1.15rem; } .hm-card p, .hm-card li{ color:var(--muted); font-size:.98rem; line-height:1.6; }
.hm-card ul{ margin:8px 0 0 18px; padding:0; } .hm-card li{ margin:4px 0; } .hm-card b{ color:#EAF0FF; }
.hm-card h4,.hm-mod h4,.hm-page h4{ padding:0 !important; margin:0 0 6px !important; line-height:1.3; }
.hm-lead{ font-size:1.12rem; line-height:1.7; color:#D7DEF5; max-width:900px; }
.hm-lead b{ color:var(--teal); }

.hm-flow{ display:grid; grid-template-columns:repeat(4,1fr); gap:14px; position:relative; }
.hm-node{ position:relative; padding:20px 18px; border-radius:20px; background:#0B1020; border:1px solid var(--stroke); text-align:center; }
.hm-node svg{ width:62px; height:62px; margin-bottom:6px; }
.hm-node b{ display:block; font-size:1.05rem; margin-bottom:4px; } .hm-node span{ color:var(--muted); font-size:.92rem; line-height:1.5; }
.hm-node .no{ position:absolute; top:12px; left:14px; font-family:'Space Grotesk',sans-serif; font-weight:700; color:var(--teal); font-size:.8rem; }
.hm-node:not(:last-child)::after{ content:"›"; position:absolute; right:-13px; top:42%; font-size:1.9rem; color:var(--teal); opacity:.8; z-index:2; }

.hm-mods{ display:grid; grid-template-columns:repeat(2,1fr); gap:16px; }
.hm-mod{ display:grid; grid-template-columns:96px 1fr; gap:16px; padding:20px; border-radius:22px; background:#0B1020; border:1px solid var(--stroke); }
.hm-mod.primary{ border-color:rgba(46,230,197,.55); box-shadow:0 0 0 1px rgba(46,230,197,.15), 0 12px 40px -18px rgba(46,230,197,.5); }
.hm-mod svg{ width:96px; height:96px; } .hm-mod h4{ margin:2px 0 4px; font-size:1.12rem; } .hm-mod p{ margin:0 0 8px; color:var(--muted); font-size:.93rem; line-height:1.5; }
.hm-stats{ display:flex; gap:16px; flex-wrap:wrap; } .hm-stats div{ font-size:.78rem; color:var(--muted); }
.hm-stats b{ display:block; font-family:'Space Grotesk',sans-serif; font-size:1.2rem; color:#fff; }

.hm-tour{ display:grid; grid-template-columns:repeat(auto-fit,minmax(250px,1fr)); gap:16px; }
.hm-page{ border-radius:22px; background:#0B1020; border:1px solid var(--stroke); overflow:hidden; transition:transform .25s ease, border-color .25s ease; }
.hm-page:hover{ transform:translateY(-6px); border-color:rgba(46,230,197,.6); }
.hm-page .thumb{ background:linear-gradient(160deg,#111936,#0A0F22); padding:14px 14px 6px; border-bottom:1px solid var(--stroke); }
.hm-page .thumb svg{ width:100%; height:92px; display:block; }
.hm-page .body{ padding:14px 18px 18px; } .hm-page h4{ margin:0 0 4px; font-size:1.08rem; }
.hm-page p{ margin:0 0 8px; color:var(--muted); font-size:.92rem; line-height:1.5; }
.hm-page .for{ font-size:.74rem; letter-spacing:.1em; text-transform:uppercase; color:var(--teal); }

.hm-chips{ display:flex; gap:8px; flex-wrap:wrap; margin-top:10px; }
.hm-team{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:14px; }
.hm-person{ padding:18px; border-radius:20px; background:#0B1020; border:1px solid var(--stroke); text-align:center; }
.hm-person .av{ width:58px; height:58px; margin:0 auto 10px; border-radius:50%; display:grid; place-items:center; font-weight:700; color:#07130F;
  font-family:'Space Grotesk',sans-serif; background:linear-gradient(135deg,#2EE6C5,#8B5CF6); }
.hm-person span{ color:var(--muted); font-size:.88rem; }

@media (max-width:1100px){ .hm-hero,.hm-split,.hm-mods{ grid-template-columns:1fr; } .hm-flow{ grid-template-columns:repeat(2,1fr); }
  .hm-node:not(:last-child)::after{ display:none; } }
@media (prefers-reduced-motion:reduce){ .hm-lead,.hm-card,.hm-band,.hm-node,.hm-mod,.hm-page,.hm-person,.hm-strip{ animation:none !important; }
  .hm-float,.hm-pulse,.hm-draw{ animation:none !important; stroke-dashoffset:0; } }
"""


def inject() -> None:
    st.markdown(f"<style>{_CSS}</style>", unsafe_allow_html=True)


_DEFS = f"""<defs>
<linearGradient id="gT" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{TEAL}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>
<linearGradient id="gV" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{VIOLET}"/><stop offset="1" stop-color="{SKY}"/></linearGradient>
<radialGradient id="gBg" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{VIOLET}" stop-opacity=".30"/><stop offset="1" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
</defs>"""


def hero_art(share: str, lift: str) -> str:
    """Hero illustration: a ranked customer list with the best prospects lit up, plus two floating result chips."""
    rows, widths = "", [168, 142, 116, 88, 62]
    for i, w in enumerate(widths):
        y = 112 + i * 54
        hot = i < 2
        rows += (
            f'<rect x="96" y="{y}" width="318" height="44" rx="14" fill="#0E1530" stroke="{TEAL if hot else "#26305A"}" stroke-opacity="{.9 if hot else .8}"/>'
            f'<circle cx="124" cy="{y + 22}" r="13" fill="{"url(#gT)" if hot else "#26305A"}"/>'
            f'<circle cx="124" cy="{y + 18}" r="4.5" fill="#07130F" fill-opacity="{.85 if hot else .35}"/>'
            f'<path d="M115 {y + 30} q9 -9 18 0" fill="#07130F" fill-opacity="{.85 if hot else .35}"/>'
            f'<rect x="150" y="{y + 15}" width="{w}" height="14" rx="7" fill="{"url(#gT)" if hot else "#33407A"}" fill-opacity="{1 if hot else .75}"/>'
            + (f'<g class="hm-pulse"><circle cx="388" cy="{y + 22}" r="14" fill="{TEAL}" fill-opacity=".2"/><circle cx="388" cy="{y + 22}" r="9" fill="{TEAL}"/>'
               f'<path d="M384.5 {y + 18.5} h2.2 l1 2.6 -1.2 1 a6 6 0 0 0 2.6 2.6 l1 -1.2 2.6 1 v2.2 a1.8 1.8 0 0 1 -1.9 1.8 a9 9 0 0 1 -6.3 -9.2 a1.8 1.8 0 0 1 -0 0z" fill="#07130F"/></g>' if hot else
               f'<circle cx="388" cy="{y + 22}" r="6" fill="none" stroke="#33407A" stroke-width="2"/>')
        )
    return f"""<svg class="hm-art" viewBox="0 0 520 440" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Ranked customer list">{_DEFS}
<circle cx="260" cy="230" r="215" fill="url(#gBg)"/>
<g class="hm-float"><rect x="76" y="58" width="358" height="318" rx="26" fill="#0A0F22" stroke="#2B3668" stroke-width="1.4"/>
<rect x="96" y="76" width="120" height="14" rx="7" fill="#33407A"/><rect x="226" y="76" width="44" height="14" rx="7" fill="{TEAL}" fill-opacity=".6"/>{rows}</g>
<g class="hm-float b"><rect x="330" y="14" width="168" height="62" rx="18" fill="#0E1530" stroke="{TEAL}"/>
<text x="346" y="43" font-family="Space Grotesk,Segoe UI,sans-serif" font-size="24" font-weight="700" fill="#fff">{html.escape(share)}</text>
<text x="346" y="62" font-family="Segoe UI,sans-serif" font-size="11.5" fill="#A8B1C9">of subscribers reached</text></g>
<g class="hm-float c"><rect x="14" y="340" width="150" height="62" rx="18" fill="#0E1530" stroke="{VIOLET}"/>
<text x="30" y="369" font-family="Space Grotesk,Segoe UI,sans-serif" font-size="24" font-weight="700" fill="#fff">{html.escape(lift)}</text>
<text x="30" y="388" font-family="Segoe UI,sans-serif" font-size="11.5" fill="#A8B1C9">better than random</text></g>
</svg>"""


def compare_art(yes_total: int, top_yes: int) -> str:
    """100 customers as dots. Left: random 20 calls. Right: the model's top 20 calls. Teal = would subscribe."""
    cols, size, gap = 10, 17, 8
    random_yes = {3, 17, 25, 31, 38, 44, 52, 60, 67, 73, 81, 90, 96}
    left_yes = set(sorted(random_yes)[:yes_total])
    # right: `top_yes` inside the top 20, remaining yes spread below
    right_yes = set(range(0, 20, 5))
    right_yes = set(sorted([1, 6, 9, 14, 17, 3, 12, 18])[:top_yes])
    rest = [24, 33, 41, 49, 57, 64, 72, 79, 85, 93, 97, 88, 69, 55, 38, 28]
    for r in rest:
        if len(right_yes) >= yes_total:
            break
        right_yes.add(r)

    def grid(yes: set, x0: int) -> str:
        out = ""
        for i in range(100):
            r, c = divmod(i, cols)
            cx, cy = x0 + c * (size + gap), 40 + r * (size + gap)
            fill = TEAL if i in yes else "#2B3668"
            out += f'<circle cx="{cx}" cy="{cy}" r="{size / 2 - 1.5}" fill="{fill}" fill-opacity="{1 if i in yes else .9}"/>'
        return out

    w = cols * (size + gap)
    hl = 2 * (size + gap) + 4
    left = (f'<rect x="{18 - size / 2}" y="{40 - size / 2 - 3}" width="{w}" height="{hl}" rx="12" fill="none" stroke="{AMBER}" stroke-dasharray="5 5"/>')
    right = (f'<rect x="{338 - size / 2}" y="{40 - size / 2 - 3}" width="{w}" height="{hl}" rx="12" fill="{TEAL}" fill-opacity=".08" stroke="{TEAL}"/>')
    lcount = len([i for i in left_yes if i < 20])
    return f"""<svg class="hm-art" viewBox="0 0 640 330" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Random calling versus ranked calling">
<text x="18" y="18" font-family="Space Grotesk,Segoe UI,sans-serif" font-size="15" font-weight="700" fill="#EAF0FF">Calling at random</text>
<text x="338" y="18" font-family="Space Grotesk,Segoe UI,sans-serif" font-size="15" font-weight="700" fill="{TEAL}">Calling the model's top picks</text>
{left}{grid(left_yes, 18)}{right}{grid(right_yes, 338)}
<text x="18" y="318" font-family="Segoe UI,sans-serif" font-size="12.5" fill="#A8B1C9">Same 20 calls: about {max(lcount, round(yes_total * .2))} subscribers found</text>
<text x="338" y="318" font-family="Segoe UI,sans-serif" font-size="12.5" fill="#A8B1C9">Same 20 calls: about {top_yes} subscribers found</text>
</svg>"""


def _icon(kind: str) -> str:
    s = 'viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="3"'
    if kind == "data":
        return (f'<svg {s}><defs><linearGradient id="i1" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{TEAL}"/><stop offset="1" stop-color="{SKY}"/></linearGradient></defs>'
                f'<ellipse cx="32" cy="16" rx="18" ry="7" stroke="url(#i1)"/><path d="M14 16v14c0 4 8 7 18 7s18-3 18-7V16M14 30v14c0 4 8 7 18 7s18-3 18-7V30" stroke="url(#i1)"/></svg>')
    if kind == "brain":
        nodes = [(14, 20), (14, 44), (32, 14), (32, 32), (32, 50), (50, 32)]
        lines = "".join(f'<path d="M{a[0]} {a[1]} L{b[0]} {b[1]}" stroke="{VIOLET}" stroke-opacity=".55" stroke-width="1.6"/>'
                        for a, b in [((14, 20), (32, 14)), ((14, 20), (32, 32)), ((14, 44), (32, 32)), ((14, 44), (32, 50)),
                                     ((32, 14), (50, 32)), ((32, 32), (50, 32)), ((32, 50), (50, 32))])
        dots = "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{VIOLET}" stroke="none"/>' for x, y in nodes)
        return f'<svg {s}>{lines}{dots}</svg>'
    if kind == "rank":
        return (f'<svg {s}><rect x="10" y="12" width="44" height="9" rx="4.5" stroke="{TEAL}"/><rect x="10" y="28" width="32" height="9" rx="4.5" stroke="{SKY}"/>'
                f'<rect x="10" y="44" width="20" height="9" rx="4.5" stroke="{VIOLET}"/></svg>')
    if kind == "phone":
        return (f'<svg {s}><path d="M20 10h8l4 11-5 4a24 24 0 0 0 12 12l4-5 11 4v8a5 5 0 0 1-5 5C30 49 15 34 15 15a5 5 0 0 1 5-5z" stroke="{AMBER}"/></svg>')
    return ""


def flow() -> str:
    items = [("p_data", "Customer data", "Past campaign calls and customer details, cleaned and checked."),
             ("p_modeling", "Model predicts", "Each customer gets a score: how likely to say yes."),
             ("p_ranking", "Ranked list", "Customers sorted from most to least likely."),
             ("p_campaign", "Smart calling", "Call from the top, as far as the budget allows.")]
    return '<div class="hm-flow">' + "".join(
        f'<div class="hm-node"><span class="no">0{i + 1}</span><img src="{uri(k + ".png")}" alt=""><b>{t}</b><span>{d}</span></div>'
        for i, (k, t, d) in enumerate(items)) + "</div>"


def band(img: str, title: str, text_html: str, flip: bool = False) -> str:
    return (f'<div class="hm-band{" flip" if flip else ""}"><img src="{uri(img)}" alt=""><div class="pad"><h4>{html.escape(title)}</h4>{text_html}</div></div>')


def strip(img: str) -> str:
    return f'<div class="hm-strip" style="background:url({uri(img)}) center/cover no-repeat"></div>'


def _model_icon(kind: str) -> str:
    s = 'viewBox="0 0 96 96" xmlns="http://www.w3.org/2000/svg" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "lr":
        return (f'<svg {s}><path d="M10 82 H86 M10 82 V12" stroke="#33407A" stroke-width="2"/>'
                f'<path d="M12 76 C 38 76, 40 70, 48 46 S 60 18, 86 16" stroke="{VIOLET}" stroke-width="4"/>'
                f'<circle cx="48" cy="46" r="5" fill="{VIOLET}"/><path d="M12 46 H86" stroke="#33407A" stroke-dasharray="4 5"/></svg>')
    return (f'<svg {s}><path d="M10 86 H88" stroke="#33407A" stroke-width="2"/>'
            + "".join(f'<rect x="{14 + i * 18}" y="{80 - h}" width="13" height="{h}" rx="4" fill="{c}"/>'
                      for i, (h, c) in enumerate([(14, "#1B6E63"), (28, "#25A18E"), (46, "#2EE6C5"), (64, "#7FF3DD")])) + "</svg>")


_MODEL_TEXT = {
    "catboost": ("Trees built one after another, each fixing the mistakes of the one before. Our main model: it ranks customers best for the team's call list.", "cat"),
    "logistic": ("A simple, transparent starting point: each customer detail adds to or lowers the score. Used as the yardstick.", "lr"),
}


def model_gallery(models: list[dict]) -> str:
    """models: [{name, role('primary'|'baseline'|'comparison'), role_label, recall, lift, roc}]"""
    out = ""
    for m in models:
        key = next((k for k in _MODEL_TEXT if k in m["name"].lower()), "catboost")
        text, icon = _MODEL_TEXT[key]
        out += (f'<div class="hm-mod {"primary" if m["role"] == "primary" else ""}">{_model_icon(icon)}<div>'
                f'<span class="ab-badge {m["role"]}">{html.escape(m["role_label"])}</span>'
                f'<h4>{html.escape(m["name"])}</h4><p>{text}</p>'
                f'<div class="hm-stats"><div><b>{m["recall"]}</b>subscribers found</div><div><b>{m["lift"]}</b>vs random</div>'
                f'<div><b>{m["roc"]}</b>ranking score</div></div></div></div>')
    return f'<div class="hm-mods">{out}</div>'


def _thumb(kind: str) -> str:
    s = 'viewBox="0 0 240 92" xmlns="http://www.w3.org/2000/svg" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    if kind == "list":
        return f'<svg {s}>' + "".join(
            f'<rect x="12" y="{8 + i * 21}" width="216" height="16" rx="8" fill="#16204A"/><rect x="12" y="{8 + i * 21}" width="{200 - i * 38}" height="16" rx="8" fill="{TEAL if i < 2 else "#3B4A8F"}" fill-opacity="{1 if i < 2 else .8}"/>'
            for i in range(4)) + "</svg>"
    if kind == "money":
        return (f'<svg {s}><path d="M10 80 H230" stroke="#2B3668"/><path d="M12 76 C 60 70, 90 60, 120 40 S 190 14, 228 10" stroke="{TEAL}" stroke-width="3.4"/>'
                f'<path d="M12 76 L228 38" stroke="{AMBER}" stroke-width="2.4" stroke-dasharray="6 6"/></svg>')
    if kind == "bars":
        return f'<svg {s}>' + "".join(
            f'<rect x="{14 + i * 29}" y="{84 - h}" width="20" height="{h}" rx="5" fill="{c}"/>'
            for i, (h, c) in enumerate([(30, SKY), (52, SKY), (40, SKY), (70, TEAL), (46, SKY), (34, SKY), (58, SKY), (24, SKY)])) + "</svg>"
    if kind == "models":
        return (f'<svg {s}>' + "".join(
            f'<rect x="{16 + i * 56}" y="{70 - h}" width="40" height="{h}" rx="7" fill="{c}"/>'
            for i, (h, c) in enumerate([(54, TEAL), (40, VIOLET), (36, AMBER), (46, SKY)])) + "</svg>")
    if kind == "eye":
        return (f'<svg {s}><path d="M20 46 C 60 6, 180 6, 220 46 C 180 86, 60 86, 20 46z" stroke="{VIOLET}" stroke-width="3.4"/>'
                f'<circle cx="120" cy="46" r="17" fill="{VIOLET}" fill-opacity=".35" stroke="{TEAL}" stroke-width="3"/><circle cx="120" cy="46" r="6" fill="{TEAL}"/></svg>')
    if kind == "check":
        return (f'<svg {s}><rect x="64" y="8" width="112" height="76" rx="14" stroke="#33407A" stroke-width="2.4"/>'
                f'<path d="M92 48 l18 18 l38 -40" stroke="{TEAL}" stroke-width="6"/></svg>')
    return (f'<svg {s}><rect x="22" y="12" width="150" height="26" rx="13" fill="#16204A"/><rect x="68" y="50" width="150" height="26" rx="13" fill="{VIOLET}" fill-opacity=".55"/>'
            f'<circle cx="44" cy="25" r="5" fill="{TEAL}"/><circle cx="196" cy="63" r="5" fill="{AMBER}"/></svg>')


def tour(pages: list[dict]) -> str:
    """pages: [{img, title, text, who}]"""
    return '<div class="hm-tour">' + "".join(
        f'<div class="hm-page"><div class="thumb"><img src="{uri(p["img"])}" alt="" style="object-fit:{"contain" if p["img"].endswith("png") else "cover"}"></div><div class="body"><span class="for">{html.escape(p["who"])}</span>'
        f'<h4>{html.escape(p["title"])}</h4><p>{html.escape(p["text"])}</p></div></div>' for p in pages) + "</div>"


def team_block() -> str:
    if not TEAM:
        return ""
    return '<div class="hm-team">' + "".join(
        f'<div class="hm-person"><div class="av">{html.escape("".join(w[0] for w in n.split()[:2]).upper())}</div><b>{html.escape(n)}</b><br><span>{html.escape(r)}</span></div>'
        for n, r in TEAM) + "</div>"


def banner_art(share: str, lift: str) -> str:
    """Wide banner scene: night city skyline with a bank building, signal rings, a ranked card and two result chips."""
    import random
    rnd = random.Random(7)
    far, near, wins = "", "", ""
    x = 0
    while x < 1440:
        w = rnd.randint(38, 80); h = rnd.randint(90, 210)
        far += f'<rect x="{x}" y="{460 - h}" width="{w}" height="{h}" fill="#101838" fill-opacity=".9"/>'
        x += w + rnd.randint(0, 6)
    x = -10
    while x < 1440:
        w = rnd.randint(46, 96); h = rnd.randint(60, 150)
        near += f'<rect x="{x}" y="{460 - h}" width="{w}" height="{h}" fill="#0A0F26"/>'
        for wy in range(460 - h + 12, 452, 22):
            for wx in range(x + 8, x + w - 10, 16):
                if rnd.random() < .22:
                    wins += f'<rect x="{wx}" y="{wy}" width="6" height="9" rx="1.5" fill="{AMBER if rnd.random() < .5 else TEAL}" fill-opacity="{rnd.choice([.35, .55, .8])}"/>'
        x += w + rnd.randint(2, 10)
    cols = "".join(f'<rect x="{1010 + i * 34}" y="258" width="14" height="150" rx="3" fill="#16204A" stroke="{TEAL}" stroke-opacity=".5"/>' for i in range(6))
    bank = (f'<g><path d="M990 250 L1115 188 L1240 250 Z" fill="#16204A" stroke="{TEAL}" stroke-opacity=".7" stroke-width="2"/>'
            f'<rect x="996" y="250" width="238" height="10" fill="#1B2757"/>{cols}<rect x="990" y="408" width="250" height="16" fill="#1B2757"/>'
            f'<circle cx="1115" cy="230" r="9" fill="none" stroke="{TEAL}" stroke-width="2"/></g>')
    rings = "".join(f'<circle class="hm-pulse" style="animation-delay:{i * .6}s" cx="1115" cy="150" r="{22 + i * 22}" fill="none" stroke="{TEAL}" stroke-opacity="{.5 - i * .12}" stroke-width="1.6"/>' for i in range(3))
    stars = "".join(f'<circle cx="{rnd.randint(0, 1440)}" cy="{rnd.randint(8, 200)}" r="{rnd.choice([.8, 1.1, 1.5])}" fill="#fff" fill-opacity="{rnd.choice([.25, .45, .7])}"/>' for _ in range(70))
    rows = ""
    for i, w in enumerate([150, 120, 92, 66]):
        y = 78 + i * 46
        hot = i < 2
        rows += (f'<rect x="772" y="{y}" width="262" height="38" rx="12" fill="#0E1530" fill-opacity=".92" stroke="{TEAL if hot else "#2B3668"}"/>'
                 f'<circle cx="796" cy="{y + 19}" r="11" fill="{"url(#gT)" if hot else "#2B3668"}"/>'
                 f'<rect x="818" y="{y + 12}" width="{w}" height="13" rx="6.5" fill="{"url(#gT)" if hot else "#33407A"}"/>'
                 + (f'<circle cx="1010" cy="{y + 19}" r="8" fill="{TEAL}"/>' if hot else ""))
    return f"""<svg viewBox="0 0 1440 460" preserveAspectRatio="xMaxYMid slice" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="City skyline with a bank and a ranked call list">{_DEFS}
<defs><linearGradient id="gSky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070B1C"/><stop offset=".6" stop-color="#1A1446"/><stop offset="1" stop-color="#0F2A52"/></linearGradient>
<radialGradient id="gGlow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{TEAL}" stop-opacity=".45"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient></defs>
<rect width="1440" height="460" fill="url(#gSky)"/><circle cx="1115" cy="260" r="320" fill="url(#gGlow)"/>{stars}{far}{bank}{rings}{near}{wins}
<g class="hm-float b"><rect x="1190" y="70" width="190" height="66" rx="18" fill="#0E1530" stroke="{TEAL}"/>
<text x="1208" y="102" font-family="Space Grotesk,Segoe UI,sans-serif" font-size="28" font-weight="700" fill="#fff">{html.escape(share)}</text>
<text x="1208" y="124" font-family="Segoe UI,sans-serif" font-size="13" fill="#A8B1C9">of subscribers reached</text></g>
<g class="hm-float c"><rect x="1230" y="300" width="170" height="66" rx="18" fill="#0E1530" stroke="{VIOLET}"/>
<text x="1248" y="332" font-family="Space Grotesk,Segoe UI,sans-serif" font-size="28" font-weight="700" fill="#fff">{html.escape(lift)}</text>
<text x="1248" y="354" font-family="Segoe UI,sans-serif" font-size="13" fill="#A8B1C9">better than random</text></g>
</svg>"""
