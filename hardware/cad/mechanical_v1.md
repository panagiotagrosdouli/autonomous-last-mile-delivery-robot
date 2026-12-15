# HERMES mechanical envelope v1 — measured CAD geometry

The new source hermes_mechanical_v1.scad was actually exported using OpenSCAD 2021.01 and checked locally using trimesh. The tested source Git blob is 2d02cf7999b4b2c1fc6954789cab2675fe8ea87c. Five exported STL meshes had positive volume, consistent winding, watertight topology and the expected nominal bounding dimensions within 0.01 mm. See ../../experiments/results/mechanical_v1_mesh_audit.json for actual hashes and numerical values.

| Geometry | Nominal extents (mm) |
|---|---|
| Assembly | 650 × 560 × 510 |
| Deck | 650 × 420 × 6 |
| Cargo shell | 500 × 380 × 220 |
| Lid | 500 × 380 × 4 |
| Axle envelope | 24 × 560 × 24 |

Nominal cavity 39.533 L; nominal wheel/deck lateral gap 10 mm on each side. These are geometric values, not measured physical volume, payload, load capacity or manufacturing tolerances. The axle and supports, caster spheres, sensor boxes and wheels are placeholders, not actual components. The deck thickness and wall thickness are unverified assumptions. No material, fastener, motor mount, battery retention, cargo latch, actual CG, structural analysis or physical validation has been approved. The assembly STL is a fused visual envelope, not an assembly of ready-to-manufacture components. The new model is separate from the existing ROS URDF; equivalence is not yet demonstrated.

## Reproduce the nominal geometry
```bash
for p in deck cargo lid axle_envelope assembly; do
  openscad -o "$p.stl" -D "part=\"$p\"" hardware/cad/hermes_mechanical_v1.scad
done
```
The individual STL files are generated on demand; no binary mesh files are committed. OpenSCAD assertion rejects nominal wheel/deck overlap. The next design gate requires actual mass budget, payload, component datasheets and reviewed mechanical and electrical engineering before fabrication.
