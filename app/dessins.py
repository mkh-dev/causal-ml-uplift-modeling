"""Illustrations dessinées à la main (SVG au trait tremblé) et les deux animations de l'application."""
from __future__ import annotations

import json

import numpy as np
import streamlit as st


def _cadre_html(html: str, hauteur: int) -> None:
    """Affiche une animation HTML/JS (st.iframe si disponible, ancienne API sinon)."""
    if hasattr(st, "iframe"):
        st.iframe(html, height=hauteur)
    else:  # versions de Streamlit antérieures à st.iframe
        import streamlit.components.v1 as components
        _cadre_html(html, hauteur)

import theme as T

# Filtre « trait de stylo » : déplace légèrement chaque tracé pour casser la perfection vectorielle
FILTRE = """<filter id="stylo" x="-5%" y="-5%" width="110%" height="110%">
<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7" result="b"/>
<feDisplacementMap in="SourceGraphic" in2="b" scale="2.6"/></filter>"""

POLICE = f'<link href="{T.POLICES}" rel="stylesheet">'


def _svg(contenu: str, vb: str, hauteur: int, largeur_max: int = 760) -> None:
    st.markdown(
        f'<div style="max-width:{largeur_max}px;margin:.4rem 0 1rem"><svg viewBox="{vb}" width="100%" '
        f'style="height:auto;display:block;overflow:visible" xmlns="http://www.w3.org/2000/svg" role="img">'
        f'<defs>{FILTRE}</defs><g filter="url(#stylo)" stroke-linecap="round" stroke-linejoin="round">{contenu}</g>'
        f'</svg></div>', unsafe_allow_html=True)


def _bonhomme(x: float, y: float, coul: str, plein: bool = True) -> str:
    rempl = coul if plein else "none"
    return (f'<circle cx="{x}" cy="{y}" r="6.5" fill="{rempl}" fill-opacity=".9" stroke="{coul}" stroke-width="2"/>'
            f'<path d="M{x - 10},{y + 24} Q{x},{y + 5} {x + 10},{y + 24}" fill="{rempl}" fill-opacity=".9" '
            f'stroke="{coul}" stroke-width="2"/>')


def _fleches(prefixe: str, couleurs: list[str]) -> str:
    return "".join(f'<marker id="{prefixe}-{c[1:]}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
                   f'orient="auto"><path d="M0,0 L10,5 L0,10" fill="none" stroke="{c}" stroke-width="1.7"/></marker>'
                   for c in couleurs)


def _texte(x, y, t, coul=None, taille=22, ancre="middle", rot=0) -> str:
    coul = coul or T.ENCRE
    return (f'<text x="{x}" y="{y}" fill="{coul}" stroke="none" font-family="Caveat, cursive" font-size="{taille}" '
            f'text-anchor="{ancre}" transform="rotate({rot} {x} {y})">{t}</text>')


# ----------------------------------------------------------------------------- illustrations

