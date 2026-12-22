#!/usr/bin/env python3
"""Sculpted "liquid metal" NFC rings.

The tag loads from INSIDE the ring (finger side), so nothing interrupts the
sculpted top. Each design exports a body and a curved plug that closes the
pocket flush with the bore.

    pip install numpy scipy trimesh manifold3d
    python3 sculpted_rings.py                        # all designs, US 7
    python3 sculpted_rings.py fold --inner 17.8      # one design, your size
    python3 sculpted_rings.py --tag-d 10 --tag-t 0.5

Axes: X across the finger, +Y toward the fingertip, -Y toward the hand, +Z up.
All dimensions are millimetres.
"""
import argparse
import os
import manifold3d
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

NT, NV = 540, 170           # mesh resolution: around the finger, along it


def bump(x, c, w):
    return np.exp(-((x - c) / w) ** 2)


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def scoops(d, ridges, depth):
    """Concave scoops hanging between ridge positions (arrays, ascending)."""
    out = np.zeros_like(d)
    for a, b, k in zip(ridges[:-1], ridges[1:], depth):
        t = np.clip((d - a) / (b - a), 0, 1)
        out -= k * 4 * t * (1 - t)
    return out


# --- Designs ---------------------------------------------------------------
# outline(x) -> (tip edge y, hand edge y) over the top; relief(x, y) -> mm.

def fold():
    """Three leaning scoops, two soft creases, a point toward the hand."""
    def outline(x):
        return (8.3 + 0.8 * bump(x, 3.6, 3.0) + 0.5 * bump(x, -3.6, 2.2),
                -(7.3 + 2.6 * bump(x, -0.6, 4.6)))

    def relief(x, y):
        lean = 0.13 * y + 0.7 * np.sin(y / 4.5)
        one = np.ones_like(x)
        r = [(-12.5 + lean) * one, -4.2 + lean, 3.5 + lean * 0.3, (12 + lean) * one]
        return scoops(x, r, [1.15, 1.7, 1.25])
    return outline, relief, 0.36


def tide():
    """Waves sweeping diagonally across the top; the edges roll with them."""
    def phase(x, y):
        return (x * 0.80 + y * 0.50 + 1.0 * np.sin(y / 5.0 + 0.4)) / 6.6

    def outline(x):
        return (8.3 + 0.55 * np.cos(2 * np.pi * phase(x, 8.0)),
                -(8.3 + 0.55 * np.cos(2 * np.pi * phase(x, -8.0))))

    def relief(x, y):
        s = np.abs(np.cos(np.pi * phase(x, y)))
        return 1.35 * (s ** 1.3 - 1)
    return outline, relief, 0.42


def melt():
    """Pooled metal, with three uneven drips running toward the hand."""
    drips = [(-5.4, 1.5, 1.7), (0.4, 3.0, 2.0), (6.0, 1.9, 1.7)]

    def outline(x):
        return (8.2 + 0.5 * np.sin(x / 2.6 + 0.6),
                -(7.5 + sum(h * bump(x, c, w) for c, h, w in drips)))

    def relief(x, y):
        run = smoothstep(6.5, -2, y)
        wob = 0.45 * np.sin(y / 2.6)
        g = sum(1.7 * bump(x + wob, c, w) for c, h, w in drips) * run
        pool = 1.7 * bump(x, -2.8, 4.6) * bump(y, 6.0, 3.6) \
            + 1.5 * bump(x, 5.8, 3.4) * bump(y, 5.4, 3.4)
        return np.log(np.exp(3 * g) + np.exp(3 * pool)) / 3 - 1.8
    return outline, relief, 0.45


def press():
    """One off-centre thumb-press in a smooth pebble: a place to tap."""
    def outline(x):
        return (8.5 + 0.5 * bump(x, 3.0, 5), -(8.3 + 0.9 * bump(x, -2.5, 5)))

    def relief(x, y):
        a = np.deg2rad(32)
        p, q = x - 0.8, y - 0.2
        u, v = p * np.cos(a) + q * np.sin(a), -p * np.sin(a) + q * np.cos(a)
        rho = np.sqrt((u / 7.6) ** 2 + (v / 5.6) ** 2)
        return -2.0 * np.clip(1 - rho ** 2, 0, None) ** 0.85 \
            + 0.4 * bump(rho, 1.05, 0.22) - 0.25
    return outline, relief, 0.40


