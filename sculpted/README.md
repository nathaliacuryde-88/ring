# Sculpted "liquid metal" designs

![Six designs](images/overview.jpg)

Six rings in the style of a chunky polished-chrome statement ring: scooped facets, soft creases and an uneven, flowing outline.

| Design | Idea |
| --- | --- |
| `fold` | Three leaning scoops, two creases, a point toward the hand |
| `swell` | One S-shaped crest with a hollow on each side |
| `tide` | Diagonal waves, with edges that roll along with them |
| `melt` | Pooled metal running into three uneven drips |
| `press` | A smooth pebble with one off-centre thumb-press |
| `shell` | Flutes fanning out from the hand side |

## Swell, developed

![Swell and Swell Slim](images/swell_sheet.jpg)

Print files for US 5-10 (Slim also in half sizes) are in [`swell/`](swell/); `build_swell.sh` rebuilds them.

| Version | Tag | Face at US 7 | Height above finger |
| --- | --- | --- | --- |
| `swell_us*` | 12 mm round | 21.8 x 18.7 mm | 5.1 mm |
| `swell-slim_us*` | 10 mm round | 21.8 x 16.4 mm | 4.3 mm |

Slim is lighter on the hand, but a smaller tag reads from less far away. Both assume a 0.6 mm thick tag.

| US | 5 | 6 | 7 | 8 | 9 | 10 |
| --- | --- | --- | --- | --- | --- | --- |
| Inside width (mm) | 15.7 | 16.5 | 17.3 | 18.1 | 18.9 | 19.8 |

`swell-slim_20.0mm_*` is an exact 20.0 mm version (about US 10.3), face 24.5 x 16.4 mm. `fit_bands_18-20.5mm.stl` holds six plain bands for checking size first; the notches count up from 18.0 mm in 0.5 mm steps (`fit_bands.py` rebuilds it).

Order of work:

1. Measure the inside width of a ring that already fits. Bore = that size + 0.2 mm.
2. Print the body, its matching plug and `finish_test_chip.stl` (0.9 mm, as thick as the plastic over the tag).
3. Apply the chrome finish to the chip, then read the tag through it. If it fails, change the finish.
4. Finish the ring, leaving the pocket and plug bare. Write the link and drop the tag in.
5. Hold the plug in with a little tape, wear the ring and test it with your phone.
6. Glue the plug, then sand the inside smooth.

## How the tag fits

![Cutaway](images/swell_inside.png)

The tag (orange) goes in from the **finger side**, so there is no seam on top. A curved plug (blue) closes the pocket flush with the inside of the ring. The plug is glued, not a snap fit. Two small ribs keep it lined up, so it only goes in the right way round.

The STLs in `stl/` are for **US 7 (17.3 mm inside, plus 0.2 mm fit allowance) and a 12 x 0.6 mm round tag**. For your own size and tag:

```bash
python3 sculpted_rings.py swell --inner 17.8 --tag-d 12 --tag-t 0.6
```

The script raises the top until there is about 0.9 mm of plastic over the tag, and prints `CHECK` if a wall is too thin.

## Printing and finish

* **Resin (SLA)** suits these curves best. On a filament printer, print palm side down with supports, then fill and sand.
* **Do not have it metal-plated or cast in metal.** A continuous metal skin blocks NFC.
* Chrome paints and chrome powders vary, and some contain metal flake. Coat a flat test piece first and read the tag through it.
* Leave the pocket and plug unpainted.
* Test the tag on your finger before gluing the plug.

`render.py` and `sheet.py` recreate the images.
