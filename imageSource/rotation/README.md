# Rotation textures

The three source PNGs here are byte-for-byte copies of CaDoodle-Application's
`src/main/resources/com/commonwealthrobotics/{rotate,rotateSelected,fullCircle}.png`.
Keep these originals unchanged; the application default remains black/orange.
`palettes.json` records each theme's idle, selected, circle, actual `#view3d`
background stop colors, and palette rationale. Light themes retain black idle
handles; all three dark themes use pure white. Selected colors use the theme's
active/hover/pressed accent rather than low-contrast pastel button backgrounds.

From the repository root, with Pillow installed:

```sh
python imageSource/export-rotation.py
python imageSource/export-rotation.py --preview path/to/rotation-theme-preview.png
python -m unittest discover -s tests
```

Outputs are `rotation/<theme-directory>/{rotate,rotateSelected,fullCircle}.png`.
The generator never resizes exports or changes any alpha byte (including
antialiased edges); transparent RGB values are retained too. The selected
handle's orange edge variations are normalized to the accent. The circle's
crimson segment outlines retain their relative linear-light luminance against
the orange fill, tinted into the chosen circle color. White details are retained
if present; the current sources have no visible white labels or ticks.

## Contrast scope

Printed ratios measure solid fill against CSS `#view3d` backgrounds. The circle
is composited in sRGB at its runtime opacity of 0.5 before relative luminance is
calculated. Tests cover both gradient stops and 99 intermediate colors, with a
minimum 3:1 solid-fill contrast for all three assets. Pale light-theme circles
needed very dark accent shades to meet this minimum after compositing.
The preview shows each background stop separately, idle/selected at full opacity
and circle at half opacity. It is an asset preview, not a JavaFX rendering.

This does not establish contrast against arbitrary model colors, workplanes,
grid lines, selection overlays, or different runtime background settings.
Antialiased edge pixels and the circle's thin shaded outlines have less contrast
than the solid fill; the 3:1 floor is not a claim about every pixel or text
accessibility. JavaFX lighting, filtering, scaling and blending may differ from
this flat preview. Inspect in-app as well.
