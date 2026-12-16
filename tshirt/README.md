# SVG t-shirt mockup

A hand-drawn (not traced/vectorized) front-view tee. Everything is built from
**two bezier paths** plus a reusable shading layer, so the fabric is one swappable fill.

## Structure of each file

1. `<path>` neck interior (grey gradient, seen through the collar hole)
2. `<path>` **body silhouette** — `fill="#fff"` or `fill="url(#stripes)"` ← the only thing you change
3. **shading group**, clipped to the body: black/white alpha gradients only
   (edge falloff, chest light, sleeve volume, armpit + collar shadows, drape folds, hem falloff).
   Because the shadows are pure black with alpha, they darken *any* base colour without
   shifting its hue — no blend modes needed, so it renders the same in browsers, Inkscape,
   Illustrator, and WordPress/Elementor SVG upload.
4. seam/stitch lines
5. collar ring (`fill-rule="evenodd"`) + its own shading and rib ticks
6. thin contour stroke

## Recolouring

Solid colour — change one attribute on the body path:

```bash
sed 's|fill="#ffffff"|fill="#1f3c88"|' tee-white.svg > tee-blue.svg
```

Stripes — edit the pattern tile in `<defs>` (`height` = stripe pitch, the `<path>` is the
coloured band, drawn with a slight sag so stripes don't look perfectly ruler-straight):

```xml
<pattern id="s-stripes" patternUnits="userSpaceOnUse" x="0" y="26" width="600" height="64">
  <rect width="600" height="64" fill="#f7f5f2"/>
  <path d="M 0,6 C 150,18 450,18 600,6 L 600,38 C 450,50 150,50 0,38 Z" fill="#cf2b2b"/>
</pattern>
```

Ids are prefixed per file (`w-`, `s-`, `r-`, `n-`) so several of these can be inlined
in the same HTML page without clashing.

## Files

| file | |
|---|---|
| `tee-white.svg` | white + shading |
| `tee-striped.svg` | red / white stripes |
| `tee-red.svg` | solid red |
| `tee-navy-stripe.svg` | thin navy stripes |
| `index.html` | all four side by side |
| `gen_tee.py` | generator — edit paths/shading once, `python3 gen_tee.py` rebuilds every variant |
