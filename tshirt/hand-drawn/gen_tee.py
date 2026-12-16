#!/usr/bin/env python3
"""Generate a simulated t-shirt SVG: one silhouette path + a reusable shading overlay."""
import os

OUT = "/home/user/Claude/tshirt"

BODY = (
    "M 222,56 "
    "C 196,60 150,72 112,96 "
    "C 86,132 60,200 46,282 "
    "C 80,306 112,320 140,318 "
    "C 146,310 150,300 150,292 "
    "C 148,350 144,430 142,486 "
    "C 139,556 133,620 126,672 "
    "C 182,690 240,696 300,696 "
    "C 360,696 418,690 474,672 "
    "C 467,620 461,556 458,486 "
    "C 456,430 452,350 450,292 "
    "C 450,300 454,310 460,318 "
    "C 488,320 520,306 554,282 "
    "C 540,200 514,132 488,96 "
    "C 450,72 404,60 378,56 "
    "C 372,76 342,92 300,92 "
    "C 258,92 228,76 222,56 Z"
)

COLLAR_OUT = ("M 222,56 C 226,38 258,28 300,28 C 342,28 374,38 378,56 "
              "C 372,76 342,92 300,92 C 258,92 228,76 222,56 Z")
COLLAR_IN = ("M 236,56 C 240,43 264,34 300,34 C 336,34 360,43 364,56 "
             "C 358,71 336,81 300,81 C 264,81 240,71 236,56 Z")
COLLAR_RING = COLLAR_OUT + " " + COLLAR_IN

# ---------------------------------------------------------------- shading ---
SHADING = """
  <!-- ===== shading overlay: pure black / white alpha, so it works over ANY fabric fill ===== -->
  <g clip-path="url(#clip-body)">
    <!-- rounded-body falloff on both sides -->
    <rect x="0" y="0" width="600" height="720" fill="url(#g-sides)"/>
    <!-- broad chest / shoulder light -->
    <ellipse cx="292" cy="320" rx="180" ry="250" fill="url(#g-light)"/>
    <ellipse cx="300" cy="150" rx="150" ry="80"  fill="url(#g-light)" opacity=".45"/>
    <!-- sleeve volume: dark at the outer roll, light on the cap -->
    <ellipse cx="60"  cy="250" rx="46" ry="100" fill="url(#g-dark)" opacity=".7" transform="rotate(14 60 250)"/>
    <ellipse cx="540" cy="250" rx="46" ry="100" fill="url(#g-dark)" opacity=".7" transform="rotate(-14 540 250)"/>
    <ellipse cx="122" cy="178" rx="44" ry="86"  fill="url(#g-light)" opacity=".75" transform="rotate(24 122 178)"/>
    <ellipse cx="478" cy="178" rx="44" ry="86"  fill="url(#g-light)" opacity=".75" transform="rotate(-24 478 178)"/>
    <!-- armpit / sleeve-against-body shadow -->
    <ellipse cx="158" cy="296" rx="38" ry="50" fill="url(#g-dark)" filter="url(#soft)"/>
    <ellipse cx="442" cy="296" rx="38" ry="50" fill="url(#g-dark)" filter="url(#soft)"/>
    <!-- shadow cast by the collar -->
    <ellipse cx="300" cy="104" rx="84" ry="24" fill="url(#g-dark)" filter="url(#soft)" opacity=".85"/>
    <!-- shoulder seam shadows -->
    <path d="M 226,60 C 200,68 154,82 120,102" stroke="rgba(0,0,0,.14)" stroke-width="8" fill="none" filter="url(#soft-s)"/>
    <path d="M 374,60 C 400,68 446,82 480,102" stroke="rgba(0,0,0,.14)" stroke-width="8" fill="none" filter="url(#soft-s)"/>
    <!-- vertical drape folds -->
    <ellipse cx="206" cy="450" rx="24" ry="210" fill="url(#g-dark)" opacity=".6" transform="rotate(-3 206 450)"/>
    <ellipse cx="398" cy="460" rx="22" ry="200" fill="url(#g-dark)" opacity=".55" transform="rotate(4 398 460)"/>
    <ellipse cx="252" cy="440" rx="30" ry="200" fill="url(#g-light)" opacity=".45" transform="rotate(-2 252 440)"/>
    <ellipse cx="350" cy="440" rx="26" ry="190" fill="url(#g-light)" opacity=".38" transform="rotate(3 350 440)"/>
    <!-- soft diagonal creases low on the body -->
    <ellipse cx="236" cy="606" rx="84" ry="11" fill="url(#g-dark)" opacity=".45" transform="rotate(14 236 606)"/>
    <ellipse cx="374" cy="588" rx="74" ry="10" fill="url(#g-dark)" opacity=".38" transform="rotate(-12 374 588)"/>
    <!-- hem fall-off -->
    <rect x="0" y="0" width="600" height="720" fill="url(#g-hem)"/>
  </g>
"""