def shell():
    """Flutes fanning out from the hand-side point to a scalloped edge."""
    oy, n = -13.5, 5
    spread = np.deg2rad(36)

    def outline(x):
        a = np.arctan2(x, 8.0 - oy) / spread * n / 2
        return (8.3 + 0.7 * np.abs(np.cos(np.pi * a)) ** 0.8,
                -(6.9 + 2.9 * bump(x, 0, 4.2)))

    def relief(x, y):
        a = np.arctan2(x, y - oy) / spread * n / 2      # flute index
        f = np.abs(np.cos(np.pi * a))
        depth = 1.5 * smoothstep(-11, 1, y)
        fade = smoothstep(2.9, 2.2, np.abs(a))
        return depth * (f ** 0.8 - 1) * fade
    return outline, relief, 0.34


def swell():
    """A single S-shaped crest: one side falls away, the other is hollowed."""
    def edge(x):
        # Full where the crest runs off the edge, drawn in at the other corner.
        return 8.1 + 1.3 * bump(x, 4.6, 3.6) - 2.3 * smoothstep(-2.5, -12, x) \
            - 1.2 * smoothstep(7, 14, x)

    def outline(x):
        return edge(x), -edge(-x)

    def relief(x, y):
        d = (x - 4.9 * np.sin(y / 5.6)) * 0.9           # signed distance from crest
        steep = -1.9 * (1 - np.exp(-np.clip(d, 0, None) / 1.5)) \
            + 1.5 * smoothstep(2.5, 9.0, d)
        easy = -1.75 * np.sin(np.pi * np.clip(-d / 10.0, 0, 1) ** 0.85)
        return np.where(d > 0, steep, easy)
    return outline, relief, 0.34


DESIGNS = dict(fold=fold, tide=tide, melt=melt, press=press, shell=shell, swell=swell)


# --- Geometry --------------------------------------------------------------

def grid_mesh(outer, inner):
    """Closed torus from an outer and inner skin sharing their edge loops."""
    loop = np.concatenate([outer, inner[:, -2:0:-1]], axis=1)
    n, m = loop.shape[:2]
    i, j = np.meshgrid(np.arange(n), np.arange(m), indexing="ij")
    a, b = i * m + j, ((i + 1) % n) * m + j
    c, d = ((i + 1) % n) * m + (j + 1) % m, i * m + (j + 1) % m
    f = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3),
                        np.stack([a, c, d], -1).reshape(-1, 3)])
    mesh = trimesh.Trimesh(loop.reshape(-1, 3), f, process=False)
    if mesh.volume < 0:
        mesh.invert()
    return mesh


def skins(design, r_in, lift, k=1.0):
    # k scales the sculpted top, so a smaller tag gives a smaller face.
    outline, relief, soft = design()
    th = np.linspace(-np.pi, np.pi, NT, endpoint=False)
    c, s = np.cos(th), np.sin(th)

    # Band profile: rounded-square crown on top, plain round band at the palm.
    zt, xt = r_in + lift, r_in + 2.3
    crown = ((np.abs(c) / zt) ** 3 + (np.abs(s) / xt) ** 3) ** (-1 / 3)
    m = smoothstep(-0.55, 0.45, c)
    base = (r_in + 1.9) * (1 - m) + crown * m

    # Edges of the ring, following the design's outline over the top.
    x_top = (r_in + 2.8) * th                           # arc length from the top
    tip, hand = (k * q for q in outline(x_top / k))
    e = smoothstep(-0.60, 0.97, c)
    tip, hand = 2.4 * (1 - e) + tip * e, -2.4 * (1 - e) + hand * e
    tip, hand = (gaussian_filter(q, 5, mode="wrap") for q in (tip, hand))

    v = np.sin(np.linspace(-np.pi / 2, np.pi / 2, NV))
    v = 0.6 * v + 0.4 * np.linspace(-1, 1, NV)
    y = (tip + hand)[:, None] / 2 + (tip - hand)[:, None] / 2 * v[None]
    x = np.repeat(x_top[:, None], NV, 1)
    g = k * relief(x / k, y / k) * smoothstep(-0.10, 0.62, c)[:, None]
    sig = soft / np.array([2 * np.pi * r_in / NT, 17 / NV])
    g = gaussian_filter(g, sig, mode=("wrap", "nearest"))

    bore = r_in + 0.45 * np.abs(v) ** 9                 # comfort-fit flare
    t = np.maximum(base[:, None] + g - bore[None], 1.3)
    r = bore[None] + t * (1 - np.abs(v[None]) ** 5) ** (1 / 5)

    def xyz(rad):
        return np.stack([rad * s[:, None], y, rad * c[:, None]], -1)
    return xyz(r), xyz(np.repeat(bore[None], NT, 0))


