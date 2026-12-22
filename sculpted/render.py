#!/usr/bin/env python3
"""Chrome previews of the STLs in ./stl (pip install bpy pillow).

    python3 render.py [design ...] [--px 900] [--samples 96]
"""
import argparse
import glob
import math
import os
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
VIEWS = {"top": (0.0, -7, 60), "angle": (26, -34, 40)}


def light(loc, size, power, target=(0, 0, 6)):
    d = bpy.data.lights.new("l", "AREA")
    d.shape, d.size, d.size_y, d.energy = "RECTANGLE", size[0], size[1], power
    o = bpy.data.objects.new("l", d)
    o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)


def matte(name, rgb):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = 0.6
    return m


def cut_front(ob):
    """Slice a mesh at y = 0 and keep the fingertip half, capped."""
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.bisect(plane_co=(0, 0, 0), plane_no=(0, 1, 0), use_fill=True, clear_inner=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_flat()


def render_inside(sc, cam, name, ob, out, stl, tag_z):
    """Cutaway from the hand side: body, tag below its pocket, plug below that."""
    ob.data.materials[0] = matte("grey", (0.62, 0.62, 0.64))
    cut_front(ob)
    bpy.ops.mesh.primitive_cylinder_add(radius=6, depth=0.6, vertices=128,
                                        location=(0, 0, tag_z - 4.2))
    tag = bpy.context.object
    tag.data.materials.append(matte("tag", (0.95, 0.50, 0.05)))
    bpy.ops.wm.stl_import(filepath=f"{stl}/{name}_plug.stl")
    plug = bpy.context.object
    plug.location = (0, 0, -7.5)
    plug.data.materials.append(matte("plug", (0.10, 0.28, 0.45)))
    cam.location = Vector((0, -85, 5))
    cam.rotation_euler = (Vector((0, 0, 1.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    lens, cam.data.lens = cam.data.lens, 95
    sc.render.filepath = f"{out}/{name}_inside.png"
    bpy.ops.render.render(write_still=True)
    cam.data.lens = lens
    for x in (tag, plug):
        bpy.data.objects.remove(x)


def render_worn(sc, cam, name, out):
    """Ring on a plain display finger, for scale (fits a US 7 bore)."""
    prof = [(-60, 9.6), (-25, 8.9), (-8, 8.5), (0, 8.4), (10, 8.4), (22, 8.9), (28, 8.8),
            (40, 7.8), (50, 7.5), (58, 6.9), (62, 5.6), (64.5, 3.6), (65.5, 0.01)]
    n, vs, fs = 96, [], []
    for y, r in prof:
        for i in range(n):
            a = 2 * math.pi * i / n
            vs.append((r * math.cos(a), y, 0.94 * r * math.sin(a)))
    for j in range(len(prof) - 1):
        for i in range(n):
            k = (i + 1) % n
            fs.append((j * n + i, j * n + k, (j + 1) * n + k, (j + 1) * n + i))
    me = bpy.data.meshes.new("finger")
    me.from_pydata(vs, [], fs)
    fin = bpy.data.objects.new("finger", me)
    bpy.context.collection.objects.link(fin)
    fin.modifiers.new("s", "SUBSURF").render_levels = 2
    me.shade_smooth()
    me.materials.append(matte("form", (0.80, 0.70, 0.62)))
    cam.location = Vector((16, -40, 104))
    cam.rotation_euler = (Vector((0, 7, 2)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    lens, cam.data.lens = cam.data.lens, 85
    sc.render.filepath = f"{out}/{name}_worn.png"
    bpy.ops.render.render(write_still=True)
    cam.data.lens = lens
    bpy.data.objects.remove(fin)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("designs", nargs="*")
    ap.add_argument("--px", type=int, default=900)
    ap.add_argument("--samples", type=int, default=96)
    ap.add_argument("--inside", action="store_true",
                    help="also render the tag, plug and pocket from the finger side")
    ap.add_argument("--worn", action="store_true", help="also render on a finger form")
    ap.add_argument("--stl", default=os.path.join(HERE, "stl"))
    ap.add_argument("--out", default=os.path.join(HERE, "images"))
    o = ap.parse_args()
    names = o.designs or sorted(os.path.basename(p)[:-9]
                                for p in glob.glob(f"{o.stl}/*_body.stl"))
    os.makedirs(o.out, exist_ok=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.samples = o.samples
    sc.cycles.use_denoising = True
    sc.render.resolution_x = sc.render.resolution_y = o.px
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - High Contrast"

    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
    # Dark-to-light vertical gradient gives the metal something to reflect.
    tc, sep, ramp = (nt.nodes.new(k) for k in
                     ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeValToRGB"))
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    remap = nt.nodes.new("ShaderNodeMapRange")          # direction Z -1..1 -> 0..1
    remap.inputs["From Min"].default_value = -1
    nt.links.new(sep.outputs["Z"], remap.inputs["Value"])
    nt.links.new(remap.outputs[0], ramp.inputs[0])
    nt.links.new(ramp.outputs[0], bg.inputs[0])
    # Banded like a room (floor, horizon, dark wall, ceiling) so curves read.
    stops = [(0.0, 0.40), (0.30, 0.20), (0.42, 0.05), (0.50, 0.75), (0.56, 0.10),
             (0.72, 0.16), (0.86, 0.80), (1.0, 0.45)]
    el = ramp.color_ramp.elements
    el[0].position, el[1].position = stops[0][0], stops[-1][0]
    for p, _ in stops[1:-1]:
        el.new(p)
    for e, (_, g) in zip(sorted(el, key=lambda e: e.position), stops):
        e.color = (g, g, g * 1.04, 1)

    chrome = bpy.data.materials.new("chrome")
    chrome.use_nodes = True
    b = next(n for n in chrome.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.90, 0.90, 0.92, 1)
    b.inputs["Metallic"].default_value = 1
    b.inputs["Roughness"].default_value = 0.07

    floor_m = bpy.data.materials.new("floor")
    floor_m.use_nodes = True
    b = next(n for n in floor_m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (0.36, 0.17, 0.13, 1)
    b.inputs["Roughness"].default_value = 0.75
    bpy.ops.mesh.primitive_plane_add(size=600, location=(0, 0, -11.2))
    bpy.context.object.data.materials.append(floor_m)
    bpy.context.object.visible_glossy = False           # keep it out of the chrome

    light((-32, 8, 34), (9, 60), 16000)
    light((30, 22, 30), (12, 26), 7000)
    light((6, -45, 26), (40, 7), 6500)

    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    cam.data.lens = 85
    bpy.context.collection.objects.link(cam)
    sc.camera = cam

    for name in names:
        bpy.ops.wm.stl_import(filepath=f"{o.stl}/{name}_body.stl")
        ob = bpy.context.object
        ob.data.materials.append(chrome)
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
        for view, loc in VIEWS.items():
            aim = Vector((0, -0.4, 4 if view == "top" else 1.5))
            cam.location = Vector(loc) * 1.25
            cam.rotation_euler = (aim - cam.location).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = f"{o.out}/{name}_{view}.png"
            bpy.ops.render.render(write_still=True)
        if o.worn:
            render_worn(sc, cam, name, o.out)
        if o.inside:
            render_inside(sc, cam, name, ob, o.out, o.stl, tag_z=10.0)
        bpy.data.objects.remove(ob)


if __name__ == "__main__":
    main()
