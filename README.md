# Parametric Wavetop Card Box

A magnetic card case with a wave-shaped seam. The lid and base are the same part: print two copies and flip one end-for-end. Inside, a sleeve wraps around the cards and slides into the other half to keep the box from shifting sideways.

![Wavetop Card Box closed, rendered in purple and teal](pictures/01-cover.jpg)

[Open with cards](pictures/02-open-with-cards.jpg) · [Wraparound sleeve and magnet pockets](pictures/03-wraparound-sleeve.jpg)

## Will my cards fit?

The included STL is sized for an **88 × 63 × 34 mm stack**. The cavity is **90 × 65 × 36 mm**, which leaves 1 mm on each face. If you use sleeves, measure the whole sleeved stack. For a different size, use the [editable CadQuery model](sigmoid_case.py) and follow the [resizing instructions](DESIGN_NOTES.md#resizing-and-exporting).

The included STL and renders have a blank spine. If you want a recessed label, the [optional spine label](DESIGN_NOTES.md#optional-spine-label) is built into the model.

## What to print

- **Two copies** of [`universal-half.stl`](exports/universal-half.stl), with the closed ends on the build plate.
- **One** [`magnet-fit-gauge.stl`](exports/magnet-fit-gauge.stl). Print this first to check that your magnets sit just below the pocket opening.
- You’ll also need **four Ø10 × 2 mm disc magnets** and an adhesive suitable for your filament and magnets.

Check your slicer preview at the roof of the horizontal magnet pockets. Keep fuzzy skin off the sleeve, recesses, pockets and card cavity. The images are CAD renders; physical print fit hasn’t been tested yet.

## Assembly

Flip one half so its low end meets the high end of the other. Install magnets with opposite poles facing out at the two ends of each half, and use the same pattern on both halves. Check that both pairs attract before gluing. Let the adhesive cure before closing the box, then pull straight apart to open it. Keep loose magnets away from children and pets.

Design inspiration: Sky Lam’s [Parametric Magnetic Playing Card Case](https://makerworld.com/en/models/3145956-parametric-magnetic-playing-card-case).