def illus_tirage() -> None:
    """L'urne du tirage au sort qui répartit les candidats en deux groupes comparables."""
    c = []
    # candidats qui arrivent
    for i, (x, y) in enumerate([(30, 70), (58, 52), (36, 112), (70, 96), (22, 150), (62, 140)]):
        c.append(_bonhomme(x, y, T.GRAPHITE, plein=False))
    c.append(_texte(48, 200, T.t("445 candidats", "445 applicants"), T.GRAPHITE, 21))
    c.append(f'<path d="M100,110 C130,108 150,110 172,112" stroke="{T.GRAPHITE}" stroke-width="2" fill="none" '
             f'marker-end="url(#fl-{T.GRAPHITE[1:]})"/>')
    # l'urne
    c.append(f'<path d="M186,78 L282,78 L272,176 L196,176 Z" fill="{T.CARTE}" stroke="{T.ENCRE}" stroke-width="2.4"/>')
    c.append(f'<path d="M214,78 L254,78" stroke="{T.ENCRE}" stroke-width="5"/>')
    c.append(f'<rect x="224" y="40" width="22" height="30" fill="{T.POSTIT}" stroke="{T.ENCRE}" stroke-width="1.8" '
             f'transform="rotate(-12 235 55)"/>')
    c.append(_texte(234, 132, T.t("tirage", "random"), T.ENCRE, 24))
    c.append(_texte(234, 154, T.t("au sort", "draw"), T.ENCRE, 24))
    # deux sorties
    c.append(f'<path d="M286,104 C320,80 340,62 372,58" stroke="{T.ENCRE}" stroke-width="2" fill="none" marker-end="url(#fl-{T.ENCRE[1:]})"/>')
    c.append(f'<path d="M286,150 C320,172 340,186 372,190" stroke="{T.GRAPHITE}" stroke-width="2" fill="none" marker-end="url(#fl-{T.GRAPHITE[1:]})"/>')
    for i in range(4):
        c.append(_bonhomme(398 + i * 26, 34, T.ENCRE))
    c.append(_texte(450, 90, T.t("185 suivent le programme", "185 join the programme"), T.ENCRE, 21))
    for i in range(5):
        c.append(_bonhomme(392 + i * 26, 164, T.GRAPHITE))
    c.append(_texte(456, 220, T.t("260 n'y ont pas droit", "260 are kept out"), T.GRAPHITE, 21))
    c.append(_texte(612, 128, T.t("mêmes profils,", "same profiles,"), T.ROUGE, 22, rot=-4))
    c.append(_texte(612, 150, T.t("en moyenne !", "on average!"), T.ROUGE, 22, rot=-4))
    defs = _fleches("fl", [T.ENCRE, T.GRAPHITE])
    _svg(defs + "".join(c), "0 0 700 232", 232)


def illus_courrier() -> None:
    """Les trois bras de l'A/B test : deux e-mails et une enveloppe jamais envoyée."""
    def env(x, y, coul, lab, barre=False):
        tiret = 'stroke-dasharray="7 6"' if barre else ""
        s = (f'<rect x="{x}" y="{y}" width="150" height="96" rx="4" fill="{T.CARTE}" stroke="{coul}" stroke-width="2.4" '
             f'{tiret}/>'
             f'<path d="M{x + 4},{y + 6} L{x + 75},{y + 56} L{x + 146},{y + 6}" fill="none" stroke="{coul}" stroke-width="2.2"/>')
        if barre:
            s += f'<path d="M{x - 6},{y + 104} L{x + 156},{y - 8}" stroke="{T.ROUGE}" stroke-width="3"/>'
        s += _texte(x + 75, y + 134, lab, coul, 24)
        return s
    c = [env(20, 30, T.ENCRE, T.t("e-mail « Hommes »", "“Men” e-mail")), env(250, 18, T.ROSE, T.t("e-mail « Femmes »", "“Women” e-mail")),
         env(480, 30, T.GRAPHITE, T.t("aucun e-mail", "no e-mail"), barre=True),
         _texte(345, 196, T.t("64 000 clients, 1 chance sur 3 pour chaque enveloppe", "64,000 customers, a 1-in-3 chance for each envelope"), T.ROUGE, 23)]
    _svg("".join(c), "0 0 660 210", 210)


def illus_deux_mondes() -> None:
    """Le problème fondamental : un seul des deux résultats est observé."""
    c = [_bonhomme(60, 90, T.ENCRE), _texte(60, 150, T.t("une personne", "one person"), T.ENCRE, 21),
         f'<path d="M86,104 C150,104 170,54 240,50" stroke="{T.ENCRE}" stroke-width="2.4" fill="none"/>',
         f'<path d="M86,110 C150,112 170,160 240,166" stroke="{T.GRAPHITE}" stroke-width="2.4" fill="none" stroke-dasharray="7 7"/>',
         f'<rect x="246" y="26" width="290" height="50" rx="6" fill="{T.STABILO_VERT}" stroke="{T.ENCRE}" stroke-width="2"/>',
         _texte(391, 59, T.t("avec formation : Y(1) observé", "with training: Y(1) observed"), T.ENCRE, 23),
         f'<rect x="246" y="140" width="290" height="50" rx="6" fill="{T.CARTE}" stroke="{T.GRAPHITE}" stroke-width="2" stroke-dasharray="6 6"/>',
         _texte(391, 173, T.t("sans formation : Y(0) ???", "without training: Y(0) ???"), T.GRAPHITE, 23),
         _texte(630, 118, T.t("on ne voit jamais", "we never see"), T.ROUGE, 24, rot=-5), _texte(630, 142, T.t("les deux à la fois", "both at once"), T.ROUGE, 24, rot=-5)]
    _svg("".join(c), "0 0 720 200", 200)