HEMLINES = """
  <!-- ===== seams / stitch lines ===== -->
  <g fill="none" stroke="rgba(0,0,0,.16)" stroke-width="2" stroke-linecap="round">
    <path d="M 50,264 C 82,292 112,304 139,301"/>
    <path d="M 550,264 C 518,292 488,304 461,301"/>
    <path d="M 128,652 C 182,672 240,678 300,678 C 360,678 418,672 472,652"/>
  </g>
"""


IDS = ["stripes","clip-body","clip-hole","clip-collar","g-sides","g-hem",
       "g-dark","g-light","g-inside","soft-s","soft"]


def svg(fabric, trim=None, extra_defs="", width=600, height=720, standalone=True, pfx=""):
    trim = trim or fabric
    head = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 720" '
            'width="%d" height="%d">' % (width, height)) if standalone else ""
    tail = "</svg>" if standalone else ""
    out = f"""{head}
  <defs>
    {extra_defs}
    <clipPath id="clip-body"><path d="{BODY}"/></clipPath>
    <clipPath id="clip-hole"><path d="{COLLAR_IN}"/></clipPath>
    <clipPath id="clip-collar"><path d="{COLLAR_RING}" clip-rule="evenodd"/></clipPath>

    <linearGradient id="g-sides" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0"    stop-color="#000" stop-opacity=".26"/>
      <stop offset=".10"  stop-color="#000" stop-opacity=".12"/>
      <stop offset=".28"  stop-color="#000" stop-opacity="0"/>
      <stop offset=".72"  stop-color="#000" stop-opacity="0"/>
      <stop offset=".90"  stop-color="#000" stop-opacity=".12"/>
      <stop offset="1"    stop-color="#000" stop-opacity=".26"/>
    </linearGradient>
    <linearGradient id="g-hem" x1="0" y1="0" x2="0" y2="1">
      <stop offset=".70" stop-color="#000" stop-opacity="0"/>
      <stop offset="1"   stop-color="#000" stop-opacity=".22"/>
    </linearGradient>
    <radialGradient id="g-dark">
      <stop offset="0"   stop-color="#000" stop-opacity=".30"/>
      <stop offset=".55" stop-color="#000" stop-opacity=".13"/>
      <stop offset="1"   stop-color="#000" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="g-light">
      <stop offset="0"   stop-color="#fff" stop-opacity=".44"/>
      <stop offset=".6"  stop-color="#fff" stop-opacity=".15"/>
      <stop offset="1"   stop-color="#fff" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="g-inside" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0"   stop-color="#cfcfcf"/>
      <stop offset=".55" stop-color="#e6e6e6"/>
      <stop offset="1"   stop-color="#f4f4f4"/>
    </linearGradient>
    <filter id="soft" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="14"/>
    </filter>
    <filter id="soft-s" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="5"/>
    </filter>
  </defs>

  <!-- inside of the neck, seen through the collar -->
  <path d="{COLLAR_IN}" fill="url(#g-inside)"/>
  <g clip-path="url(#clip-hole)">
    <ellipse cx="300" cy="30" rx="60" ry="14" fill="url(#g-dark)" filter="url(#soft-s)"/>
  </g>

  <!-- ===== fabric ===== -->
  <path d="{BODY}" fill="{fabric}"/>
{SHADING}
{HEMLINES}

  <!-- ===== collar ribbing ===== -->
  <path d="{COLLAR_RING}" fill="{trim}" fill-rule="evenodd"/>
  <g clip-path="url(#clip-collar)">
    <rect x="0" y="0" width="600" height="720" fill="url(#g-sides)" opacity=".8"/>
    <ellipse cx="300" cy="36" rx="84" ry="18" fill="url(#g-light)"/>
    <ellipse cx="300" cy="90" rx="76" ry="18" fill="url(#g-dark)"/>
    <g stroke="rgba(0,0,0,.12)" stroke-width="1.6">
      <path d="M 248,36 L 244,52"/><path d="M 272,30 L 270,46"/>
      <path d="M 300,28 L 300,45"/><path d="M 328,30 L 330,46"/>
      <path d="M 352,36 L 356,52"/>
      <path d="M 258,82 L 254,68"/><path d="M 300,90 L 300,75"/>
      <path d="M 342,82 L 346,68"/>
    </g>
  </g>

  <!-- ===== contour ===== -->
  <path d="{BODY}" fill="none" stroke="rgba(0,0,0,.22)" stroke-width="1.6"/>
  <path d="{COLLAR_OUT}" fill="none" stroke="rgba(0,0,0,.20)" stroke-width="1.6"/>
  <path d="{COLLAR_IN}"  fill="none" stroke="rgba(0,0,0,.16)" stroke-width="1.4"/>
{tail}"""
    for i in IDS:
        out = out.replace('id="%s"' % i, 'id="%s%s"' % (pfx, i))
        out = out.replace('url(#%s)' % i, 'url(#%s%s)' % (pfx, i))
    return out


