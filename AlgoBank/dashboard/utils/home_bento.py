"""Home page layout: one idea per row, same spacing and same card style everywhere."""
import html

import streamlit as st

from utils.home_art import uri

_CSS = """
.bn-hero{ position:relative; border-radius:28px; overflow:hidden; min-height:400px; border:1px solid rgba(46,230,197,.25);
  background:linear-gradient(135deg,#0A1B33,#0B1230); box-shadow:0 30px 90px -45px rgba(46,230,197,.55); margin:2px 0 14px; display:flex; align-items:center; }
.bn-hero::before{ content:""; position:absolute; right:0; top:0; bottom:0; aspect-ratio:1054/732; background:linear-gradient(90deg,#0B1B30 0%,#0B1B30 8%,rgba(11,27,48,0) 52%),url(__HERO__) center/100% 100% no-repeat;
  }
.bn-hero .txt{ padding:40px 48px; max-width:600px; position:relative; z-index:2; }
.bn-logo{ display:flex; align-items:center; gap:10px; margin-bottom:16px; font-family:'Space Grotesk',sans-serif; font-weight:700; font-size:1.2rem; color:#fff; }
.bn-logo svg{ width:30px; height:30px; }
.bn-hello{ font-size:.78rem; letter-spacing:.32em; color:#2EE6C5; font-weight:600; margin-bottom:12px; }
.bn-h1{ font-family:'Space Grotesk','Segoe UI',sans-serif; font-weight:700; font-size:clamp(2rem,3.6vw,3.2rem); line-height:1.08; letter-spacing:-.02em; color:#fff; }
.bn-h1 em{ font-style:normal; color:#2EE6C5; }
.bn-p{ color:#C3CBE3; font-size:1.08rem; line-height:1.65; margin:0 !important; padding-top:0; max-width:500px; }

[data-testid="stPageLink"] a{ border-radius:14px !important; padding:10px 18px !important; background:#0B1020 !important; border:1px solid rgba(255,255,255,.14) !important; transition:all .25s ease; }
[data-testid="stPageLink"] a:hover{ border-color:#2EE6C5 !important; transform:translateY(-2px); }
[data-testid="stColumn"]:first-child [data-testid="stPageLink"] a{ background:linear-gradient(90deg,#2EE6C5,#4CC9F0) !important; border:none !important; }
[data-testid="stColumn"]:first-child [data-testid="stPageLink"] a *{ color:#06221C !important; font-weight:700 !important; }

/* crisp icon tiles */
.bn-ico{ display:inline-grid; place-items:center; width:var(--s,68px); height:var(--s,68px); border-radius:22px;
  background:linear-gradient(145deg,rgba(46,230,197,.20),rgba(139,92,246,.22)); border:1px solid rgba(255,255,255,.16);
  box-shadow:0 10px 28px -12px rgba(46,230,197,.55), inset 0 1px 0 rgba(255,255,255,.12); transition:transform .3s ease, box-shadow .3s ease; }
.bn-ico svg{ width:calc(var(--s,68px)*.64); height:calc(var(--s,68px)*.64); display:block; }
.bn-tile:hover .bn-ico,.bn-step:hover .bn-ico{ transform:translateY(-3px) rotate(-6deg) scale(1.06); box-shadow:0 16px 34px -10px rgba(46,230,197,.8); }
.bn-step .bn-ico{ margin-bottom:14px; animation:bnBob 5s ease-in-out infinite; } .bn-step:nth-child(2) .bn-ico{ animation-delay:-1.2s; }
.bn-step:nth-child(3) .bn-ico{ animation-delay:-2.4s; } .bn-step:nth-child(4) .bn-ico{ animation-delay:-3.6s; }
@keyframes bnBob{ 0%,100%{ transform:translateY(0);} 50%{ transform:translateY(-6px);} }
.bn-tile{ display:block; text-decoration:none !important; color:inherit !important; position:relative; overflow:hidden; }
.bn-tile .go{ position:absolute; top:16px; right:18px; color:#2EE6C5; opacity:0; transform:translateX(-6px); transition:all .25s ease; font-size:1.2rem; }
.bn-tile:hover .go{ opacity:1; transform:none; }
.bn-tile .bn-ico{ margin-bottom:14px; }
/* cursor spotlight */
.bn-card,.bn-tile,.bn-m,.bn-stat{ position:relative; }
.bn-card::after,.bn-tile::after,.bn-m::after,.bn-stat::after{ content:""; position:absolute; inset:0; border-radius:inherit; pointer-events:none; opacity:0; transition:opacity .25s ease;
  background:radial-gradient(260px circle at var(--mx,50%) var(--my,50%), rgba(46,230,197,.16), transparent 60%); }
.bn-card:hover::after,.bn-tile:hover::after,.bn-m:hover::after,.bn-stat:hover::after{ opacity:1; }
/* simulator */
.bn-sim{ display:grid; grid-template-columns:1.25fr 1fr; gap:16px; margin-top:10px; }
.bn-bar{ margin:14px 0 6px; } .bn-bar .l{ display:flex; justify-content:space-between; color:#C3CBE3; font-size:.98rem; margin-bottom:8px; } .bn-bar .l b{ color:#fff; }
.bn-bar .t{ height:16px; border-radius:99px; background:rgba(255,255,255,.08); overflow:hidden; }
.bn-bar .f{ height:100%; border-radius:99px; transition:width .8s cubic-bezier(.2,.8,.2,1); }
.bn-bar .f.m{ background:linear-gradient(90deg,#2EE6C5,#4CC9F0); box-shadow:0 0 16px rgba(46,230,197,.6); } .bn-bar .f.r{ background:#5E6A9A; }
.bn-big{ display:flex; flex-direction:column; justify-content:center; text-align:center; }
.bn-big b{ font-family:'Space Grotesk',sans-serif; font-size:3.2rem; line-height:1; color:#2EE6C5; } .bn-big span{ display:block; margin-top:10px; color:#C3CBE3; line-height:1.5; }
/* key numbers */
.bn-stats{ display:grid; grid-template-columns:repeat(3,1fr); gap:16px; margin:22px 0 8px; }
.bn-stat{ padding:22px 26px; border-radius:22px; background:#0B1426; border:1px solid rgba(255,255,255,.1); }
.bn-stat b{ display:block; font-family:'Space Grotesk',sans-serif; font-size:2.6rem; line-height:1; color:#2EE6C5; letter-spacing:-.02em; }
.bn-stat span{ display:block; margin-top:10px; color:#C3CBE3; font-size:1rem; line-height:1.4; }

/* every section: small label, title, one line, then content */
.bn-sec{ margin:64px 0 0; }
.bn-lab{ font-family:'Space Grotesk','Segoe UI',sans-serif; font-size:2rem; font-weight:700; color:#2EE6C5; letter-spacing:-.01em; line-height:1.15; }
.bn-t{ font-size:1.15rem; font-weight:500; color:#E3E9FB; margin:8px 0 4px; }
.bn-sub{ color:#8F99B8; font-size:.95rem; margin:0 0 22px; max-width:760px; line-height:1.6; }

.bn-card{ border-radius:22px; background:#0B1426; border:1px solid rgba(255,255,255,.1); padding:22px 24px; }
.bn-card b{ color:#fff; }
.bn-about{ display:grid; grid-template-columns:1.1fr .9fr; gap:18px; align-items:stretch; }
.bn-about .pic{ border-radius:22px; border:1px solid rgba(255,255,255,.1); background:linear-gradient(160deg,#0F2338,#0A1426); padding:14px; display:grid; place-items:center; }
.bn-about .pic svg{ width:100%; height:auto; }
.bn-grow{ transform-origin:50% 100%; transform-box:fill-box; animation:bnGrow 1.6s cubic-bezier(.2,.8,.2,1) both; }
@keyframes bnGrow{ from{ transform:scaleY(.05);} to{ transform:scaleY(1);} }
.bn-about .bn-card{ display:flex; flex-direction:column; justify-content:center; }
.bn-about p{ color:#C3CBE3; font-size:1.02rem; line-height:1.7; margin:0 0 10px; }

.bn-steps{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; padding:28px 18px; }
.bn-step{ position:relative; text-align:center; display:flex; flex-direction:column; align-items:center; }
.bn-step b{ display:block; font-size:1.08rem; color:#fff; margin-bottom:4px; } .bn-step span{ color:#A8B1C9; font-size:.94rem; line-height:1.5; display:block; padding:0 8px; }
.bn-step:not(:last-child)::after{ content:"\\203A"; position:absolute; right:-14px; top:26px; font-size:2rem; color:#2EE6C5; }

.bn-models{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; }
.bn-m{ padding:20px; border-radius:22px; background:#0B1426; border:1px solid rgba(255,255,255,.1); }
.bn-m.primary{ border-color:rgba(46,230,197,.65); box-shadow:0 14px 40px -22px rgba(46,230,197,.6); }
.bn-m em{ font-style:normal; font-size:.66rem; letter-spacing:.14em; text-transform:uppercase; color:#2EE6C5; }
.bn-m b{ display:block; font-size:1.12rem; color:#fff; margin:8px 0 6px; } .bn-m span{ color:#A8B1C9; font-size:.93rem; line-height:1.5; display:block; }

.bn-tiles{ display:grid; grid-template-columns:repeat(4,1fr); gap:16px; }
.bn-tile{ padding:18px; border-radius:22px; background:#0B1426; border:1px solid rgba(255,255,255,.1); transition:transform .25s ease,border-color .25s ease; }
.bn-tile:hover{ transform:translateY(-5px); border-color:#2EE6C5; }
.bn-tile b{ display:block; font-size:1.06rem; color:#fff; } .bn-tile span{ display:block; margin-top:4px; color:#A8B1C9; font-size:.92rem; line-height:1.45; }
.bn-tile.cta{ display:flex; flex-direction:column; justify-content:center; border-style:dashed; border-color:rgba(46,230,197,.55); background:rgba(46,230,197,.06); }

@supports (animation-timeline: view()){
  .bn-stat,.bn-card,.bn-step,.bn-m,.bn-tile,.bn-about .pic{ animation:bnIn linear both; animation-timeline:view(); animation-range:entry 0% entry 55%; }
  .bn-steps>*:nth-child(2),.bn-models>*:nth-child(2),.bn-tiles>*:nth-child(2),.bn-stats>*:nth-child(2){ animation-range:entry 6% entry 61%; }
  .bn-steps>*:nth-child(3),.bn-models>*:nth-child(3),.bn-tiles>*:nth-child(3),.bn-stats>*:nth-child(3){ animation-range:entry 12% entry 67%; }
  .bn-steps>*:nth-child(4),.bn-models>*:nth-child(4),.bn-tiles>*:nth-child(4){ animation-range:entry 18% entry 73%; }
  .bn-tiles>*:nth-child(n+5){ animation-range:entry 8% entry 63%; }
  @keyframes bnIn{ from{ opacity:0; transform:translateY(40px) scale(.97);} to{ opacity:1; transform:none; } }
}
@media (prefers-reduced-motion:reduce){ .bn-stat,.bn-card,.bn-step,.bn-m,.bn-tile,.bn-about .pic{ animation:none !important; } }
@media (max-width:1000px){ .bn-stats,.bn-about,.bn-sim{ grid-template-columns:1fr; } .bn-steps,.bn-models,.bn-tiles{ grid-template-columns:repeat(2,1fr); }
  .bn-step::after{ display:none; } .bn-hero .txt{ padding:28px 22px; }
  .bn-hero::before{ left:0; aspect-ratio:auto; background:linear-gradient(rgba(11,27,48,.88),rgba(11,27,48,.88)),url(__HERO__) center/cover no-repeat; } }
"""


