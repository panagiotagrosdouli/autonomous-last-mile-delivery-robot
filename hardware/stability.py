"""Static support-polygon sensitivity study, intended only for the conceptual CAD."""
import math
import json


def margin(payload_kg, cargo_xyz, base_kg=20., base_z=.24, slope_deg=8., accel=.3):
    """Worst signed perpendicular distance in metres to a diamond footprint edge."""
    x,y,z = cargo_xyz
    if not all(map(math.isfinite,(x,y,z,base_kg,base_z,slope_deg,accel,payload_kg))):
        raise ValueError('Nonfinite parameter')
    if min(payload_kg,accel,slope_deg)<0 or min(base_kg,z,base_z)<=0 or slope_deg>=90:
        raise ValueError('Invalid load case')
    total = base_kg+payload_kg
    cx,cy = x*payload_kg/total,y*payload_kg/total
    cz = (base_z*base_kg+z*payload_kg)/total
    angle = math.radians(slope_deg)
    shift = cz*(math.tan(angle)+accel/(9.81*math.cos(angle)))
    static = (1-abs(cx)/.24-abs(cy)/.25)/math.hypot(1/.24,1/.25)
    return dict(mass_kg=total,cg_m=[cx,cy,cz],static_margin_m=static,
                estimated_min_margin_m=static-shift)


if __name__ == '__main__':
    print(json.dumps({str(m):margin(m,(.15,.10,.46)) for m in (0,2,5)},indent=2))
