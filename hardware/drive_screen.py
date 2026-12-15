"""Preliminary analytical sizing; not motor, battery or safety approval."""
import argparse
import json
import math


def screen(mass=25.0, grade=8.0, radius=0.12, speed=0.5,
           accel=0.3, rolling=0.03, efficiency=0.7, aux=35.0,
           runtime=2.0, margin=1.5, voltage=24.0, usable=0.8):
    values = (mass, grade, radius, speed, accel, rolling, efficiency, aux,
              runtime, margin, voltage, usable)
    if not all(math.isfinite(x) for x in values):
        raise ValueError('Nonfinite input')
    if min(mass, radius, speed, runtime, voltage) <= 0 or not 0 <= grade < 90:
        raise ValueError('Invalid geometry or operating point')
    if min(accel, rolling, aux) < 0 or not 0 < efficiency <= 1 or not 0 < usable <= 1 or margin < 1:
        raise ValueError('Invalid engineering assumption')
    theta = math.radians(grade)
    normal = mass * 9.81 * math.cos(theta)
    steady = mass * 9.81 * math.sin(theta) + rolling * normal
    peak = steady + mass * accel
    power = steady * speed / efficiency + aux
    return {'wheel_speed_rpm': speed / radius * 60 / (2 * math.pi),
            'steady_force_N': steady, 'acceleration_force_N': peak,
            'steady_design_torque_Nm_per_wheel': steady * radius * margin / 2,
            'acceleration_design_torque_Nm_per_wheel': peak * radius * margin / 2,
            'steady_estimated_electrical_W': power,
            'estimated_average_pack_A': power / voltage,
            'nominal_pack_Wh': power * runtime * margin / usable,
            'nominal_pack_Ah': power * runtime * margin / usable / voltage,
            'minimum_mu_if_all_weight_driven': peak / normal,
            'note': 'Constant uphill duty estimate. Traction assumes all normal load on driven wheels; actual driven axle load unknown. No peak current, braking, thermal or battery certification.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for key, value in zip(('mass','grade','radius','speed','accel','rolling','efficiency','aux','runtime','margin','voltage','usable'), screen.__defaults__):
        p.add_argument('--' + key, type=float, default=value)
    print(json.dumps(screen(**vars(p.parse_args())), indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
