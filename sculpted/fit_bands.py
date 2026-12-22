#!/usr/bin/env python3
"""Plain bands for checking ring size before printing the real thing.

One STL, six bands from 18.0 to 20.5 mm inside (plus the same 0.2 mm fit
allowance as the rings). Notches on the top edge count the size:
1 = 18.0, 2 = 18.5, 3 = 19.0, 4 = 19.5, 5 = 20.0, 6 = 20.5.
"""
import os
import numpy as np
import trimesh
from trimesh.creation import annulus, box
from trimesh.transformations import rotation_matrix

parts = []
for n in range(1, 7):
    r = (17.5 + 0.5 * n + 0.2) / 2
    band = annulus(r_min=r, r_max=r + 1.8, height=8, sections=256)
    cuts = []
    for i in range(n):
        c = box([6, 1.2, 1.4])
        c.apply_translation([r + 1, 0, 4])
        c.apply_transform(rotation_matrix(np.deg2rad(18 * i), [0, 0, 1]))
        cuts.append(c)
    band = trimesh.boolean.difference([band, *cuts], engine="manifold")
    assert band.is_watertight
    band.apply_translation([28 * ((n - 1) % 3), -28 * ((n - 1) // 3), 4])
    parts.append(band)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "swell", "fit_bands_18-20.5mm.stl")
trimesh.util.concatenate(parts).export(out)