def slim(mesh, tol=0.006):
    """Merge needless triangles (6 micron tolerance) to keep STLs small."""
    m = manifold3d.Manifold(manifold3d.Mesh(mesh.vertices.astype(np.float32),
                                            mesh.faces.astype(np.uint32)))
    q = m.simplify(tol).to_mesh()
    return trimesh.Trimesh(q.vert_properties[:, :3], q.tri_verts, process=False)


def build(design, r_in, tag_d, tag_t, floor=0.8, ceiling=0.9):
    pr, qr = tag_d / 2 + 0.2, tag_d / 2 + 0.55          # tag pocket / plug hole
    z0, z1 = r_in + floor, r_in + floor + tag_t + 0.15  # plug top / pocket top

    k = min(1.0, (tag_d + 4.5) / 16.5)

    a = np.linspace(0, 2 * np.pi, 72)
    disc = np.concatenate([np.stack([q * np.cos(a), q * np.sin(a), np.full(72, z1)], -1)
                           for q in np.linspace(0.3, pr, 12)])
    side = np.concatenate([np.stack([qr * np.cos(a), qr * np.sin(a), np.full(72, z)], -1)
                           for z in np.linspace(r_in - 1.0, z0, 6)])

    lift = 2.6                                          # raise crown until safe
    while True:
        outer, inner = skins(design, r_in, lift, k)
        tree = cKDTree(outer.reshape(-1, 3))
        roof = tree.query(disc)[0].min()
        if roof >= ceiling or lift > 7:
            break
        lift += 0.05
    wall = tree.query(side)[0].min()

    cyl = trimesh.creation.cylinder
    def rod(rad, lo, hi):
        m = cyl(radius=rad, height=hi - lo, sections=160)
        m.apply_translation([0, 0, (lo + hi) / 2])
        return m
    def keyed(rad, lo, hi, gap=0.0):
        """Round plug with a rib on each side, so it only fits lined up."""
        rib = trimesh.creation.box([2 * (rad + 0.6), 2.0 - 2 * gap, hi - lo])
        rib.apply_translation([0, 0, (lo + hi) / 2])
        return trimesh.boolean.union([rod(rad, lo, hi), rib], engine="manifold")
    ring = grid_mesh(outer, inner)
    body = trimesh.boolean.difference([ring, keyed(qr, 0, z0), rod(pr, 0, z1)], engine="manifold")
    bore = cyl(radius=r_in + 0.05, height=60, sections=360)
    bore.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    plug = trimesh.boolean.difference([keyed(qr - 0.1, 0.3 * r_in, z0, 0.1), bore], engine="manifold")
    plug = max(plug.split(), key=lambda m: m.centroid[2])

    body = slim(body)
    top = outer.reshape(-1, 3)
    info = dict(roof=roof, wall=wall, height=top[:, 2].max() - r_in,
                width=np.ptp(top[:, 0]), length=np.ptp(top[:, 1]))
    return body, plug, info


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("designs", nargs="*", help=", ".join(DESIGNS))
    ap.add_argument("--us", type=float, default=7, help="US ring size")
    ap.add_argument("--inner", type=float, help="inside diameter in mm (overrides --us)")
    ap.add_argument("--fit", type=float, default=0.2, help="extra bore diameter")
    ap.add_argument("--tag-d", type=float, default=12)
    ap.add_argument("--tag-t", type=float, default=0.6)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl"))
    o = ap.parse_args()
    unknown = set(o.designs) - set(DESIGNS)
    if unknown:
        ap.error(f"unknown design: {', '.join(unknown)}")
    r_in = ((o.inner or 11.63 + 0.8128 * o.us) + o.fit) / 2
    os.makedirs(o.out, exist_ok=True)
    for name in o.designs or DESIGNS:
        body, plug, i = build(DESIGNS[name], r_in, o.tag_d, o.tag_t)
        ok = body.is_watertight and plug.is_watertight and len(body.split()) == 1
        body.export(f"{o.out}/{name}_body.stl")
        plug.export(f"{o.out}/{name}_plug.stl")
        flag = "" if ok and i["roof"] >= 0.85 and i["wall"] >= 0.8 else "   <-- CHECK"
        print(f"{name:6} solid={ok} over-tag={i['roof']:.2f} side-wall={i['wall']:.2f} "
              f"height={i['height']:.1f} face={i['width']:.1f}x{i['length']:.1f} mm{flag}")


if __name__ == "__main__":
    main()