def inject() -> None:
    css = _CSS.replace("__HERO__", uri("hero.jpg"))
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


_LOGO = ('<svg viewBox="0 0 32 32" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="lg" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#2EE6C5"/>'
         '<stop offset="1" stop-color="#4CC9F0"/></linearGradient></defs><rect x="3" y="18" width="7" height="11" rx="2" fill="url(#lg)"/>'
         '<rect x="12.5" y="11" width="7" height="18" rx="2" fill="url(#lg)"/><rect x="22" y="3" width="7" height="26" rx="2" fill="url(#lg)"/></svg>')


def hero() -> str:
    return ('<div class="bn-hero"><div class="txt">'
            '<div class="bn-hello">WELCOME TO ALGOBANK</div>'
            '<div class="bn-h1">AI-Powered <em>Deposit</em> Campaign <em>Intelligence</em></div>'
            '<div style="height:14px"></div><p class="bn-p">We rank customers by how likely they are to subscribe to a term deposit, so the bank calls the best prospects first.</p></div></div>')



def _svg(inner: str) -> str:
    return ('<svg viewBox="0 0 64 64" fill="none" stroke="url(#ig)" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round" xmlns="http://www.w3.org/2000/svg">'
            '<defs><linearGradient id="ig" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2EE6C5"/><stop offset="1" stop-color="#A78BFA"/></linearGradient></defs>' + inner + '</svg>')


