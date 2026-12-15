"""Preliminary sizing, not a component selection or a safety certification."""
import argparse,math,json

def size(mass,grade_deg,speed,accel,radius,rolling,efficiency,runtime,voltage,aux_w,margin):
    if min(mass,radius,efficiency,runtime,voltage)<=0 or not 0<efficiency<=1 or not 0<=grade_deg<90 or min(speed,accel,rolling,aux_w)<0 or margin<1: raise ValueError('Invalid requirements')
    grade=math.radians(grade_deg)
    force=mass*(9.81*(math.sin(grade)+rolling*math.cos(grade))+accel)
    torque=force*radius/2*margin
    power=force*speed/efficiency+aux_w
    energy=power*runtime*margin
    return {'wheel_torque_Nm_per_drive':torque,'wheel_rpm':speed/radius*60/(2*math.pi),'estimated_electrical_W':power,'estimated_battery_Wh':energy,'estimated_battery_Ah':energy/voltage,'estimated_steady_A':power/voltage}

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name,value in [('mass',25.),('grade_deg',8.),('speed',.5),('accel',.3),('radius',.12),('rolling',.03),('efficiency',.7),('runtime',2.),('voltage',24.),('aux_w',35.),('margin',1.5)]:
        p.add_argument('--'+name.replace('_','-'),type=float,default=value)
    print(json.dumps(size(**vars(p.parse_args())),indent=2))