STRIPES = """<pattern id="stripes" patternUnits="userSpaceOnUse" x="0" y="26" width="600" height="64">
      <rect width="600" height="64" fill="#f7f5f2"/>
      <path d="M 0,6 C 150,18 450,18 600,6 L 600,38 C 450,50 150,50 0,38 Z" fill="#cf2b2b"/>
    </pattern>"""

THIN = """<pattern id="stripes" patternUnits="userSpaceOnUse" x="0" y="18" width="600" height="34">
      <rect width="600" height="34" fill="#ffffff"/>
      <path d="M 0,4 C 150,14 450,14 600,4 L 600,16 C 450,26 150,26 0,16 Z" fill="#1f3c88"/>
    </pattern>"""

variants = {
    "tee-white.svg":   svg("#ffffff", pfx="w-"),
    "tee-striped.svg": svg("url(#stripes)", trim="#cf2b2b", extra_defs=STRIPES, pfx="s-"),
    "tee-red.svg":     svg("#cf2b2b", pfx="r-"),
    "tee-navy-stripe.svg": svg("url(#stripes)", trim="#1f3c88", extra_defs=THIN, pfx="n-"),
}
os.makedirs(OUT, exist_ok=True)
for name, data in variants.items():
    with open(os.path.join(OUT, name), "w") as f:
        f.write(data)
    print("wrote", os.path.join(OUT, name), len(data), "bytes")

# ---- showcase page -----------------------------------------------------
cards = ""
for name, label in [("tee-white.svg", "White (base + shading)"),
                    ("tee-striped.svg", "Red / white stripes"),
                    ("tee-red.svg", "Solid red"),
                    ("tee-navy-stripe.svg", "Thin navy stripes")]:
    cards += f'    <figure><img src="{name}" alt="{label}"><figcaption>{label}</figcaption></figure>\n'

html = f"""<!doctype html>
<meta charset="utf-8">
<title>SVG t-shirt mockup</title>
<style>
  body {{ margin:0; padding:40px; background:#f2f2f0; font:14px/1.5 system-ui,sans-serif; color:#333 }}
  h1 {{ font-size:18px; font-weight:600; margin:0 0 24px }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:24px; max-width:1200px }}
  figure {{ margin:0; background:#fff; border-radius:12px; padding:16px; box-shadow:0 1px 3px rgba(0,0,0,.1) }}
  img {{ width:100%; height:auto; display:block }}
  figcaption {{ text-align:center; margin-top:10px; color:#666; font-size:13px }}
</style>
<h1>SVG t-shirt &mdash; one silhouette path, swappable fabric fill, shared shading overlay</h1>
<div class="grid">
{cards}</div>
"""
with open(os.path.join(OUT, "index.html"), "w") as f:
    f.write(html)
print("wrote", os.path.join(OUT, "index.html"))
