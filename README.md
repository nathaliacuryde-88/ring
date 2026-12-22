# 3D-printed NFC contact ring

A printed plastic signet ring that houses a small, purchased **NTAG213** tag. The tag supplies the chip and antenna. The print is only the housing. It has no battery, wiring or firmware.

![Assembly preview](images/assembly.png)

| Part | File |
| --- | --- |
| Parametric source (OpenSCAD) | [`nfc_ring.scad`](nfc_ring.scad) |
| Ring body, US sizes 5–11, 12 mm tag | [`stl/nfc_ring_body_us*_tag12mm.stl`](stl/) |
| Cover, 12 mm tag | [`stl/nfc_ring_cover_tag12mm.stl`](stl/nfc_ring_cover_tag12mm.stl) |
| **Sculpted chrome-style designs** | [`sculpted/`](sculpted/) |
| Rebuild all STLs and images | [`build.sh`](build.sh) |

The included STLs assume a **12 mm × 0.6 mm round tag**. **Buy your tag first, measure it, then regenerate** (see [Fit the model to your tag](#2-fit-the-model-to-your-tag)).

## How it works

![Cross-section](images/section.png)

* The band widens into a flat top face, so the tag lies flat instead of being bent around the finger.
* The **tag pocket** holds the tag (default: tag size plus 0.25 mm per side, tag thickness plus 0.2 mm deep).
* Above the pocket, a slightly larger **cover recess** leaves a 0.8 mm ledge for the cover to rest on.
* A separate **0.8 mm cover** fits flush in the recess.
* There is **1.0 mm of plastic** between the tag and your finger (`pocket_floor`).

## 1. Choose the tag

* **Chip:** NTAG213. It is widely supported, works with every NFC phone and holds 144 bytes, enough for a URL of about 130 characters. NTAG215/216 also fit if you want more memory.
* **Form:** a round sticker or inlay **with the antenna attached**, 10–13 mm diameter. Bigger reads better, so pick the largest one your top face can take. A bare chip will not work.
* **Thickness:** paper/PET stickers are about 0.3–0.6 mm. Epoxy "coin" tags are 1–2 mm and still fit, but the ring top gets taller.
* **Not needed:** "on-metal" or anti-metal tags. The housing is plastic.

## 2. Fit the model to your tag

Measure the tag with calipers, then either:

**Use the OpenSCAD Customizer.** Open `nfc_ring.scad` in [OpenSCAD](https://openscad.org) and use *Window → Customizer* to set:

| Parameter | Meaning |
| --- | --- |
| `ring_size_us` or `inner_diameter` | Your ring size (inner diameter wins if > 0) |
| `tag_shape` | `round` or `rect` |
| `tag_diameter` / `tag_length`, `tag_width` | Measured tag size |
| `tag_thickness` | Measured thickness, including any adhesive you leave on |
| `fit_allowance` | Extra bore diameter, because printed holes come out small (default 0.3) |
| `cover_clearance` | Cover fit: 0.1 is snug, 0.15–0.2 is drop-in for glue |

Set `part` to `print_body` and `cover`, render each with F6, and export it to STL.

**Or use the script:**

```bash
TAG_D=10 TAG_T=0.5 ./build.sh 8
```

That builds a US size 8 body and its cover for a 10 mm × 0.5 mm tag. Running `./build.sh` with no arguments builds sizes 5–11.

### Ring size reference

| US | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Inner Ø (mm) | 15.7 | 16.5 | 17.3 | 18.1 | 18.9 | 19.8 | 20.6 |

Wide-top rings feel tighter than thin bands, so if you are between sizes, go up half a size. The cheapest check is to print the body once in PLA as a fit test before you use the real tag.

## 3. Print

![Print layout](images/print_layout.png)

* **Material:** PLA or PETG. **Do not use** metal-filled, carbon-fibre or conductive filament, because they detune or block the antenna.
* **Orientation:** the body STLs are already flipped so the flat top face sits on the bed. The pocket opens onto the bed, which keeps the recess edge crisp, and the floor bridges across it. Print the cover flat.
* **Layer height:** 0.12–0.16 mm for the cover and recess, so the 0.8 mm cover gets 5–6 layers.
* **Supports:** usually none needed. The finger hole is an arch, and its top may sag slightly. If it does, enable supports *from build plate only* inside the bore, or sand afterwards.
* **Walls/infill:** 3–4 perimeters. With that many, a part this thin is effectively solid.
* Lightly sand the bore edges for comfort.

## 4. Write and test before sealing

1. Put the tag in the pocket without glue. Rest the cover on top.
2. Write your contact link with an NFC-writing app, for example **NXP TagWriter** or **NFC Tools** (Android/iOS). Use a short URL, which is more reliable and leaves room. Write it as a URL/URI record, not plain text, so phones open it directly.
3. **Wear the ring and test it** with the phones you care about (iPhone and Android). Touch the ring top to the phone's NFC spot (top-back on iPhone, usually mid-back on Android). Expect a range of a few millimetres. A small antenna next to a finger reads less easily than a loose tag.
4. If reads are unreliable, try these in order:
   * a larger tag
   * a thinner cover (`cover_thickness = 0.6`)
   * a different phone position
   * a thicker `pocket_floor` (1.5 mm) to move the tag away from your finger
5. Only then **lock** the tag if you want it read-only. Locking is **permanent**, so the link can never be changed. A common alternative is to leave it unlocked, or to point it at a link you control and can redirect.

## 5. Seal it

* Stick the tag down by its own adhesive, or with a dot of glue, flat in the pocket.
* Glue the cover into the recess with a little **CA (super glue) or 2-part epoxy** on the ledge only, so no glue gets on the tag.
* Never cut, fold or sharply bend the antenna, and don't sand or file the tag to make it fit. Resize the pocket instead.
* Test once more after the glue cures.

## Payments

This ring is for sharing a link. An ordinary writable tag **cannot** become a contactless bank-card or payment ring. Shop payments need a certified payment insert from a provider that explicitly allows installing it in your own housing. If you use one, follow that provider's dimensions and rules instead of this model.