_ICONS = {
    "people": '<circle cx="32" cy="22" r="8"/><path d="M16 52c0-9 7-15 16-15s16 6 16 15"/><circle cx="14" cy="26" r="5"/><circle cx="50" cy="26" r="5"/>',
    "gauge": '<path d="M10 46a22 22 0 0 1 44 0"/><path d="M32 46l9-13"/><circle cx="32" cy="46" r="3"/><path d="M18 30l3 3M32 22v4M46 30l-3 3"/>',
    "bars": '<rect x="10" y="32" width="10" height="20" rx="3"/><rect x="27" y="18" width="10" height="34" rx="3"/><rect x="44" y="26" width="10" height="26" rx="3"/>',
    "layers": '<path d="M32 10l22 11-22 11-22-11z"/><path d="M10 32l22 11 22-11"/><path d="M10 43l22 11 22-11"/>',
    "nodes": '<circle cx="32" cy="14" r="6"/><circle cx="14" cy="48" r="6"/><circle cx="50" cy="48" r="6"/><path d="M32 20v8M28 32l-10 11M36 32l10 11"/><circle cx="32" cy="32" r="4"/>',
    "target": '<circle cx="30" cy="34" r="20"/><circle cx="30" cy="34" r="11"/><circle cx="30" cy="34" r="3"/><path d="M32 32l18-18M44 12h8v8"/>',
    "sparkle": '<path d="M28 8l5 17 17 5-17 5-5 17-5-17-17-5 17-5z"/><path d="M50 8v10M45 13h10"/>',
    "data": '<ellipse cx="32" cy="14" rx="18" ry="7"/><path d="M14 14v14c0 4 8 7 18 7s18-3 18-7V14M14 28v14c0 4 8 7 18 7s18-3 18-7V28"/>',
    "model": '<circle cx="14" cy="18" r="5"/><circle cx="14" cy="46" r="5"/><circle cx="32" cy="32" r="5"/><circle cx="50" cy="18" r="5"/><circle cx="50" cy="46" r="5"/><path d="M18 20l10 9M18 44l10-9M36 29l10-9M36 35l10 9"/>',
    "rank": '<rect x="10" y="12" width="44" height="10" rx="5"/><rect x="10" y="27" width="32" height="10" rx="5"/><rect x="10" y="42" width="20" height="10" rx="5"/>',
    "phone": '<path d="M20 10h8l4 11-5 4a24 24 0 0 0 12 12l4-5 11 4v8a5 5 0 0 1-5 5C30 49 15 34 15 15a5 5 0 0 1 5-5z"/>',
    "shield": '<path d="M32 8l20 7v15c0 13-9 22-20 26-11-4-20-13-20-26V15z"/><path d="M22 32l7 7 13-14"/>',
}


