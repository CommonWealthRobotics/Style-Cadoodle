# Ungroup icons

Run `python3 imageSource/export-ungroup.py` from the theme repository to render the editable SVGs with Inkscape. SVG paths under `imageSource/ungroup/` mirror the output PNG paths. Export dimensions are defined in each SVG: 695 × 698 for the rectangle/ellipse icons and 64 × 64 for Clinical's two-square icons. Backgrounds are transparent.

The first shape uses the existing CaDoodle blue, `#263d8c`. The second shape uses the theme's light surface color in light themes and light foreground color in dark themes. Outlines are black in light themes and white in dark themes.

| Theme | Second shape | Outline | PNG |
| --- | --- | --- | --- |
| Default light | `#f4ede0` (logo beige) | `#000000` | `light/ungroup.png` |
| Bens-PinkerCAD | `#fdf0f4` (cream pink) | `#000000` | `light/ungroup-pinker.png` |
| Courtnah | `#e8f7d4` (green mist) | `#000000` | `light/ungroup-courtnah.png` |
| Kala | `#edfafa` (teal mist) | `#000000` | `light/ungroup-kala.png` |
| Lavender | `#f5f0fc` (lavender mist) | `#000000` | `light/ungroup-lavender.png` |
| Milk-Chocolate | `#f4ede0` (logo beige) | `#000000` | `Milk-chocolate/ungroup.png` |
| Dark-Blue | `#cdd6f4` (light foreground) | `#ffffff` | `dark/ungroup.png` |
| High-Contrast (dark) | `#ffffff` (white foreground) | `#ffffff` | `dark/ungroup-high-contrast.png` |
| Clinical Light | `#f3f5f6` (light surface) | `#000000` | `clinical/ungroup.png` |
| Clinical Dark | `#e6eaec` (light foreground) | `#ffffff` | `clinical/ungroup-dark.png` |

The application repository's `imageSource/ungroup.svg` and `src/main/resources/com/commonwealthrobotics/light/ungroup.png` contain the default light variant. To export that source, run this in the application repository:

```sh
inkscape imageSource/ungroup.svg --export-type=png --export-filename=src/main/resources/com/commonwealthrobotics/light/ungroup.png
```
