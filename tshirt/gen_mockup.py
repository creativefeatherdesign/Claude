#!/usr/bin/env python3
"""Build recolourable t-shirt mockups from the Illustrator line art.

The original paints the whole shirt as one black silhouette, then covers the
inside with white and grey shapes, so the "outlines" are the black backdrop
showing through the gaps.  This rewrites it into three paintable regions:

    .fab   body fabric        -> solid colour or a stripe pattern
    .trim  collar + cuffs     -> always solid, so stripes never cross them
    .hem   bottom band        -> follows the fabric unless told otherwise

Grey shapes keep their shading by sitting on an opaque copy of whichever
region they belong to, tinted with black at (1 - luminance).  Black at alpha
is arithmetically identical to a multiply blend, so it darkens any colour
without shifting its hue and needs no mix-blend-mode.

Two output flavours:
    literal=True   every fill is a presentation attribute, no CSS at all
                   -> safest for Illustrator / Inkscape / Elementor uploads
    literal=False  fills are CSS custom properties -> for the live web page
"""
import re, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC  = os.path.join(HERE, "source-tee.svg")
OUT  = HERE

# path indices in source order (verified by rendering them in flat colour)
TRIM_IDX = {6, 8, 12, 20, 21, 22, 23}   # collar band, V ring, collar inside, both cuffs
HEM_IDX  = {4, 24, 25}                  # bottom band

raw = open(SRC).read()

# ---- 1. classify the original classes by luminance ------------------------
style_src = re.search(r"<style>(.*?)</style>", raw, re.S).group(1)
named = {"silver": "#c0c0c0"}
classes = {c: named.get(v.strip(), v.strip())
           for c, v in re.findall(r"\.(st\d+)\s*\{\s*fill:\s*([^;}]+)", style_src)}

def lum(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i+2], 16) / 255 for i in (0, 2, 4))
    return 0.2126*r + 0.7152*g + 0.0722*b

FABRIC = {c for c, v in classes.items() if lum(v) > 0.90}
INK    = {c for c, v in classes.items() if lum(v) < 0.40}
SHADE  = {c: round(1 - lum(v), 3) for c, v in classes.items() if 0.40 <= lum(v) <= 0.90}

# ---- 2. rebuild the drawing -----------------------------------------------
body = re.search(r'<g id="Generative_Object">(.*)</g>\s*</svg>', raw, re.S).group(1)
body = re.sub(r'<rect class="st25"[^>]*/>', '', body).strip()

def rebuild(paint, ink_attr, shade_attr):
    """paint(region) -> fill value; *_attr(x) -> the attribute text to emit."""
    i = [-1]
    def one(m):
        i[0] += 1
        cls, d = m.group(1), m.group(2)
        region = "trim" if i[0] in TRIM_IDX else ("hem" if i[0] in HEM_IDX else "fab")
        if cls in INK:
            return '<path %s d="%s"/>' % (ink_attr, d)
        if cls in FABRIC:
            return '<path %s d="%s"/>' % (paint(region), d)
        # grey: opaque region copy underneath, dark tint on top, order preserved
        return ('<path %s d="%s"/><path %s d="%s"/>'
                % (paint(region), d, shade_attr(SHADE[cls]), d))
    return re.sub(r'<path class="(st\d+)" d="([^"]+)"\s*/>', one, body)

# every paintable path also defines the clip for the shading layer
CLIP = "\n      ".join(
    '<path d="%s"/>' % d for c, d in
    re.findall(r'<path class="(st\d+)" d="([^"]+)"', body) if c not in INK)

