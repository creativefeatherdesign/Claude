# T-shirt mockup — recolourable SVG

`index.html` is the live mockup: colour, stripes, trim, shading. The `tee-*.svg`
files are ready to drop into anything.

## Three paintable regions

| region | what it covers |
|---|---|
| `--fabric` | body and sleeves — a solid colour **or** a stripe pattern |
| `--trim` | collar, V-neck ring and both sleeve cuffs — **always solid**, so stripes never run across them |
| `--hem` | bottom band — follows `--fabric` by default, set it to `var(--trim)` for a ringer look |

Plus `--ink` for the outlines and `--shading` (0–1.4) to fade the overlay.

## Two flavours of file

**`tee-*.svg` — ready to use elsewhere.** Every fill is a plain presentation
attribute. No CSS, no custom properties, no blend modes. Illustrator, Inkscape,
Figma, a WordPress/Elementor SVG upload and any print RIP all read them the
same. To recolour one, search-and-replace the hex.

**`tee-template.svg` — for the web.** Same drawing, but fills are custom
properties, so one file covers every colourway:

```html
<img src="tee-template.svg">            <!-- white -->

<svg style="--fabric:url(#ui-wide); --trim:#cf2b2b; --hem:var(--trim)"> … </svg>
```

Stripe patterns `#ui-wide` and `#ui-thin` are in its `<defs>`; `height` is the
stripe pitch and the band is a path with a slight sag so it doesn't read as
ruler-straight.

## How the recolouring works

`source-tee.svg` paints the whole shirt as **one black silhouette**, then covers
the inside with white and grey shapes — the "outlines" are just the black
backdrop showing through the gaps.

`gen_mockup.py` sorts every class in the original `<style>` by luminance:
near-white becomes fabric, near-black becomes line work, grey becomes shading.

The grey step is the one that matters: those fold shapes sit **directly on the
black silhouette**, not on white, so tinting them alone turns them black. Each
is paired in place with an opaque copy of whichever region it belongs to —
same z-order, same coverage as the original, but now it follows the colour.

Shading is pure black at alpha, which is arithmetically identical to a multiply
blend: it darkens any colour without shifting its hue, so nothing needs
`mix-blend-mode`. On top sits a `#shading` group (side falloff, chest light,
sleeve volume, armpit and collar shadows, drape folds, hem falloff) clipped to
the union of the painted paths, so highlights never wash out the line work.

Collar and cuffs are path indices 6, 8, 12, 20–23 in source order; the hem band
is 4, 24, 25. They were identified by rendering them in flat colour.

## Files

| | |
|---|---|
| `index.html` | live mockup + gallery |
| `tee-white / red / navy / sage / mustard / charcoal .svg` | solids |
| `tee-stripe-red / stripe-navy / stripe-black .svg` | stripes, solid collar and cuffs |
| `tee-ringer-red.svg` | stripes with the bottom band solid too |
| `tee-template.svg` | CSS-variable version for the web |
| `source-tee.svg` | the original artwork, untouched |
| `gen_mockup.py` | rebuilds everything — `python3 gen_mockup.py` |
| `hand-drawn/` | earlier from-scratch tee (bezier silhouette, same shading idea) |
