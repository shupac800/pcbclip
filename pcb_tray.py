"""
PCB Tray for Tube Amp Chassis
- Holds a 1.5" x 2.5" PCB (1.6mm thick)
- Flat bottom for high-temp adhesive mounting
- Bendable snap clips to retain the PCB
- Designed for FDM/SLA 3D printing (use high-temp filament like ABS, ASA, or PETG-CF)
"""

import cadquery as cq

# ── PCB dimensions ──────────────────────────────────────────────
pcb_w = 38.1    # 1.5" in mm
pcb_l = 63.5    # 2.5" in mm
pcb_t = 1.6     # thickness in mm

# ── Tray parameters ────────────────────────────────────────────
wall = 1.6          # wall thickness
clearance = 0.3     # gap around PCB for easy insertion
floor_t = 2.0       # tray floor thickness (adhesive side)
ledge_h = 1.5       # height of the inner ledge the PCB sits on
fillet_r = 1.0      # outer corner radius

# ── Clip parameters ────────────────────────────────────────────
clip_w = 10.0       # width of each clip along the wall
clip_h = 4.5        # total clip height above PCB top (stubby)
clip_overhang = 3.0 # how far the bottom edge extends over PCB (50% more reach)
clip_base_t = 2.5   # thickness at the base (bottom, wide part)
clip_gap = 0.2      # gap between clip and wall for flex

# ── Derived dimensions ─────────────────────────────────────────
inner_w = pcb_w + 2 * clearance
inner_l = pcb_l + 2 * clearance
outer_w = inner_w + 2 * wall
outer_l = inner_l + 2 * wall
total_h = floor_t + ledge_h + pcb_t + 1.0  # wall height (1mm above PCB top)

# ── Build the tray body ────────────────────────────────────────
# Outer shell
tray = (
    cq.Workplane("XY")
    .box(outer_w, outer_l, total_h, centered=(True, True, False))
    .edges("|Z")
    .fillet(fillet_r)
)

# Hollow out the interior (pocket from the top)
tray = (
    tray
    .faces(">Z")
    .workplane()
    .rect(inner_w, inner_l)
    .cutBlind(-(total_h - floor_t))
)

# ── Corner support ledges (PCB rests on these) ─────────────────
# Small corner pads that raise the PCB slightly off the floor
# and provide a defined seating surface
ledge_size = 4.8  # square pad size at each corner (20% larger)

for sx in [-1, 1]:
    for sy in [-1, 1]:
        cx = sx * (inner_w / 2 - ledge_size / 2)
        cy = sy * (inner_l / 2 - ledge_size / 2)
        ledge = (
            cq.Workplane("XY")
            .workplane(offset=floor_t)
            .center(cx, cy)
            .box(ledge_size, ledge_size, ledge_h, centered=(True, True, False))
        )
        tray = tray.union(ledge)

# ── 45° overhang clips on short ends only ─────────────────────
# Solid wedge that starts thin at the tray floor (against the wall)
# and grows inward toward center at 45° as it rises. Each printed
# layer extends slightly farther inward than the one below — fully
# self-supporting. The PCB slides under the overhanging top portion.
# Long sides have straight walls only.

clip_w = 10.0       # width of each clip along the wall
clip_gap = 0.2      # clearance from inner wall

# Clip height: must rise above PCB top so the overhang captures the board.
# At 45°, inward reach = height. We go a few mm above PCB top for grip.
pcb_top_z = floor_t + ledge_h + pcb_t       # 5.1 mm
clip_top_z = pcb_top_z + 2.0                 # 7.1 mm — 2mm above PCB top
clip_rise = clip_top_z - floor_t             # total rise from floor

def make_overhang_clip(center_x, wall_y, sign):
    """
    45° overhang clip on a short-end wall (parallel to X axis).
    sign: -1 = overhang extends toward -Y (center), +1 = toward +Y
    Triangle profile in YZ plane, extruded along X.

    Cross-section (looking from the side, clip on +Y wall):

        B _____ C     <- top edge, overhangs PCB
         |    /
         |   /   <- 45° face (each layer prints on the one below)
         |  /
         | /
         |/
         A            <- thin base at wall, floor level

    PCB slides in under the B-C edge.
    """
    wy = wall_y

    # A: base at wall, floor level
    # B: top at wall
    # C: top shifted inward by clip_rise (45° means run = rise)
    pts = [
        (wy, floor_t),                                # A: base at wall
        (wy, clip_top_z),                              # B: top at wall
        (wy + sign * clip_rise, clip_top_z),           # C: top inward edge
    ]

    clip = (
        cq.Workplane("YZ")
        .moveTo(pts[0][0], pts[0][1])
        .lineTo(pts[1][0], pts[1][1])
        .lineTo(pts[2][0], pts[2][1])
        .close()
        .extrude(clip_w / 2, both=True)
        .translate((center_x, 0, 0))
    )
    return clip

# Far wall (+Y): overhang extends inward (-Y toward center)
tray = tray.union(make_overhang_clip(0, inner_l / 2 - clip_gap, -1))
# Near wall (-Y): overhang extends inward (+Y toward center)
tray = tray.union(make_overhang_clip(0, -inner_l / 2 + clip_gap, 1))

# ── Export ──────────────────────────────────────────────────────
cq.exporters.export(tray, "pcb_tray_v2.step")
cq.exporters.export(tray, "pcb_tray_v2.stl")

# Report bounding box
bb = tray.val().BoundingBox()
print(f"Bounding box: {bb.xlen:.1f} x {bb.ylen:.1f} x {bb.zlen:.1f} mm")
print(f"  X: {bb.xmin:.1f} to {bb.xmax:.1f}")
print(f"  Y: {bb.ymin:.1f} to {bb.ymax:.1f}")
print(f"  Z: {bb.zmin:.1f} to {bb.zmax:.1f}")
print(f"Tray outer: {outer_w:.1f} x {outer_l:.1f} x {total_h:.1f} mm")
print(f"PCB pocket: {inner_w:.1f} x {inner_l:.1f} mm")
print(f"Clip height above PCB top: {clip_h:.1f} mm")
print("Exported: pcb_tray.step, pcb_tray.stl")
print("Material suggestion: ABS, ASA, or PETG-CF for high-temp resistance")
