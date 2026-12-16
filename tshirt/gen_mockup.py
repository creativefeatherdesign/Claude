#!/usr/bin/env python3
"""Turn the uploaded Illustrator tee into a recolourable mockup.

- every class in the original <style> is classified by luminance:
    near-white  -> fabric  (one swappable paint: solid colour or stripe pattern)
    near-black  -> linework
    grey        -> black at alpha (1 - luminance), so it tints with ANY fabric colour
- the background <rect> is dropped (it shares the white class with the fabric)
- a shading layer is clipped to the union of the fabric paths, so highlights
  never wash out the black linework
"""
import re, os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "source-tee.svg")
OUT = os.path.dirname(os.path.abspath(__file__))
raw = open(SRC).read()

# ---- 1. classes -----------------------------------------------------------
style_src = re.search(r"<style>(.*?)</style>", raw, re.S).group(1)
named = {"silver": "#c0c0c0"}
classes = {}
for cls, col in re.findall(r"\.(st\d+)\s*\{\s*fill:\s*([^;}]+)", style_src):
    col = col.strip()
    classes[cls] = named.get(col, col)

def lum(hexcol):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    return 0.2126*r + 0.7152*g + 0.0722*b

FABRIC, INK, SHADE = [], [], {}
for cls, col in classes.items():
    L = lum(col)
    if L > 0.90:   FABRIC.append(cls)
    elif L < 0.40: INK.append(cls)                 # near-black slivers = line work
    else:          SHADE[cls] = round(1 - L, 3)    # grey = fabric + dark tint

# ---- 2. body content ------------------------------------------------------
body = re.search(r'<g id="Generative_Object">(.*)</g>\s*</svg>', raw, re.S).group(1)
body = re.sub(r'<rect class="st25"[^>]*/>', '', body)          # drop backdrop
body = body.strip()

# every grey shape is opaque in the original and sits straight on the black
# silhouette, so pair each one with an opaque fabric copy underneath, in place,
# which keeps the original z-order exactly
def _pair(m):
    return '<path class="fab" d="%s"/><path class="%s" d="%s"/>' % (m.group(2), m.group(1), m.group(2))
body = re.sub(r'<path class="(%s)" d="([^"]+)"\s*/>' % "|".join(SHADE),
              _pair, body)

# union of fabric paths -> clip region for the shading layer
fab_d = re.findall(r'<path class="(?:fab|%s)" d="([^"]+)"' % "|".join(FABRIC), body)
CLIP = "\n      ".join('<path d="%s"/>' % d for d in fab_d)

# ---- 3. shading layer (viewBox 0 0 460 454) -------------------------------
SHADING = """
  <g id="shading" clip-path="url(#PFXfabric)" opacity="var(--shading, 1)">
    <rect x="80" y="50" width="300" height="360" fill="url(#PFXsides)"/>
    <ellipse cx="222" cy="250" rx="80" ry="130" fill="url(#PFXlight)"/>
    <ellipse cx="230" cy="150" rx="70" ry="45"  fill="url(#PFXlight)" opacity=".55"/>
    <ellipse cx="118" cy="152" rx="30" ry="58"  fill="url(#PFXdark)" opacity=".5" transform="rotate(16 118 152)"/>
    <ellipse cx="342" cy="152" rx="30" ry="58"  fill="url(#PFXdark)" opacity=".5" transform="rotate(-16 342 152)"/>
    <ellipse cx="152" cy="130" rx="26" ry="46"  fill="url(#PFXlight)" opacity=".7" transform="rotate(24 152 130)"/>
    <ellipse cx="308" cy="130" rx="26" ry="46"  fill="url(#PFXlight)" opacity=".7" transform="rotate(-24 308 130)"/>
    <ellipse cx="160" cy="196" rx="26" ry="32"  fill="url(#PFXdark)" filter="url(#PFXsoft)"/>
    <ellipse cx="300" cy="196" rx="26" ry="32"  fill="url(#PFXdark)" filter="url(#PFXsoft)"/>
    <ellipse cx="230" cy="124" rx="52" ry="20"  fill="url(#PFXdark)" filter="url(#PFXsoft)" opacity=".85"/>
    <ellipse cx="230" cy="96"  rx="34" ry="16" fill="#000" opacity=".34" filter="url(#PFXsoft)"/>
    <ellipse cx="230" cy="88"  rx="30" ry="10" fill="#000" opacity=".22"/>
    <ellipse cx="175" cy="300" rx="16" ry="100" fill="url(#PFXdark)" opacity=".35" transform="rotate(-3 175 300)"/>
    <ellipse cx="287" cy="305" rx="15" ry="95"  fill="url(#PFXdark)" opacity=".3" transform="rotate(4 287 305)"/>
    <ellipse cx="205" cy="295" rx="20" ry="100" fill="url(#PFXlight)" opacity=".4"/>
    <ellipse cx="258" cy="295" rx="18" ry="95"  fill="url(#PFXlight)" opacity=".35"/>
    <ellipse cx="195" cy="358" rx="52" ry="8"   fill="url(#PFXdark)" opacity=".45" transform="rotate(12 195 358)"/>
    <ellipse cx="272" cy="350" rx="46" ry="7"   fill="url(#PFXdark)" opacity=".38" transform="rotate(-10 272 350)"/>
    <rect x="80" y="50" width="300" height="360" fill="url(#PFXhem)"/>
  </g>"""