# ---- 3. shading layer (viewBox 0 0 460 454) -------------------------------
SHADING = """
  <g id="shading" clip-path="url(#PFXfabric)" opacity="OPACITY">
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
    <ellipse cx="230" cy="96"  rx="34" ry="16"  fill="#000" opacity=".34" filter="url(#PFXsoft)"/>
    <ellipse cx="230" cy="88"  rx="30" ry="10"  fill="#000" opacity=".22"/>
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

def stripe_pattern(pid, bg, fg, pitch, sag=6):
    band = pitch / 2
    return (f'<pattern id="{pid}" patternUnits="userSpaceOnUse" x="0" y="0" '
            f'width="460" height="{pitch}">\n'
            f'      <rect width="460" height="{pitch}" fill="{bg}"/>\n'
            f'      <path d="M 0,0 C 115,{sag} 345,{sag} 460,0 L 460,{band} '
            f'C 345,{band+sag} 115,{band+sag} 0,{band} Z" fill="{fg}"/>\n'
            f'    </pattern>')

# ---- 4. assemble ----------------------------------------------------------
def make(fab, trim, hem, defs="", pfx="", ink="#0b0b0b", shading="1", literal=True):
    if literal:
        paint = {"fab": fab, "trim": trim, "hem": hem}
        drawing = rebuild(lambda r: 'fill="%s"' % paint[r],
                          'fill="%s"' % ink,
                          lambda a: 'fill="#000" fill-opacity="%s"' % a)
        head, style = "", ""
    else:
        drawing = rebuild(lambda r: 'class="%s"' % r, 'class="ink"',
                          lambda a: 'fill="#000" fill-opacity="%s"' % a)
        head = (' style="--fabric:%s; --trim:%s; --hem:%s; --ink:%s; --shading:%s"'
                % (fab, trim, hem, ink, shading))
        style = ("""<style>
      .fab  { fill: var(--fabric, %s); }
      .trim { fill: var(--trim, var(--fabric, %s)); }
      .hem  { fill: var(--hem, var(--fabric, %s)); }
      .ink  { fill: var(--ink, %s); }
    </style>
    """ % (fab, fab, fab, ink))

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 460 454" width="460" height="454"{head}>
  <defs>
    {style}{defs}{DEFS.replace("CLIPPATHS", CLIP)}
  </defs>
  <g id="tee">
    {drawing}
  </g>{SHADING.replace("OPACITY", shading if not literal else "1")}
</svg>
"""
    return svg.replace("PFX", pfx)


WIDE, BRETON = 34, 20
VARIANTS = [
    # file,                  label,                     fabric,                            trim,      hem
    ("tee-white.svg",        "White",                   "#ffffff",                         "#ffffff", None),
    ("tee-red.svg",          "Red",                     "#cf2b2b",                         "#ffffff", None),
    ("tee-navy.svg",         "Navy",                    "#1f3c88",                         "#ffffff", None),
    ("tee-sage.svg",         "Sage",                    "#8aa38b",                         "#ffffff", None),
    ("tee-mustard.svg",      "Mustard",                 "#d9a62e",                         "#ffffff", None),
    ("tee-charcoal.svg",     "Charcoal",                "#3a3f45",                         "#ffffff", None),
    ("tee-stripe-red.svg",   "Red stripes",             ("#f7f5f2", "#cf2b2b", WIDE,   6), "#ffffff", None),
    ("tee-stripe-navy.svg",  "Breton navy",             ("#fbfbf9", "#1f3c88", BRETON, 4), "#ffffff", None),
    ("tee-stripe-black.svg", "Black stripes",           ("#f5f4f1", "#242424", WIDE,   6), "#ffffff", None),
    ("tee-ringer-red.svg",   "Red stripes, white hem",  ("#f7f5f2", "#cf2b2b", WIDE,   6), "#ffffff", "#ffffff"),
]

def build_all():
    made = []
    for i, (fn, label, fab, trim, hem) in enumerate(VARIANTS):
        pfx, defs = "t%d-" % i, ""
        if isinstance(fab, tuple):
            bg, fg, pitch, sag = fab
            pid = pfx + "stripes"
            defs = stripe_pattern(pid, bg, fg, pitch, sag) + "\n    "
            fab = "url(#%s)" % pid
        open(os.path.join(OUT, fn), "w").write(
            make(fab, trim, hem or fab, defs, pfx))
        made.append((fn, label))
        print("wrote", fn)
    return made


# ---- 5. web template + live page ------------------------------------------
UI_PATTERNS = (
    stripe_pattern("ui-wide", "var(--stripe-bg,#f7f5f2)", "var(--stripe-fg,#cf2b2b)", WIDE, 6)
    + "\n    " +
    stripe_pattern("ui-thin", "var(--stripe-bg,#fbfbf9)", "var(--stripe-fg,#1f3c88)", BRETON, 4))

