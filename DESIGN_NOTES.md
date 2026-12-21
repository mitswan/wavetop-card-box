# Design notes

Wavetop and Angletop share one standalone CadQuery model. It generates the printable geometry from its own parameters and does not load a reference CAD file or mesh. The reference Fusion archive and third-party artwork are not included.

## Split profiles

Wavetop (`--split wave`, the default) keeps the original Bézier seam and sleeve. Angletop (`--split angle`) keeps the same outer end heights but uses a centred, straight 45° ramp with a flat on each end. The inner wraparound sleeve follows the same straight ramp and transitions to its own raised flat landing; the flipped receiver retains the same clearances. The flat landing preserves the existing magnet and detent locations. Each split seats with an identical flipped half of the same size and closure; cross-profile pairs are not supported.

```sh
python sigmoid_case.py --split angle                          # all 15 Angletop STLs
python sigmoid_case.py --split angle --deck-size tcg-60-card --closure snap-fit
```

Angletop writes to `stls-angletop/` and uses filenames such as `angletop-tcg-60-card-universal-half-snap-fit.stl`. Wavetop output paths and names are unchanged. Tall or narrow custom Angletop proportions that cannot fit the 45° ramp and two flat lands are rejected.

## Resizing and exporting

Measure the **actual** card height, card width, and total stack depth in millimetres, including any sleeves. Add whatever room you want before entering `cavity_height`, `cavity_width`, and `cavity_depth` in [`sigmoid_case.py`](sigmoid_case.py). These are **finished internal dimensions**, with no automatic allowance. For example, for an **88 × 63 × 32 mm** deck and **0.5 mm per face**, enter **89 × 64 × 33 mm**. The original magnetic and snap-fit defaults are in `Spec`; the ledge-magnet dimensions default to the values in `ledge_spec()` and can be set the same way.