def ico(kind: str, size: int = 68) -> str:
    return f'<span class="bn-ico" style="--s:{size}px">{_svg(_ICONS[kind])}</span>'



def stats(items: list[tuple[str, str, str, int]]) -> str:
    """items: (number, suffix, text, decimals). The number counts up when it scrolls into view."""
    return '<div class="bn-stats">' + "".join(
        f'<div class="bn-stat"><b class="bn-num" data-to="{n}" data-suf="{html.escape(suf)}" data-dec="{d}">{n}{html.escape(suf)}</b><span>{t}</span></div>'
        for n, suf, t, d in items) + "</div>"


def section(label: str, title: str, sub: str, body: str) -> str:
    return (f'<div class="bn-sec"><div class="bn-lab">{html.escape(label)}</div><div class="bn-t">{html.escape(title)}</div>'
            f'<p class="bn-sub">{sub}</p>{body}</div>')


def _dash_svg() -> str:
    bars = "".join(f'<rect class="bn-grow" style="animation-delay:{.15 * i:.2f}s" x="{200 + i * 30}" y="{214 - h}" width="18" height="{h}" rx="5" fill="url(#bg1)"/>'
                   for i, h in enumerate([30, 48, 40, 68, 56, 84]))
    rows = "".join(f'<rect x="22" y="{128 + i * 24}" width="{w}" height="10" rx="5" fill="{"url(#bg1)" if i < 2 else "#2B3668"}"/>' for i, w in enumerate([150, 118, 86]))
    return ('<svg viewBox="0 0 420 240" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Dashboard preview"><defs>'
            '<linearGradient id="bg1" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#2EE6C5"/><stop offset="1" stop-color="#4CC9F0"/></linearGradient></defs>'
            '<rect x="6" y="6" width="408" height="228" rx="20" fill="#0B1426" stroke="#2B3668"/><circle cx="26" cy="24" r="4" fill="#FF6B8B"/><circle cx="40" cy="24" r="4" fill="#FFB547"/><circle cx="54" cy="24" r="4" fill="#2EE6C5"/>'
            '<rect x="22" y="44" width="76" height="46" rx="12" fill="#12203A"/><rect x="106" y="44" width="76" height="46" rx="12" fill="#12203A"/>'
            '<text x="34" y="74" font-family="Space Grotesk,Segoe UI,sans-serif" font-size="20" font-weight="700" fill="#2EE6C5">31%</text>'
            '<text x="118" y="74" font-family="Space Grotesk,Segoe UI,sans-serif" font-size="20" font-weight="700" fill="#fff">1.5x</text>'
            '<circle cx="262" cy="70" r="24" fill="none" stroke="#2B3668" stroke-width="10"/><circle cx="262" cy="70" r="24" fill="none" stroke="url(#bg1)" stroke-width="10" stroke-linecap="round" stroke-dasharray="58 160" transform="rotate(-90 262 70)"/>'
            '<path d="M192 214h190" stroke="#2B3668"/>' + bars + rows + '</svg>')