SWATCHES = ["#ffffff", "#e9e5dd", "#cf2b2b", "#1f3c88", "#2f6f4e", "#8aa38b",
            "#d9a62e", "#d98fae", "#3a3f45", "#1a1a1a", "#7a5c3e", "#6b4e9e"]

PAGE = """<!doctype html>
<meta charset="utf-8">
<title>T-shirt mockup — colours, stripes, shading</title>
<meta name="claude:search" content="An interactive t-shirt mockup. Pick a fabric colour, switch horizontal stripes on in wide or breton width, set stripe colours, and keep the collar and sleeve cuffs in a solid trim colour so stripes never run across them. A shading overlay can be faded up or down and the outline colour changed. A gallery below shows ten ready-made versions. Also known as an apparel mockup, tee colourway tool, or garment flat recolourer.">
<style>
  body { margin:0; padding:32px; background:#eceae6; font:14px/1.5 system-ui,-apple-system,sans-serif; color:#2b2b2b }
  h1 { font-size:17px; font-weight:650; margin:0 0 4px }
  p.sub { margin:0 0 24px; color:#6b6b6b; max-width:62ch }
  .wrap { display:flex; gap:32px; flex-wrap:wrap; align-items:flex-start;
          background:#fff; border-radius:16px; padding:24px; box-shadow:0 1px 4px rgba(0,0,0,.08) }
  #stage { flex:0 0 360px; display:flex; align-items:center; justify-content:center;
           background:#f6f5f3; border-radius:12px; padding:12px }
  #tee-svg { width:100%; height:auto; display:block }
  .panel { flex:1 1 320px; min-width:300px }
  fieldset { border:0; border-top:1px solid #e6e4e0; margin:0 0 16px; padding:13px 0 0 }
  legend { font-size:11px; letter-spacing:.09em; text-transform:uppercase; color:#8a8a8a; padding:0 }
  .sw { width:32px; height:32px; border-radius:8px; border:1px solid rgba(0,0,0,.18);
        cursor:pointer; padding:0; margin:0 6px 6px 0 }
  .sw:hover { outline:2px solid #999; outline-offset:2px }
  .seg button { font:inherit; padding:6px 12px; border:1px solid #d8d5d0; background:#fff;
                cursor:pointer; margin:0 6px 6px 0; border-radius:8px }
  .seg button[aria-pressed="true"] { background:#2b2b2b; color:#fff; border-color:#2b2b2b }
  label.row { display:flex; align-items:center; gap:10px; margin:8px 0 }
  label.row > span { width:120px; color:#555 }
  input[type=range] { flex:1 }
  input[type=color] { width:44px; height:28px; padding:0; border:1px solid #d8d5d0;
                      border-radius:6px; background:#fff; cursor:pointer }
  code { background:#f3f1ee; padding:2px 6px; border-radius:5px; font-size:12.5px }
  .grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:16px;
          max-width:1180px; margin-top:26px }
  figure { margin:0; background:#fff; border-radius:12px; padding:12px;
           box-shadow:0 1px 4px rgba(0,0,0,.08) }
  figure img { width:100%; height:auto; display:block }
  figcaption { text-align:center; margin-top:8px; color:#6b6b6b; font-size:12.5px }
</style>

<h1>T-shirt mockup — one fabric paint, one shading layer</h1>
<p class="sub">Collar and sleeve cuffs are a separate <code>--trim</code> region, white by default, so stripes never run across them. The bottom band follows the fabric unless you switch it to the trim colour.</p>

<div class="wrap">
  <div id="stage">
SVG_HERE
  </div>

  <div class="panel">
    <fieldset>
      <legend>Fabric</legend>
      SWATCH_HTML
      <label class="row"><span>Custom</span><input type="color" id="custom" value="#cf2b2b"></label>
    </fieldset>

    <fieldset>
      <legend>Stripes</legend>
      <div class="seg" id="stripe-mode">
        <button data-m="none" aria-pressed="true">None</button>
        <button data-m="wide">Wide</button>
        <button data-m="thin">Breton</button>
      </div>
      <label class="row"><span>Stripe</span><input type="color" id="sfg" value="#cf2b2b"></label>
      <label class="row"><span>Background</span><input type="color" id="sbg" value="#f7f5f2"></label>
    </fieldset>

    <fieldset>
      <legend>Collar &amp; cuffs (white by default)</legend>
      <label class="row"><span>Trim colour</span><input type="color" id="trim" value="#ffffff"></label>
      <div class="seg" id="hem-mode">
        <button data-h="fabric" aria-pressed="true">Hem striped</button>
        <button data-h="trim">Hem solid</button>
      </div>
    </fieldset>

    <fieldset>
      <legend>Shading</legend>
      <label class="row"><span>Overlay</span><input type="range" id="shade" min="0" max="1.4" step="0.05" value="1"></label>
      <label class="row"><span>Outline</span><input type="color" id="ink" value="#0b0b0b"></label>
    </fieldset>

    <fieldset>
      <legend>In your own code</legend>
      <p style="margin:0;color:#555"><code id="snippet">--fabric:#ffffff; --trim:#ffffff</code></p>
    </fieldset>
  </div>
</div>

<div class="grid">
GALLERY
</div>

<script>
  const svg  = document.getElementById('tee-svg');
  const snip = document.getElementById('snippet');
  let mode = 'none', solid = '#ffffff';

  function setPressed(sel, test) {
    document.querySelectorAll(sel).forEach(x => x.setAttribute('aria-pressed', test(x)));
  }
  function apply() {
    const fab = mode === 'none' ? solid : 'url(#ui-' + mode + ')';
    svg.style.setProperty('--fabric', fab);
    snip.textContent = '--fabric:' + fab + '; --trim:' +
      (svg.style.getPropertyValue('--trim') || '#ffffff');
  }
  document.querySelectorAll('.sw').forEach(b => b.onclick = () => {
    solid = b.dataset.c; mode = 'none';
    setPressed('#stripe-mode button', x => x.dataset.m === 'none');
    apply();
  });
  document.getElementById('custom').oninput = e => {
    solid = e.target.value; mode = 'none';
    setPressed('#stripe-mode button', x => x.dataset.m === 'none'); apply();
  };
  document.querySelectorAll('#stripe-mode button').forEach(b => b.onclick = () => {
    mode = b.dataset.m;
    setPressed('#stripe-mode button', x => x === b);
    apply();
  });
  document.getElementById('sfg').oninput = e => {
    svg.style.setProperty('--stripe-fg', e.target.value); apply();
  };
  document.getElementById('sbg').oninput  = e => svg.style.setProperty('--stripe-bg', e.target.value);
  document.getElementById('trim').oninput = e => { svg.style.setProperty('--trim', e.target.value); apply(); };
  document.querySelectorAll('#hem-mode button').forEach(b => b.onclick = () => {
    svg.style.setProperty('--hem', b.dataset.h === 'trim' ? 'var(--trim)' : 'var(--fabric)');
    setPressed('#hem-mode button', x => x === b);
  });
  document.getElementById('shade').oninput = e => svg.style.setProperty('--shading', e.target.value);
  document.getElementById('ink').oninput   = e => svg.style.setProperty('--ink', e.target.value);
</script>
"""

def build_page(made):
    ui = make("#ffffff", "#ffffff", "var(--fabric)", UI_PATTERNS + "\n    ", "ui-", literal=False)
    ui = ui.replace('<svg xmlns=', '<svg id="tee-svg" xmlns=').replace(' width="460" height="454"', '')
    sw = "".join('<button class="sw" style="background:%s" data-c="%s"></button>' % (c, c)
                 for c in SWATCHES)
    gal = "".join('<figure><img src="%s" alt="%s"><figcaption>%s</figcaption></figure>' % (f, l, l)
                  for f, l in made)
    page = (PAGE.replace("SVG_HERE", ui).replace("SWATCH_HTML", sw).replace("GALLERY", gal))
    open(os.path.join(OUT, "index.html"), "w").write(page)
    print("wrote index.html")

    tpl = make("#ffffff", "#ffffff", "var(--fabric)", UI_PATTERNS + "\n    ", "ui-", literal=False)
    open(os.path.join(OUT, "tee-template.svg"), "w").write(tpl)
    print("wrote tee-template.svg")


if __name__ == "__main__":
    build_page(build_all())
