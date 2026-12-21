# Parametric Wavetop & Angletop Card Boxes

Two card cases from one parametric CadQuery model. **Wavetop** has a curved seam; **Angletop** uses straight flats joined by a 45° diagonal, with a matching angular wraparound sleeve. Both have the same five deck-size presets and three closure options. Print two copies of the **same half**, closed ends down, then flip one end-for-end. Do not mix split profiles, sizes or closures.

## Choose a split

| **Wavetop — curved split** | **Angletop — angular split** |
|---|---|
| [![Wavetop cover render](pictures/01-title.jpg)](pictures/01-title.jpg) | [![Angletop cover render](pictures/angletop/01-title.jpg)](pictures/angletop/01-title.jpg) |
| [Wavetop STLs](stls/) · [Variants](pictures/02-variants.jpg) · [Closed](pictures/03-closed.jpg) · [Open with cards](pictures/04-open-with-cards.jpg) · [Sleeve detail](pictures/05-wraparound-sleeve.jpg) | [Angletop STLs](stls-angletop/) · [Cover](pictures/angletop/01-title.jpg) |

See the [Printables listing guide](PRINTABLES.md) for each model’s upload files, image order and description.

## Pick a deck size

| Preset | Finished cavity (H × W × stack depth) | Intended use | STL folders |
|---|---|---|---|
| TCG 40 cards | 94 × 69 × 28 mm | Compact draft or Limited deck | [Wave](stls/tcg-40-card/) · [Angle](stls-angletop/tcg-40-card/) |
| TCG 60 cards | 94 × 69 × 40 mm | Single-sleeved Lorcana or Magic constructed deck | [Wave](stls/tcg-60-card/) · [Angle](stls-angletop/tcg-60-card/) |
| TCG 80 cards | 94 × 69 × 54 mm | A 60-card deck with sideboard or tokens, or a larger single-sleeved stack | [Wave](stls/tcg-80-card/) · [Angle](stls-angletop/tcg-80-card/) |
| TCG 100 cards | 94 × 69 × 66 mm | Single-sleeved Magic Commander deck | [Wave](stls/tcg-100-card/) · [Angle](stls-angletop/tcg-100-card/) |
| TCG 100 cards XL | 95 × 69 × 78 mm | Double-sleeved Commander or extra room for tokens | [Wave](stls/tcg-100-card-xl/) · [Angle](stls-angletop/tcg-100-card-xl/) |

## Choose a closure

The `tcg-` presets are sized for standard Magic-sized cards in sleeves. Each filename includes the preset and closure, so you can identify the part without its folder. Angletop files use the same naming convention with an additional `angletop-` prefix. Print two copies from the **same split, size and closure**.

| Example filename (TCG 60 cards) | Hardware per case |
|---|---|
| `tcg-60-card-universal-half-snap-fit.stl` | None. A pill-shaped nub on each side clicks into a matching recess. |
| `tcg-60-card-universal-half-vertical-magnet.stl` | Four Ø10 × 2 mm discs, mounted on edge with vertical faces. |
| `tcg-60-card-universal-half-horizontal-magnet.stl` | Four Ø6 × 2.7 mm discs, laid flat in the end ledges. |

Print each half with its flat, closed end on the bed. Keep fuzzy skin off the sleeve, recesses, pockets and card cavity. Check the slicer preview at the roof of the vertical-magnet pockets. The gallery shows CAD renders, not print photos or the proportions of every preset. Horizontal magnet insertion was checked on a compact Wavetop print; Angletop and the full public preset set have not been physically validated.

## Will my cards fit?

Measure the **actual sleeved card height and width and the total stack depth** with any sideboard or tokens. Sleeve thickness and trapped air vary, so use the dimensions above rather than relying on card count alone. Pick a cavity with room to spare, or add the clearance you want before setting the finished `cavity_height`, `cavity_width`, and `cavity_depth` in the [CadQuery model](sigmoid_case.py). The model uses those dimensions directly, with no automatic allowance. See the [resizing instructions](DESIGN_NOTES.md#resizing-and-exporting).

The included STLs have a blank spine. The editable model supports an [optional debossed label](DESIGN_NOTES.md#optional-spine-label).

## Magnetic assembly

Flip one half so its low end meets the high end of the other. Install magnets with opposite poles facing out at the two ends of each half and use the same pattern on both halves. Check that both pairs attract before fixing the magnets in place. Test the pocket fit first; don't force a tight disc. If using adhesive, let it cure before closing the box. Pull straight apart to open it. Keep loose magnets away from children and pets.

Design inspiration: Sky Lam’s [Parametric Magnetic Playing Card Case](https://makerworld.com/en/models/3145956-parametric-magnetic-playing-card-case).