def about() -> str:
    return ('<div class="bn-about"><div class="bn-card"><p>We are <b>Team AlgoBank</b>, a data analytics team that uses machine learning '
            'to make bank marketing campaigns more effective.</p><p>We turned one practical question into a working tool: '
            '<b>who should the bank call first?</b></p><p>Everything here is built for two readers: the people who make the calls, '
            'and the people who own the bank.</p></div><div class="pic">' + _dash_svg() + '</div></div>')


def steps() -> str:
    items = [("data", "Prepare data", "Clean past campaign calls."), ("model", "Build models", "Learn who tends to say yes."),
             ("rank", "Rank customers", "Most to least likely."), ("phone", "Support the campaign", "Call from the top down.")]
    return '<div class="bn-card bn-steps">' + "".join(
        f'<div class="bn-step">{ico(i, 76)}<b>{t}</b><span>{d}</span></div>' for i, t, d in items) + "</div>"


def models(gallery: list[dict]) -> str:
    short = {"primary": "Our main model. Gives the best call list.", "baseline": "A simple, transparent yardstick.", "comparison": "Compared fairly on the same test."}
    return '<div class="bn-models">' + "".join(
        f'<div class="bn-m {m["role"]}"><em>{html.escape(m["role_label"])}</em><b>{html.escape(m["name"])}</b><span>{short.get(m["role"], "")}</span></div>'
        for m in gallery) + "</div>"


