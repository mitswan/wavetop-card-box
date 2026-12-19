# Design notes

This is the V5 geometry, published as Parametric Wavetop Card Box. It was built as a standalone CadQuery model. The reference Fusion archive and artwork are not included.

## Resizing and exporting

In [`sigmoid_case.py`](sigmoid_case.py), `card_height`, `card_width` and `stack_depth` are the **measured** dimensions in millimetres, including sleeves if used, without adding tolerance. Set `card_clearance_per_face` separately. Each cavity dimension is the measured dimension plus twice that allowance.

The closure settings are separate: `side_gap` controls sleeve clearance across the mating faces, `head_gap` controls vertical sleeve clearance, and `seam_gap` is the vertical separation between the two S profiles. `blend_at` sets where the sleeve meets the outer curve. If you resize the box or change magnet dimensions, regenerate and check both assembly fit and pocket wall thickness.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python sigmoid_case.py
python -m unittest -v
```

The export command writes `universal-half.stl`, `magnet-fit-gauge.stl` and `assembled.step` to `exports/`. The STEP is an assembled reference. The tests check the published default dimensions, so keep the defaults intact when making one-off variants. For example, this exports a different card size without changing the default model or exports:

```sh
python -c 'from pathlib import Path; from sigmoid_case import Spec, export; export(Path("exports-custom"), Spec(card_height=96, card_width=69, stack_depth=40, card_clearance_per_face=1.0))'
```

## Optional spine label

The long, flat side of each printed half can take a single line of debossed text. The default is blank. To export a labeled copy into a separate folder:

```sh
python sigmoid_case.py --spine-text TEXT --out exports-labeled
```

The default depth is **0.60 mm**. Adjust `spine_text_size`, `spine_text_depth` or `spine_font` in `Spec` if needed. The font comes from the local system, so the exact outlines can vary. The script rejects text that extends outside the flat area reserved for it. Print two labeled halves for the label on both spines, or one labeled half and one blank half for just one labeled spine.

## Default geometry

| Feature | Dimension |
|---|---:|
| Measured stack (height × width × depth) | 88 × 63 × 34 mm |
| Clearance per card face | 1.00 mm |
| Card cavity (height × width × depth) | 90 × 65 × 36 mm |
| Outside (height × width × depth) | 94.8 × 79 × 42.6 mm |
| Sleeve return along each broad face | 31.4 mm |
| Sleeve rise above the low ledge | 14.2 mm |
| Sleeve side / vertical clearance | 0.40 / 0.44 mm |
| Vertical seam gap | 0.42 mm |
| Closest separation in the assembled CAD model | 0.26 mm |
| Magnets (four total) | Ø10 × 2 mm |
| Blind magnet pockets | Ø10.25 × 2.15 mm |

Both halves are instances of the same solid, rotated end-for-end. The seam is point-symmetric in front profile, and the inner sleeve roof meets it tangentially. At the low end the sleeve projects inward into a matching recess on the other half. The vertical magnet faces oppose across the sleeve interface.

## Verification

The automated tests cover independent card and joint clearances, pocket alignment, the sleeve transition, interference at sampled opening positions, and the optional spine cut. They also check the STL meshes for watertightness and the exported STEP for two valid, identical-volume solids. Physical print fit and holding force still need testing.