def illus_dag() -> None:
    """Graphe causal dessiné au stylo, avec les chemins par la porte de derrière en rouge."""
    pos = {"D": (90, 150, T.t("démographie", "demographics")), "R": (290, 250, T.t("revenus 74-75", "earnings 74-75")),
           "T": (330, 80, T.t("programme", "programme")), "Y": (590, 170, T.t("revenu 78", "earnings 78")),
           "M": (560, 40, T.t("motivation", "motivation"))}
    def rx(k):
        return len(pos[k][2]) * 6.4 + 18

    def bord(cx, cy, k, ux, uy, marge=6):
        r = 1 / np.sqrt((ux / rx(k)) ** 2 + (uy / 25) ** 2)
        return cx + ux * (r + marge), cy + uy * (r + marge)

    def fl(a, b, coul, ep=2.2, tir=False, cour=0):
        x1, y1, _ = pos[a]; x2, y2, _ = pos[b]
        mx, my = (x1 + x2) / 2 + cour, (y1 + y2) / 2 - abs(cour) * .4
        d1 = np.hypot(mx - x1, my - y1); d2 = np.hypot(x2 - mx, y2 - my)
        sx, sy = bord(x1, y1, a, (mx - x1) / d1, (my - y1) / d1, 2)
        ex, ey = bord(x2, y2, b, -(x2 - mx) / d2, -(y2 - my) / d2, 7)
        tiret = 'stroke-dasharray="7 7"' if tir else ""
        return (f'<path d="M{sx:.1f},{sy:.1f} Q{mx:.1f},{my:.1f} {ex:.1f},{ey:.1f}" stroke="{coul}" stroke-width="{ep}" '
                f'fill="none" {tiret} marker-end="url(#fd-{coul[1:]})" pathLength="1" class="trace"/>')
    c = [fl("D", "T", T.ROUGE), fl("D", "Y", T.ROUGE, cour=-30), fl("D", "R", T.GRAPHITE), fl("R", "T", T.ROUGE),
         fl("R", "Y", T.ROUGE), fl("M", "T", T.VIOLET, tir=True), fl("M", "Y", T.VIOLET, tir=True),
         fl("T", "Y", T.VERT, ep=3.4)]
    for k, (x, y, lab) in pos.items():
        coul = {"T": T.ENCRE, "Y": T.VERT, "M": T.VIOLET}.get(k, T.GRAPHITE)
        fond = T.STABILO if k in ("T", "Y") else T.CARTE
        tiret = 'stroke-dasharray="6 6"' if k == "M" else ""
        c.append(f'<ellipse cx="{x}" cy="{y}" rx="{rx(k)}" ry="25" fill="{fond}" stroke="{coul}" '
                 f'stroke-width="2.4" {tiret}/>')
        c.append(_texte(x, y + 8, lab, coul, 25))
    c += [_texte(560, 2, T.t("non observée", "unobserved"), T.VIOLET, 20), _texte(470, 120, T.t("l'effet cherché", "the effect we want"), T.VERT, 22, rot=6),
          _texte(96, 222, T.t("chemins à bloquer", "paths to block"), T.ROUGE, 22, rot=-3)]
    defs = (_fleches("fd", [T.ROUGE, T.GRAPHITE, T.VIOLET, T.VERT]) +
            '<style>.trace{stroke-dashoffset:1;animation:trace 1.6s ease-out forwards}'
            '@keyframes trace{from{stroke-dasharray:1;stroke-dashoffset:1}to{stroke-dasharray:1;stroke-dashoffset:0}}'
            '@media (prefers-reduced-motion:reduce){.trace{animation:none;stroke-dashoffset:0}}</style>')
    _svg(defs + "".join(c), "0 -20 680 300", 300)


