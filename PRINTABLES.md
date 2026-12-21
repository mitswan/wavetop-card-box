# Printables listings

Upload Wavetop and Angletop as separate models. They share the [CadQuery source](sigmoid_case.py), but their halves are not intended to mate across designs. Upload the 15 individual STLs from the matching folder. The gallery images are CAD renders, not photographs of prints.

## Parametric Wavetop Card Box

**Description:** A deck box with a curved split and a wraparound sleeve that guides the halves together. Choose a snap-fit closure or one of two magnet orientations. Five cavity sizes cover a range of sleeved TCG decks.

- **Files:** [Wavetop STLs](stls/), filenames beginning with `tcg-`.
- **Images, in order:** [Title](pictures/01-title.jpg), [closure comparison](pictures/02-variants.jpg), [closed case](pictures/03-closed.jpg), [loaded case](pictures/04-open-with-cards.jpg), [sleeve detail](pictures/05-wraparound-sleeve.jpg).
- **Print evidence:** Horizontal magnet insertion was checked on a compact Wavetop print. This does not verify holding force or fit for all sizes and printers.
- **Inspiration:** Sky Lam’s [Parametric Magnetic Playing Card Case](https://makerworld.com/en/models/3145956-parametric-magnetic-playing-card-case). These STLs are generated from the standalone CadQuery model; the reference CAD and meshes are not included.

## Parametric Angletop Card Box

**Description:** A deck box with flat ends joined by a straight 45° split. Its inner sleeve follows the same angle and guides the halves together. Choose snap fit or one of two magnet orientations, with five cavity sizes for sleeved TCG decks.

- **Files:** [Angletop STLs](stls-angletop/), filenames beginning with `angletop-tcg-`.
- **Image:** [Angletop title](pictures/angletop/01-title.jpg). Do not use the Wavetop comparison on this listing.
- **Print evidence:** Angletop has been checked in CAD and as exported meshes; it has not been physically print-tested.

## Instructions for both listings

Measure the sleeved deck and any sideboard or tokens before choosing a preset. These are finished internal dimensions, not guaranteed card counts:

| Preset | Height × width × stack depth |
|---|---|
| TCG 40 cards | 94 × 69 × 28 mm |
| TCG 60 cards | 94 × 69 × 40 mm |
| TCG 80 cards | 94 × 69 × 54 mm |
| TCG 100 cards | 94 × 69 × 66 mm |
| TCG 100 cards XL | 95 × 69 × 78 mm |

Print **two copies of the same STL** with the closed end on the bed, then flip one half end-for-end. The snap-fit version needs no hardware. The vertical-magnet version needs four Ø10 × 2 mm discs on edge; the horizontal-magnet version needs four Ø6 × 2.7 mm discs laid flat. Keep fuzzy skin off the sleeve, catches, cavity and pockets. Check the vertical pocket roofs in your slicer. For magnetic versions, check insertion and polarity before securing the magnets: opposite poles face out at the two ends of each half. Keep loose magnets away from children and pets.

The downloadable STLs have blank spines. For custom dimensions or optional debossed text, use the [CadQuery source and export instructions](DESIGN_NOTES.md#resizing-and-exporting). Customisation runs locally; the STL downloads do not expose a web customiser.
