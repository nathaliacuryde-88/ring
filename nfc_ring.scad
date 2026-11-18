// NFC signet ring — printed housing for a purchased NTAG213 tag
// ----------------------------------------------------------------
// The ring is a plain band with a wide, flat top (signet style).
// The top has a pocket for the tag and a shallow recess above it
// for a separate thin cover. Nothing electronic is modelled: the
// tag you buy supplies the chip AND its antenna.
//
// Measure your actual tag with calipers and set the TAG section
// below before printing. Everything else is derived from it.
//
// Export from the command line (see build.sh), or open in OpenSCAD,
// set `part`, press F6 then File > Export > STL.

/* [What to render] */
// "body", "cover", "print_body" (body flipped for printing), "print" (both parts laid out), "assembly" (preview), "section" (cut-away)
part = "assembly"; // [body, cover, print_body, print, assembly, section]

/* [Ring size] */
// US ring size. Ignored if inner_diameter > 0.
ring_size_us = 7;
// Inner diameter in mm. Set > 0 to override the US size (e.g. 17.3).
inner_diameter = 0;
// Extra diameter added to the bore. FDM holes print slightly small; 0.2-0.4 is typical.
fit_allowance = 0.3;

/* [Band] */
// Width of the band along the finger at the palm side (mm)
band_width = 6;
// Radial thickness of the band (mm). 1.8-2.2 is sturdy in PLA/PETG.
band_thickness = 2.0;

/* [Tag - MEASURE YOURS] */
// "round" for disc tags, "rect" for rectangular tags
tag_shape = "round"; // [round, rect]
// Round tag diameter (mm). Common NTAG213 discs: 10, 12, 13, 15.
tag_diameter = 12;
// Rectangular tag size (mm), long side goes across the finger
tag_length = 15;
tag_width = 10;
// Tag thickness including any adhesive/liner you keep (mm). Stickers ~0.3-0.6, epoxy coins ~1-2.
tag_thickness = 0.6;
// Gap around the tag on each side (mm)
tag_clearance = 0.25;
// Extra depth above the tag before the cover (mm)
tag_depth_clearance = 0.2;

/* [Cover and pocket walls] */
// Cover thickness (mm). 0.6-1.0; thinner reads slightly better.
cover_thickness = 0.8;
// How far the cover overlaps the tag pocket on each side, forming a ledge (mm)
cover_ledge = 0.8;
// Gap between cover and its recess on each side (mm). 0.1 = snug, 0.15-0.2 = drop-in for glue.
cover_clearance = 0.12;
// Plastic left between the bottom of the tag and your finger (mm)
pocket_floor = 1.0;
// Minimum wall around the cover recess at the top face (mm)
top_wall = 1.2;
// Rounding of the top face corners (mm). Set to half the face size for a round face.
top_corner_radius = 3;
// Small chamfer on the top face edge (mm)
top_chamfer = 0.4;

/* [Quality] */
$fn = 128;

// ---------------------------------------------------------------
// Derived dimensions
// ---------------------------------------------------------------
eps = 0.01;

bore_d   = (inner_diameter > 0 ? inner_diameter : 11.63 + 0.8128 * ring_size_us) + fit_allowance;
r_in     = bore_d / 2;
r_out    = r_in + band_thickness;

// Tag pocket footprint (X = across the finger, Y = along the finger)
pocket_x = (tag_shape == "round" ? tag_diameter : tag_length) + 2 * tag_clearance;
pocket_y = (tag_shape == "round" ? tag_diameter : tag_width)  + 2 * tag_clearance;
pocket_h = tag_thickness + tag_depth_clearance;

// Cover (the printed part) and the recess it sits in
cover_x  = pocket_x + 2 * cover_ledge;
cover_y  = pocket_y + 2 * cover_ledge;
recess_x = cover_x + 2 * cover_clearance;
recess_y = cover_y + 2 * cover_clearance;

// Flat top face
face_x   = recess_x + 2 * top_wall;
face_y   = max(recess_y + 2 * top_wall, band_width);
face_r   = (tag_shape == "round") ? min(face_x, face_y) / 2 : top_corner_radius;

