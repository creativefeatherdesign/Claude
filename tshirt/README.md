# T-shirt mockup — recolourable SVG

`index.html` is the live mockup: pick a colour, switch stripes on, change stripe
colours, fade the shading overlay. Open it in a browser.

## How the recolouring works

`source-tee.svg` is the original Illustrator line art. It paints the whole shirt
as **one black silhouette**, then covers the inside with white and grey shapes —
so the "outlines" are just the black backdrop showing through the gaps.

`gen_mockup.py` rewrites that into something tintable. It reads the original
`<style>` block and sorts every class by luminance:

| original | becomes |
|---|---|
| near-white (`#fdfdfd`) | `fill: var(--fabric)` — the swappable paint |
| grey (`#c8c8c8`, `silver`, `#a4a5a5`) | fabric copy underneath + `#000` at `1 − luminance` |
| near-black (`#050606` … `#575757`) | `fill: var(--ink)` — line work |

The grey step matters: those fold shapes sit **directly on the black
silhouette**, not on white. Tinting them alone turns them black, so each one is
paired in place with an opaque fabric copy underneath — same z-order, same
coverage as the original, but now it follows the fabric colour.

Because the shading is pure black at alpha, it darkens any colour without
shifting its hue (black-at-alpha is arithmetically identical to a multiply
blend), so no `mix-blend-mode` is needed and it renders the same in browsers,
Illustrator, Inkscape and a WordPress/Elementor SVG upload.

On top sits a `#shading` group — side falloff, chest light, sleeve volume,
armpit and collar shadows, drape folds, hem falloff — clipped to the union of
the fabric paths so highlights never wash out the black line work.

## Using it

```html
<svg style="--fabric:#1f3c88; --ink:#0b0b0b; --shading:1"> … </svg>
```

- solid colour → `--fabric: #1f3c88`
- stripes → `--fabric: url(#ui-wide)` (edit the `<pattern>` in `<defs>`:
  `height` is the stripe pitch, the `<path>` is the band, drawn with a slight
  sag so it doesn't look ruler-straight)
- `--shading: 0` turns the overlay off, `1.4` doubles down
- `--ink` lightens the outlines for dark fabrics

Ids are prefixed per file (`v0-`, `v1-` …) so several of these can be inlined on
one page without colliding.

## Files

| | |
|---|---|
| `index.html` | live mockup + gallery |
| `v-white / v-stripe-red / v-stripe-navy / v-red / v-sage / v-charcoal .svg` | ready-made versions |
| `source-tee.svg` | the original artwork, untouched |
| `gen_mockup.py` | rebuilds every version — `python3 gen_mockup.py` |
| `hand-drawn/` | earlier from-scratch tee (bezier silhouette, same shading idea) |