DEFS = """
    <linearGradient id="PFXsides" gradientUnits="userSpaceOnUse" x1="97" y1="0" x2="363" y2="0">
      <stop offset="0"   stop-color="#000" stop-opacity=".20"/>
      <stop offset=".10" stop-color="#000" stop-opacity=".07"/>
      <stop offset=".30" stop-color="#000" stop-opacity="0"/>
      <stop offset=".70" stop-color="#000" stop-opacity="0"/>
      <stop offset=".90" stop-color="#000" stop-opacity=".07"/>
      <stop offset="1"   stop-color="#000" stop-opacity=".20"/>
    </linearGradient>
    <linearGradient id="PFXhem" gradientUnits="userSpaceOnUse" x1="0" y1="50" x2="0" y2="410">
      <stop offset=".74" stop-color="#000" stop-opacity="0"/>
      <stop offset="1"   stop-color="#000" stop-opacity=".14"/>
    </linearGradient>
    <radialGradient id="PFXdark">
      <stop offset="0"   stop-color="#000" stop-opacity=".30"/>
      <stop offset=".55" stop-color="#000" stop-opacity=".13"/>
      <stop offset="1"   stop-color="#000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="PFXlight">
      <stop offset="0"   stop-color="#fff" stop-opacity=".45"/>
      <stop offset=".6"  stop-color="#fff" stop-opacity=".15"/>
      <stop offset="1"   stop-color="#fff" stop-opacity="0"/>
    </radialGradient>
    <filter id="PFXsoft" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="9"/>
    </filter>
    <clipPath id="PFXfabric">
      CLIPPATHS
    </clipPath>"""

def stripes(pid, bg, fg, pitch, sag=6):
    band = pitch / 2
    return (f'<pattern id="{pid}" patternUnits="userSpaceOnUse" x="0" y="0" '
            f'width="460" height="{pitch}">\n'
            f'      <rect width="460" height="{pitch}" fill="{bg}"/>\n'
            f'      <path d="M 0,0 C 115,{sag} 345,{sag} 460,0 L 460,{band} '
            f'C 345,{band+sag} 115,{band+sag} 0,{band} Z" fill="{fg}"/>\n'
            f'    </pattern>')

def build(fabric, extra_defs="", pfx="", shading=1.0, ink="#0b0b0b"):
    css = []
    css.append("    .fab, .%s { fill: var(--fabric, %s); }" % (", .".join(sorted(FABRIC)), fabric))
    css.append("    .%s { fill: var(--ink, %s); }" % (", .".join(sorted(INK)), ink))
    for cls, a in sorted(SHADE.items(), key=lambda kv: -kv[1]):
        css.append("    .%s { fill: #000; fill-opacity: %s; }" % (cls, a))
    out = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 454" width="460" height="454"
     style="--fabric:{fabric}; --ink:{ink}; --shading:{shading}">
  <defs>
    <style>
{chr(10).join(css)}
    </style>
    {extra_defs}{DEFS.replace("CLIPPATHS", CLIP)}
  </defs>
  <g id="tee">
    {body}
  </g>{SHADING}