// Heights measured from the finger axis, +Z is the back of the hand
z_pocket_floor = r_in + pocket_floor;
z_pocket_top   = z_pocket_floor + pocket_h;
z_top          = z_pocket_top + cover_thickness;

assert(z_top > r_out + 0.3,
       "Top face is too low: increase pocket_floor or band_thickness is too large for this tag stack.");
assert(face_x < 2 * r_out + 4,
       "Tag is very wide for this ring size; consider a smaller tag.");

echo(str("Bore diameter: ", bore_d, " mm"));
echo(str("Tag pocket: ", pocket_x, " x ", pocket_y, " x ", pocket_h, " mm"));
echo(str("Cover: ", cover_x, " x ", cover_y, " x ", cover_thickness, " mm"));
echo(str("Top face: ", face_x, " x ", face_y, " mm, ", z_top - r_out, " mm above band"));

// ---------------------------------------------------------------
// Helpers
// ---------------------------------------------------------------
module rounded_rect(x, y, r) {
    rr = min(r, x / 2 - eps, y / 2 - eps);
    offset(r = rr) square([x - 2 * rr, y - 2 * rr], center = true);
}

// A shape in the XY plane matching the tag style
module footprint(x, y) {
    if (tag_shape == "round") scale([x, y]) circle(d = 1);
    else rounded_rect(x, y, 1);
}

module slab(x, y, r, z0, z1) {
    translate([0, 0, z0]) linear_extrude(z1 - z0) rounded_rect(x, y, r);
}

// ---------------------------------------------------------------
// Parts
// ---------------------------------------------------------------
module ring_body() {
    difference() {
        // Band hulled to the top face -> tapered signet profile
        hull() {
            rotate([90, 0, 0]) cylinder(r = r_out, h = band_width, center = true);
            slab(face_x, face_y, face_r, z_pocket_floor - 1, z_top - top_chamfer);
            slab(face_x - 2 * top_chamfer, face_y - 2 * top_chamfer,
                 max(face_r - top_chamfer, 0.1), z_top - top_chamfer, z_top);
        }

        // Finger bore
        rotate([90, 0, 0]) cylinder(r = r_in, h = 100, center = true);

        // Tag pocket
        translate([0, 0, z_pocket_floor])
            linear_extrude(pocket_h + eps) footprint(pocket_x, pocket_y);

        // Cover recess
        translate([0, 0, z_pocket_top])
            linear_extrude(cover_thickness + 1) footprint(recess_x, recess_y);
    }
}

module cover() {
    linear_extrude(cover_thickness) footprint(cover_x, cover_y);
}

// ---------------------------------------------------------------
// Output
// ---------------------------------------------------------------
if (part == "body") {
    ring_body();
} else if (part == "cover") {
    cover();
} else if (part == "print_body") {
    translate([0, 0, z_top]) rotate([180, 0, 0]) ring_body();
} else if (part == "print") {
    // Body flipped onto its flat top face: large bed contact, crisp recess edge.
    translate([0, 0, z_top]) rotate([180, 0, 0]) ring_body();
    translate([r_out + face_x / 2 + 6, 0, 0]) cover();
} else if (part == "section") {
    // Cut-away across the finger, to check wall and floor thickness
    difference() {
        ring_body();
        translate([-50, 0, -50]) cube(100);
    }
    color("dimgray") translate([0, 0, z_pocket_floor])
        linear_extrude(tag_thickness)
            difference() {
                footprint(pocket_x - 2 * tag_clearance, pocket_y - 2 * tag_clearance);
                translate([-50, 0]) square(100);
            }
    color("white") translate([0, 0, z_pocket_top]) difference() {
        cover();
        translate([-50, 0, -1]) cube(100);
    }
} else {
    ring_body();
    // Tag (grey) and cover (lifted, translucent) for preview
    color("dimgray") translate([0, 0, z_pocket_floor])
        linear_extrude(tag_thickness)
            footprint(pocket_x - 2 * tag_clearance, pocket_y - 2 * tag_clearance);
    color("white", 0.6) translate([0, 0, z_pocket_top + 4]) cover();
}