# ----------------------------------------------------------------------------- animation 1 : le tirage au sort

def anim_tirage(traites, temoins, cps, moyennes: dict, hauteur: int = 470) -> None:
    """Rejoue l'essai NSW : 445 points (de vrais revenus 1978) répartis par tirage au sort,
    puis arrivée de la population CPS et des deux comparaisons."""
    rng = np.random.default_rng(3)
    cps = rng.choice(np.asarray(cps), size=min(900, len(cps)), replace=False)
    libelles = {"en": T.LANGUE == "en", "fondTexte": "rgba(18,20,26,.88)" if T.MODE == "sombre" else "rgba(255,255,255,.92)",
                "grille": T.GRILLE, "muet": T.MUET, "revenu": T.t("revenu en 1978", "1978 earnings"),
                "tirage": T.t("tirage au sort…", "random draw…"), "t1": T.t("185 traités", "185 treated"),
                "t2": T.t("ont suivi le programme", "joined the programme"), "c1": T.t("260 témoins", "260 controls"),
                "c2": T.t("tirés au sort, sans programme", "randomised out of the programme"),
                "p1": T.t("15 992 personnes", "15,992 people"), "p2": T.t("population générale (CPS)", "general population (CPS)"),
                "moyenne": T.t("moyenne", "mean"), "vrai": T.t("le vrai effet", "the true effect"),
                "naif": T.t("la comparaison naïve", "the naive comparison")}
    data = {"t": np.round(np.minimum(traites, 32000)).tolist(), "c": np.round(np.minimum(temoins, 32000)).tolist(),
            "p": np.round(np.minimum(cps, 32000)).tolist(), "m": moyennes}
    html = f"""{POLICE}
<style>body{{margin:0}}</style>
<div id="scene" style="position:relative;font-family:'IBM Plex Sans',sans-serif;padding-bottom:14px">
  <canvas id="cv" style="width:100%;height:{hauteur - 52}px;display:block"></canvas>
  <button id="rejouer" style="margin-top:8px;border:2px solid {T.ENCRE};background:{T.CARTE};color:{T.ENCRE};
    font-family:'Caveat',cursive;font-size:22px;padding:2px 16px 4px;border-radius:6px;cursor:pointer;
    transform:rotate(-1deg)">{T.t("rejouer le tirage au sort", "replay the random draw")}</button>
</div>
<script>
const D = {json.dumps(data)};
const L = {json.dumps(libelles, ensure_ascii=False)};
const C = {{encre:'{T.ENCRE}', graphite:'{T.GRAPHITE}', crayon:'{T.CRAYON}', rouge:'{T.ROUGE}', stabilo:'{T.STABILO}'}};
const cv = document.getElementById('cv'), ctx = cv.getContext('2d');
let W, H, pts = [], t0 = null, fini = false;
const reduit = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
function taille() {{
  const r = window.devicePixelRatio || 1; W = cv.clientWidth; H = cv.clientHeight;
  cv.width = W * r; cv.height = H * r; ctx.setTransform(r, 0, 0, r, 0, 0);
}}
const Y = v => H - 58 - (v / 32000) * (H - 120);
const col = k => ({{t: .2, c: .44, p: .76}})[k] * W;
function hasard(s) {{ let x = Math.sin(s * 99.13) * 43758.5453; return x - Math.floor(x); }}
function preparer() {{
  pts = [];
  const urne = [W * .32, H * .42];
  ['t', 'c'].forEach(k => D[k].forEach((v, i) => {{
    const s = pts.length + 1, a = hasard(s) * 6.283, r = Math.sqrt(hasard(s + 7)) * 46;
    pts.push({{k, v, x0: urne[0] + Math.cos(a) * r, y0: urne[1] + Math.sin(a) * r,
      x1: col(k) + (hasard(s + 3) - .5) * W * .13, y1: Y(v) + (hasard(s + 5) - .5) * 6, d: hasard(s + 11) * 900}});
  }}));
  D.p.forEach((v, i) => {{ const s = 5000 + i;
    pts.push({{k: 'p', v, x0: col('p') + (hasard(s + 3) - .5) * W * .2, y0: -20,
      x1: col('p') + (hasard(s + 3) - .5) * W * .2, y1: Y(v) + (hasard(s + 5) - .5) * 6, d: 3400 + hasard(s + 9) * 900}}); }});
}}
const ease = u => u < 0 ? 0 : u > 1 ? 1 : 1 - Math.pow(1 - u, 3);
function ecrire(t, x, y, coul, taille, ancre) {{
  ctx.font = `${{taille}}px Caveat`; ctx.fillStyle = coul; ctx.textAlign = ancre || 'center'; ctx.fillText(t, x, y);
}}
function trait(x1, y1, x2, y2, coul, ep, u) {{
  ctx.strokeStyle = coul; ctx.lineWidth = ep; ctx.lineCap = 'round'; ctx.beginPath();
  ctx.moveTo(x1, y1); ctx.lineTo(x1 + (x2 - x1) * u, y1 + (y2 - y1) * u); ctx.stroke();
}}
function accolade(x, ya, yb, coul, u, texte, sous) {{
  if (u <= 0) return;
  const yb2 = ya + (yb - ya) * ease(u);
  trait(x, ya, x, yb2, coul, 2.4, 1); trait(x - 7, ya, x + 7, ya, coul, 2.4, 1);
  if (u >= 1) {{ trait(x - 7, yb, x + 7, yb, coul, 2.4, 1);
    const ym = (ya + yb) / 2; ctx.font = '30px Caveat'; const lw = Math.max(ctx.measureText(texte).width, (ctx.font = '21px Caveat', ctx.measureText(sous).width));
    ctx.fillStyle = L.fondTexte; ctx.fillRect(x + 9, ym - 30, lw + 12, 58);
    ecrire(texte, x + 14, ym - 4, coul, 30, 'left'); ecrire(sous, x + 14, ym + 20, coul, 21, 'left');
    return x + 14 + lw; }}
  return x;
}}
function largeur(texte, sous) {{
  ctx.font = '30px Caveat'; const a = ctx.measureText(texte).width; ctx.font = '21px Caveat';
  return Math.max(a, ctx.measureText(sous).width);
}}
function dessiner(now) {{
  if (t0 === null) t0 = now;
  const t = reduit ? 99999 : now - t0;
  ctx.clearRect(0, 0, W, H);
  // axe des revenus
  ctx.strokeStyle = L.grille; ctx.lineWidth = 1;
  [0, 10000, 20000, 30000].forEach(v => {{ ctx.beginPath(); ctx.moveTo(40, Y(v)); ctx.lineTo(W - 10, Y(v)); ctx.stroke();
    ctx.font = '12px IBM Plex Sans'; ctx.fillStyle = L.muet; ctx.textAlign = 'left';
    ctx.fillText(L.en ? (v === 0 ? '$0' : '$' + (v / 1000) + 'k') : (v === 0 ? '0 $' : (v / 1000) + ' k$'), 2, Y(v) + 4); }});
  ctx.font = '12px IBM Plex Sans'; ctx.fillText(L.revenu, 2, 18);
  // points
  pts.forEach(p => {{
    const u = ease((t - 700 - p.d) / 1200);
    if (p.k === 'p' && t < p.d) return;
    const x = p.x0 + (p.x1 - p.x0) * u, y = p.y0 + (p.y1 - p.y0) * u;
    ctx.globalAlpha = p.k === 'p' ? .32 : (t < 700 ? Math.min(1, t / 500) : .85);
    ctx.fillStyle = C[{{t: 'encre', c: 'graphite', p: 'crayon'}}[p.k]];
    ctx.beginPath(); ctx.arc(x, y, p.k === 'p' ? 2.1 : 2.8, 0, 6.283); ctx.fill();
  }});
  ctx.globalAlpha = 1;
  if (t < 2600) ecrire(L.tirage, W * .32, H * .42 - 64, C.encre, 26);
  // étiquettes des colonnes
  const lab = (k, l1, l2, coul, debut) => {{ if (t > debut) {{ ecrire(l1, col(k), H - 26, coul, 24); ecrire(l2, col(k), H - 6, coul, 19); }} }};
  lab('t', L.t1, L.t2, C.encre, 2000);
  lab('c', L.c1, L.c2, C.graphite, 2000);
  lab('p', L.p1, L.p2, L.muet, 3600);
  // moyennes
  const u1 = ease((t - 2700) / 700), u2 = ease((t - 4700) / 700);
  const ym = {{t: Y(D.m.t), c: Y(D.m.c), p: Y(D.m.p)}};
  trait(col('t') - W * .08, ym.t, col('t') + W * .08, ym.t, C.encre, 3.2, u1);
  trait(col('c') - W * .08, ym.c, col('c') + W * .08, ym.c, C.graphite, 3.2, u1);
  trait(col('p') - W * .11, ym.p, col('p') + W * .11, ym.p, C.rouge, 3.2, u2);
  if (u1 >= 1) {{ ecrire(L.moyenne, col('t') - W * .085, ym.t + 5, C.encre, 20, 'right'); }}
  // comparaisons
  const fx = n => L.en ? (n > 0 ? '+' : '−') + '$' + Math.abs(Math.round(n)).toLocaleString('en-US') : (n > 0 ? '+' : '−') + Math.abs(Math.round(n)).toLocaleString('fr-FR') + ' $';
  const xv = col('c') + W * .1, xr = Math.max(col('p') - W * .13, xv + 14 + largeur(fx(D.m.t - D.m.c), L.vrai) + 26);
  if (t > 5500) {{
    const u3 = ease((t - 5500) / 900), xa = col('t') + W * .085, xb = xr + 15;
    ctx.setLineDash([6, 6]); trait(xa, ym.t, xb, ym.t, C.rouge, 1.8, u3); ctx.setLineDash([]);
  }}
  accolade(xv, ym.c, ym.t, C.encre, (t - 3500) / 700, fx(D.m.t - D.m.c), L.vrai);
  if (t > 5500) accolade(xr, ym.t, ym.p, C.rouge, (t - 6300) / 700, fx(D.m.t - D.m.p), L.naif);
  if (t < 7400) requestAnimationFrame(dessiner);
}}
function lancer() {{ taille(); preparer(); t0 = null; requestAnimationFrame(dessiner); }}
document.getElementById('rejouer').onclick = lancer;
window.addEventListener('resize', () => {{ taille(); preparer(); t0 = performance.now() - 99999; requestAnimationFrame(dessiner); }});
(document.fonts ? document.fonts.load('24px Caveat') : Promise.resolve()).then(lancer);
</script>"""
    _cadre_html(html, hauteur + 20)