def tiles() -> str:
    items = [("people", "customer_ranking", "Who to Call", "The ranked list of customers."), ("gauge", "business_impact", "Business Impact", "Subscribers, calls saved and profit."),
             ("bars", "campaign_insights", "Campaign Insights", "Who says yes, and when."), ("layers", "model_results", "Model Results", "How the two models compare."),
             ("nodes", "explainability", "Explainability & Fairness", "What drives the model, and is it fair."),
             ("sparkle", "ai_assistant", "AI Assistant", "Ask a question in plain words."), ("target", "about_project", "About the Project", "The idea, the terms and the team.")]
    out = "".join(f'<a class="bn-tile" href="{u}" target="_self">{ico(i, 60)}<span class="go">&#8594;</span><b>{html.escape(t)}</b><span>{d}</span></a>' for i, u, t, d in items)
    return f'<div class="bn-tiles">{out}</div>'


def simulator(budget: int, model_pct: float, random_pct: float, per100_model: int, per100_random: int) -> str:
    return (f'<div class="bn-sim"><div class="bn-card"><div class="bn-bar"><div class="l"><span>Calling in the model\'s order</span><b>{model_pct:.0%}</b></div>'
            f'<div class="t"><div class="f m" style="width:{model_pct * 100:.1f}%"></div></div></div>'
            f'<div class="bn-bar"><div class="l"><span>Calling at random</span><b>{random_pct:.0%}</b></div><div class="t"><div class="f r" style="width:{random_pct * 100:.1f}%"></div></div></div>'
            f'<p style="color:#A8B1C9;margin:14px 0 0;font-size:.94rem">Share of all subscribers reached after calling the top {budget}% of the list.</p></div>'
            f'<div class="bn-card bn-big"><b>{per100_model}</b><span>subscribers per 100 calls with the model,<br>against about <b style="font-size:1.1rem;color:#fff">{per100_random}</b> at random</span></div></div>')


_JS = """
<script>
(function () {
  try {
    if (!window.__bnNav) {
      window.__bnNav = true;
      document.addEventListener('click', function (e) {
        var a = e.target.closest && e.target.closest('a.bn-tile'); if (!a) return;
        var slug = a.getAttribute('href');
        var links = document.querySelectorAll('[data-testid="stSidebarNav"] a, [data-testid="stSidebarNavLink"]');
        for (var i = 0; i < links.length; i++) {
          var h = links[i].getAttribute('href') || '';
          if (h.endsWith('/' + slug)) { e.preventDefault(); links[i].click(); return; }
        }
      });
    }
    if (!window.__bnInit) {
      window.__bnInit = true;
      var raf = 0, last = null;
      document.addEventListener('pointermove', function (e) {
        last = e; if (raf) return;                       // one update per frame, however fast the mouse moves
        raf = requestAnimationFrame(function () {
          raf = 0;
          var t = last.target.closest && last.target.closest('.bn-card,.bn-tile,.bn-m,.bn-stat');
          if (!t) return;
          var r = t.getBoundingClientRect();
          t.style.setProperty('--mx', (last.clientX - r.left) + 'px'); t.style.setProperty('--my', (last.clientY - r.top) + 'px');
        });
      }, { passive: true });
    }
    var run = function (el) {
      var to = parseFloat(el.dataset.to), dec = parseInt(el.dataset.dec || '0'), suf = el.dataset.suf || '', t0 = null;
      el.dataset.done = '1';
      var step = function (t) {
        if (!t0) t0 = t; var p = Math.min((t - t0) / 1400, 1), v = to * (1 - Math.pow(1 - p, 3));
        el.textContent = v.toFixed(dec) + suf; if (p < 1) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    };
    var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting && !x.target.dataset.done) { run(x.target); io.unobserve(x.target); } }); }, { threshold: 0.4 });
    setTimeout(function () { document.querySelectorAll('.bn-num').forEach(function (el) { if (!el.dataset.done) io.observe(el); }); }, 300);
  } catch (e) { /* numbers simply show their final value */ }
})();
</script>
"""


def effects() -> None:
    st.html(_JS, unsafe_allow_javascript=True)