The closure settings are separate: `side_gap` controls sleeve clearance across the mating faces, `head_gap` controls vertical sleeve clearance, and `seam_gap` is the vertical separation between the two S profiles. `blend_at` sets where the sleeve meets the outer curve. If you resize the box or change magnet dimensions, regenerate and check both assembly fit and pocket wall thickness.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python sigmoid_case.py
python -m unittest -v
```

The default command writes the three closure STLs into each public preset folder under `stls/`. `DECK_PRESETS` defines the finished cavities for standard Magic-sized cards in sleeves. Filenames include the preset and closure so the files can be shared in a flat list. For example, `--deck-size tcg-60-card --closure snap-fit` writes `stls/tcg-60-card/tcg-60-card-universal-half-snap-fit.stl`. See [Printables listing guide](PRINTABLES.md) for the two separate upload sets.

The `tcg-80-card` preset is the sideboard-size option; the XL cavity uses the published [Gamegenic Squire 100+ XL](https://www.gamegenic.com/product/squire-100-xl-convertible/) dimensions as a reference, not as a guarantee of sleeve fit. The original compact dimensions remain in the base specs for personal exports and gallery renders. The Python `export()` helper can still generate fit gauges and an assembled STEP into a separate folder. The legacy cantilever `snap` geometry is retained in source but isn't a printable release variant: `--closure snap-fit` selects the two-sided pill detents. This example exports a different card size and a vertical magnet gauge into a separate folder:

```sh
python -c 'from pathlib import Path; from sigmoid_case import Spec, export; export(Path("exports-custom"), Spec(cavity_height=98, cavity_width=71, cavity_depth=42))'
```

## Optional spine label

The long, flat side of each printed half can take a single line of debossed text. The public STLs are blank. A named export goes to the Git-ignored `stls-personal/` folder by default, with the label appended before `.stl`. Without `--closure`, it exports all three versions. Without `--deck-size`, a named export keeps the original compact cavity; adding a preset writes the labelled files into its own subfolder.

```sh
python sigmoid_case.py --spine-text TEXT
# Example: stls-personal/universal-half-vertical-magnet-TEXT.stl
```

The default depth is **0.60 mm**. Every label uses the same bold DejaVu Sans font size and is centred by its visible glyph bounds on both axes. Shorter labels are naturally narrower, not shrunk to a separate target width. Adjust `spine_text_size`, `spine_text_depth` or `spine_font` in `Spec` if needed. Install DejaVu Sans for matching outlines. The script rejects labels that extend outside the flat area or leave less than 1 mm of backing. Print two labeled halves for the label on both spines, or one labeled half and one blank half of the same closure for just one labeled spine.

## Vertical magnet closure

The vertical-magnet model uses the original `Spec` geometry, with the disc faces upright across the sleeve interface.

| Feature | Dimension |
|---|---:|
| Measured stack (height × width × depth) | 88 × 63 × 32 mm |
| Clearance per card face | 1.00 mm |
| Card cavity (height × width × depth) | 90 × 65 × 34 mm |
| Outside (height × width × depth) | 94.8 × 79 × 40.6 mm |
| Sleeve return along each broad face | 31.4 mm |
| Sleeve rise above the low ledge | 14.2 mm |
| Sleeve side / vertical clearance | 0.40 / 0.44 mm |
| Vertical seam gap | 0.42 mm |
| Closest separation in the assembled CAD model | 0.26 mm |
| Magnets (four total) | Ø10 × 2 mm |
| Blind magnet pockets | Ø10.25 × 2.15 mm |

Both halves are instances of the same solid, rotated end-for-end. The seam is point-symmetric in front profile, and the inner sleeve roof meets it tangentially. At the low end the sleeve projects inward into a matching recess on the other half. The vertical magnet faces oppose across the sleeve interface.

## Horizontal magnet closure

The ledges hold four **Ø6 × 2.7 mm** discs in two opposing pairs, with their flat faces perpendicular to the direction of opening. The wider end walls put the pockets outside the **89 × 64 × 33 mm** cavity. To generate the optional `ledge-fit-gauge.stl` outside the print folder, run `python -c 'from pathlib import Path; from sigmoid_case import export, ledge_spec; export(Path("horizontal-reference"), ledge_spec())'`.

The pocket is Ø6.12 × 2.75 mm with three shallow grip ribs and a 0.45 mm, 45° lead-in. The ribs give a nominal Ø5.92 mm inscribed grip without making the whole bore undersized. Test `ledge-fit-gauge.stl` before printing the case. Do not force a tight fit. For a pull check, print two gauges, seat opposing magnets and insert about 0.4 mm of non-magnetic shim between the plastic faces to approximate the case seam. The nominal seated magnet face gap is **0.52 mm** before any change from adhesive or print tolerances. Insertion fit was checked on a compact print; this does not verify pull force, retention or fit across printers. Check both polarity and pull before relying on the closure.

## Snap-fit closure

Run `python sigmoid_case.py --closure snap-fit` to export the magnet-free variant. Both compact variants keep the **89 × 64 × 33 mm** cavity and **1.45 mm continuous sleeve end face**. The outer S-curve profile is unchanged; the inner mating curve eases more gradually into the end face. The snap-fit shell has **3.8 mm end walls** instead of magnet shelves. The magnetic shell has **10.9 mm end walls** and a continuous rear shelf with no extra recesses beside the magnet pocket. The ledge-magnet version has no nub or socket.

Each side rail on the snap-fit version carries a **7.5 mm pill-shaped nub** aligned along the rail, with a matching socket on the receiving end. `rail_grip` sets **0.28 mm nominal interference per side** on the way in; both nubs seat in their sockets when closed. Print two identical halves, closed end down. The CAD checks verify local engagement and clearance once seated. Retest the revised fit on your printer; click and grip depend on printer tolerance and material.

## Verification

The automated tests cover direct cavity dimensions, independent joint clearances, pocket alignment, the sleeve transition, interference at sampled opening positions, and the optional spine cut. They also check the STL meshes for watertightness and the exported STEP for two valid, identical-volume solids. Full public-preset print fit and holding force still need physical testing.