# ----------------------------------------------------------------------------- animation 2 : la salle du courrier

def anim_courrier(uplift: np.ndarray, femmes: np.ndarray, seuil: float, hauteur: int = 540) -> None:
    """400 clients de l'échantillon test : l'enveloppe part chez ceux dont l'uplift prédit dépasse le seuil."""
    n = len(uplift)
    cols = 25
    ordre_envoi = np.argsort(-uplift)
    rang = np.empty(n, int); rang[ordre_envoi] = np.arange(n)
    umax = max(float(np.quantile(uplift, .98)), 1e-6)
    clients = [{"u": round(float(u), 4), "f": int(f), "r": int(r), "e": bool(u > seuil)}
               for u, f, r in zip(uplift, femmes, rang)]
    nb = int(sum(c["e"] for c in clients))
    html = f"""{POLICE}
<style>
body{{margin:0;font-family:'IBM Plex Sans',sans-serif;color:{T.TEXTE}}}
.haut{{margin:0 0 4px 4px}}
.cpt{{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:34px;color:{T.ENCRE};white-space:nowrap}}
.cpt small{{font-family:'IBM Plex Sans',sans-serif;font-weight:500;font-size:16px;color:{T.TEXTE};margin-left:8px}}
.cpt span{{background:linear-gradient(transparent 55%,{T.STABILO} 55% 92%,transparent 92%)}}
.leg{{font-family:'Caveat',cursive;font-size:21px;color:{T.MUET}}}
svg .env{{animation:vol .9s cubic-bezier(.2,.7,.3,1) both;animation-delay:var(--d)}}
@keyframes vol{{from{{transform:translate(var(--x0),var(--y0)) scale(.6);opacity:0}}30%{{opacity:1}}to{{transform:translate(0,0) scale(1);opacity:1}}}}
@media (prefers-reduced-motion:reduce){{svg .env{{animation:none}}}}
</style>
<div class="haut"><div class="cpt"><span>{nb}</span> {T.t("sur", "of")} {n}<small>{T.t("clients reçoivent l'e-mail", "customers get the e-mail")}</small></div>
<div class="leg">{T.t("Les plus réceptifs d'abord. Plus le bonhomme est foncé, plus l'e-mail le fait venir. Point rose : achète des articles femmes.", "Most responsive first. The darker the figure, the more the e-mail brings them in. Pink dot: buys women's items.")}</div></div>
<svg id="sv" viewBox="0 0 1000 {hauteur - 90}" width="100%" style="display:block"></svg>
<script>
const CL = {json.dumps(clients)}, cols = {cols}, H = {hauteur - 90}, umax = {umax};
const sv = document.getElementById('sv'); let s = '';
const pasx = 1000 / cols, pasy = (H - 40) / Math.ceil(CL.length / cols);
s += `<rect x="380" y="0" width="240" height="30" rx="4" fill="{T.ENCRE}"/><text x="500" y="21" fill="{T.FOND}" font-family="Caveat" font-size="22" text-anchor="middle">{T.t("bureau d'envoi", "mail office")}</text>`;
CL.forEach((c, i) => {{
  const x = (i % cols) * pasx + pasx / 2, y = 52 + Math.floor(i / cols) * pasy + pasy / 2;
  const a = Math.max(.12, Math.min(1, c.u / umax));
  const coul = c.e ? '{T.ENCRE}' : '{T.CRAYON}';
  s += `<g opacity="${{c.e ? Math.max(.35, a) : .38}}"><circle cx="${{x}}" cy="${{y - 4}}" r="5" fill="${{coul}}"/>`
     + `<path d="M${{x - 8}},${{y + 12}} Q${{x}},${{y - 1}} ${{x + 8}},${{y + 12}}" fill="${{coul}}"/></g>`;
  if (c.f) s += `<circle cx="${{x + 9}}" cy="${{y - 8}}" r="2.4" fill="{T.ROSE}"/>`;
  if (c.e) {{
    const d = Math.min(2.4, c.r * 0.006), x0 = 500 - x, y0 = 15 - (y - 20);
    s += `<g class="env" style="--x0:${{x0}}px;--y0:${{y0}}px;--d:${{d}}s"><g transform="translate(${{x - 8}},${{y - 26}})">`
       + `<rect width="16" height="11" rx="1.5" fill="{T.STABILO}" stroke="{T.ENCRE}" stroke-width="1.3"/>`
       + `<path d="M1,1 L8,6.5 L15,1" fill="none" stroke="{T.ENCRE}" stroke-width="1.2"/></g></g>`;
  }}
}});
sv.innerHTML = s;
</script>"""
    _cadre_html(html, hauteur)