</svg>
"""
    return out.replace("PFX", pfx)

os.makedirs(OUT, exist_ok=True)
variants = [
    ("v-white.svg",        "White",                 "#ffffff", ""),
    ("v-stripe-red.svg",   "Red / white stripes",   "url(#r-stripes)",  stripes("r-stripes", "#f7f5f2", "#d2342f", 34)),
    ("v-stripe-navy.svg",  "Breton navy stripes",   "url(#n-stripes)",  stripes("n-stripes", "#fbfbf9", "#1f3c88", 20, 4)),
    ("v-red.svg",          "Solid red",             "#cf2b2b", ""),
    ("v-sage.svg",         "Sage",                  "#8aa38b", ""),
    ("v-charcoal.svg",     "Charcoal",              "#3a3f45", ""),
]
for i, (fn, label, fab, pat) in enumerate(variants):
    pfx = "v%d-" % i
    pat = pat.replace("r-stripes", pfx + "stripes").replace("n-stripes", pfx + "stripes")
    fab = fab.replace("r-stripes", pfx + "stripes").replace("n-stripes", pfx + "stripes")
    open(os.path.join(OUT, fn), "w").write(build(fab, pat, pfx))
    print("wrote", fn)

print("fabric classes:", FABRIC, "| ink:", INK, "| shaded:", len(SHADE))

# ---------------------------------------------------------------- live page -
UI_PATTERNS = (
    stripes("ui-wide", "var(--stripe-bg,#f7f5f2)", "var(--stripe-fg,#d2342f)", 34, 6)
    + "\n    "
    + stripes("ui-thin", "var(--stripe-bg,#fbfbf9)", "var(--stripe-fg,#1f3c88)", 20, 4)
)
ui = build("#ffffff", UI_PATTERNS, "ui-")
ui = ui.replace('<svg xmlns="http://www.w3.org/2000/svg" ', '<svg id="tee-svg" xmlns="http://www.w3.org/2000/svg" ')
ui = ui.replace(' width="460" height="454"', '')

swatches = ["#ffffff", "#e9e5dd", "#cf2b2b", "#d2342f", "#1f3c88", "#2f6f4e",
            "#8aa38b", "#e8b84b", "#d98fae", "#3a3f45", "#1a1a1a", "#7a5c3e"]
sw_html = "".join('<button class="sw" style="background:%s" data-c="%s"></button>' % (c, c) for c in swatches)

gallery = "".join(
    '<figure><img src="%s" alt="%s"><figcaption>%s</figcaption></figure>' % (fn, label, label)
    for fn, label, _, _ in variants)

html = """<!doctype html>
<meta charset="utf-8">
<title>T-shirt mockup — colours, stripes, shading</title>
<meta name="claude:search" content="An interactive t-shirt mockup. Pick a fabric colour from swatches or a colour picker, switch horizontal stripes on in wide or thin breton width, set the stripe and background colours, fade a shading overlay, and change the outline colour. A gallery below shows six ready-made versions. Also known as an apparel mockup, tee colourway tool, or garment flat recolourer.">
<style>
  :root { color-scheme: light }
  body { margin:0; padding:32px; background:#eceae6; font:14px/1.5 system-ui,-apple-system,sans-serif; color:#2b2b2b }
  h1 { font-size:17px; font-weight:650; margin:0 0 4px }
  p.sub { margin:0 0 24px; color:#6b6b6b }
  .wrap { display:flex; gap:32px; flex-wrap:wrap; align-items:flex-start;
          background:#fff; border-radius:16px; padding:24px; box-shadow:0 1px 4px rgba(0,0,0,.08) }
  #stage { flex:0 0 380px; display:flex; align-items:center; justify-content:center;
           background:#f6f5f3; border-radius:12px; padding:12px }
  #tee-svg { width:100%; height:auto; display:block }
  .panel { flex:1 1 300px; min-width:280px }
  fieldset { border:0; border-top:1px solid #e6e4e0; margin:0 0 18px; padding:14px 0 0 }
  legend { font-size:11px; letter-spacing:.09em; text-transform:uppercase; color:#8a8a8a; padding:0 }
  .sw { width:34px; height:34px; border-radius:8px; border:1px solid rgba(0,0,0,.18);
        cursor:pointer; padding:0; margin:0 7px 7px 0 }
  .sw:hover { outline:2px solid #999; outline-offset:2px }
  .seg button { font:inherit; padding:7px 13px; border:1px solid #d8d5d0; background:#fff;
                cursor:pointer; margin:0 6px 6px 0; border-radius:8px }
  .seg button[aria-pressed="true"] { background:#2b2b2b; color:#fff; border-color:#2b2b2b }
  label.row { display:flex; align-items:center; gap:10px; margin:9px 0 }
  label.row span { width:112px; color:#555 }
  input[type=range] { flex:1 }
  input[type=color] { width:44px; height:30px; padding:0; border:1px solid #d8d5d0;
                      border-radius:6px; background:#fff; cursor:pointer }
  code { background:#f3f1ee; padding:2px 6px; border-radius:5px; font-size:12.5px }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:18px;
          max-width:1180px; margin-top:28px }
  figure { margin:0; background:#fff; border-radius:12px; padding:14px;
           box-shadow:0 1px 4px rgba(0,0,0,.08) }
  figure img { width:100%; height:auto; display:block }
  figcaption { text-align:center; margin-top:8px; color:#6b6b6b; font-size:12.5px }
</style>

<h1>T-shirt mockup — one fabric paint, one shading layer</h1>
<p class="sub">The fabric is a single CSS variable. Everything grey in the original line art became black-at-alpha, so it tints with whatever colour you pick.</p>

<div class="wrap">
  <div id="stage">
PLACEHOLDER_SVG
  </div>

  <div class="panel">
    <fieldset>
      <legend>Fabric</legend>
      SWATCHES
      <label class="row"><span>Custom</span><input type="color" id="custom" value="#cf2b2b"></label>
    </fieldset>

    <fieldset>
      <legend>Stripes</legend>
      <div class="seg" id="stripe-mode">
        <button data-m="none" aria-pressed="true">None</button>
        <button data-m="wide">Wide</button>
        <button data-m="thin">Breton</button>
      </div>
      <label class="row"><span>Stripe colour</span><input type="color" id="sfg" value="#d2342f"></label>
      <label class="row"><span>Background</span><input type="color" id="sbg" value="#f7f5f2"></label>
    </fieldset>

    <fieldset>
      <legend>Shading</legend>
      <label class="row"><span>Overlay</span><input type="range" id="shade" min="0" max="1.4" step="0.05" value="1"></label>
      <label class="row"><span>Line colour</span><input type="color" id="ink" value="#0b0b0b"></label>
    </fieldset>

    <fieldset>
      <legend>In your own code</legend>
      <p style="margin:0;color:#555">Solid: <code id="snippet">--fabric:#cf2b2b</code><br>
      Stripes: <code>--fabric:url(#ui-wide)</code></p>
    </fieldset>
  </div>
</div>

<div class="grid">
GALLERY
</div>

<script>
  const svg = document.getElementById('tee-svg');
  const snip = document.getElementById('snippet');
  let mode = 'none', solid = '#ffffff';

  function apply() {
    if (mode === 'none') { svg.style.setProperty('--fabric', solid); snip.textContent = '--fabric:' + solid; }
    else { svg.style.setProperty('--fabric', 'url(#ui-' + mode + ')'); snip.textContent = '--fabric:url(#ui-' + mode + ')'; }
  }
  document.querySelectorAll('.sw').forEach(b => b.onclick = () => {
    solid = b.dataset.c; mode = 'none';
    document.querySelectorAll('#stripe-mode button').forEach(x => x.setAttribute('aria-pressed', x.dataset.m === 'none'));
    apply();
  });
  document.getElementById('custom').oninput = e => { solid = e.target.value; mode = 'none';
    document.querySelectorAll('#stripe-mode button').forEach(x => x.setAttribute('aria-pressed', x.dataset.m === 'none'));
    apply(); };
  document.querySelectorAll('#stripe-mode button').forEach(b => b.onclick = () => {
    mode = b.dataset.m;
    document.querySelectorAll('#stripe-mode button').forEach(x => x.setAttribute('aria-pressed', x === b));
    apply();
  });
  document.getElementById('sfg').oninput  = e => svg.style.setProperty('--stripe-fg', e.target.value);
  document.getElementById('sbg').oninput  = e => svg.style.setProperty('--stripe-bg', e.target.value);
  document.getElementById('shade').oninput = e => svg.style.setProperty('--shading', e.target.value);
  document.getElementById('ink').oninput   = e => svg.style.setProperty('--ink', e.target.value);
</script>
"""
html = html.replace("PLACEHOLDER_SVG", ui).replace("SWATCHES", sw_html).replace("GALLERY", gallery)
open(os.path.join(OUT, "index.html"), "w").write(html)
print("wrote index.html")
