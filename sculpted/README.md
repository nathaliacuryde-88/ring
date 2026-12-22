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

## How the tag fits

![Cutaway](images/fold_inside.png)

The tag (orange) goes in from the **finger side**, so there is no seam on top. A curved plug (blue) closes the pocket flush with the inside of the ring. The plug is glued, not a snap fit. Turn it so its curve lines up with the bore.

The STLs in `stl/` are for **US 7 (17.3 mm inside, plus 0.2 mm fit allowance) and a 12 x 0.6 mm round tag**. For your own size and tag:

```bash
python3 sculpted_rings.py fold --inner 17.8 --tag-d 12 --tag-t 0.6
```

The script raises the top until there is about 0.9 mm of plastic over the tag, and prints `CHECK` if a wall is too thin.

## Printing and finish

* **Resin (SLA)** suits these curves best. On a filament printer, print palm side down with supports, then fill and sand.
* **Do not have it metal-plated or cast in metal.** A continuous metal skin blocks NFC.
* Chrome paints and chrome powders vary, and some contain metal flake. Coat a flat test piece first and read the tag through it.
* Leave the pocket and plug unpainted.
* Test the tag on your finger before gluing the plug.

`render.py` and `sheet.py` recreate the images.
